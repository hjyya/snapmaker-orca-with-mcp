#!/usr/bin/env python
"""分块并行下载：沙箱里单连接带宽很低，且大文件会被截断。
用 Range 请求把文件切成若干块并行拉取，支持断点续传（每块单独落盘）。
用法: python fetch_parallel.py <url> <输出文件> [块大小MB] [并发数]
"""
import os
import re
import sys
import threading
import urllib.request

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}


def probe(url):
    """返回 (总大小或 None, 是否支持 Range)。

    GitHub 的 archive 链接会 302 到 codeload，codeload 既不返回 Content-Length
    也不支持 Range（实测 Accept-Ranges 缺失，带 Range 的请求会直接吐整包），
    所以只有 Accept-Ranges: bytes 才走分块并行，其余一律单流。
    """
    try:
        req = urllib.request.Request(url, method="HEAD", headers=UA)
        with urllib.request.urlopen(req, timeout=60) as r:
            n = r.headers.get("Content-Length")
            ok = r.headers.get("Accept-Ranges", "").lower() == "bytes"
            if n and ok:
                return int(n), True
            if n:
                return int(n), False
            if ok:
                return None, "size?"
            return None, False
    except Exception:  # noqa: BLE001
        return None, False


def head_size(url):
    n, _ = probe(url)
    return n


def fetch_single(url, out, total=None):
    req = urllib.request.Request(url, headers=UA)
    got = 0
    last = -1
    with urllib.request.urlopen(req, timeout=300) as r, open(out, "wb") as f:
        while True:
            buf = r.read(1 << 20)
            if not buf:
                break
            f.write(buf)
            got += len(buf)
            pct = (got * 100 // total) if total else got // (1 << 20)
            if pct != last:
                last = pct
                print(f"进度 {pct}{'%' if total else 'MB'}", flush=True)
    size = os.path.getsize(out)
    print(f"完成(单流): {out} {size} 字节", flush=True)


def fetch(url, out, chunk_mb=4, workers=8):
    total, ranges_ok = probe(url)
    if ranges_ok == "size?":
        # Range 可用但 HEAD 没给长度：用 Range 探测总长。
        req = urllib.request.Request(url, headers=dict(UA, Range="bytes=0-0"))
        with urllib.request.urlopen(req, timeout=60) as r:
            cr = r.headers.get("Content-Range", "")
            r.read()
        m = re.match(r"bytes\s+\d+-\d+/(\d+)", cr)
        total, ranges_ok = (int(m.group(1)), True) if m else (None, False)
    if not ranges_ok:
        print("服务器不支持 Range，改用单流下载", flush=True)
        fetch_single(url, out, total)
        return
    chunk = chunk_mb * 1024 * 1024
    parts = []
    pos = 0
    while pos < total:
        parts.append((pos, min(pos + chunk, total) - 1))
        pos += chunk
    os.makedirs(out + ".parts", exist_ok=True)
    print(f"总大小 {total} 字节, {len(parts)} 块, 并发 {workers}", flush=True)

    lock = threading.Lock()
    done = [0]

    def work(idx, start, end):
        path = os.path.join(out + ".parts", f"{idx:05d}")
        want = end - start + 1
        if os.path.exists(path) and os.path.getsize(path) == want:
            with lock:
                done[0] += want
            return
        for attempt in range(6):
            try:
                req = urllib.request.Request(url, headers=dict(UA, Range=f"bytes={start}-{end}"))
                with urllib.request.urlopen(req, timeout=300) as r:
                    data = r.read()
                if len(data) != want:
                    raise IOError(f"块 {idx} 长度 {len(data)} != {want}")
                with open(path, "wb") as f:
                    f.write(data)
                with lock:
                    done[0] += want
                return
            except Exception as e:  # noqa: BLE001
                print(f"块 {idx} 第 {attempt + 1} 次失败: {e}", flush=True)
        raise SystemExit(f"块 {idx} 下载失败")

    queue = list(enumerate(parts))
    qlock = threading.Lock()

    def worker():
        while True:
            with qlock:
                if not queue:
                    return
                idx, (s, e) = queue.pop(0)
            work(idx, s, e)
            with lock:
                print(f"进度 {done[0] * 100 // total}%", flush=True)

    threads = [threading.Thread(target=worker, daemon=True) for _ in range(workers)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    with open(out, "wb") as fo:
        for idx, _ in enumerate(parts):
            with open(os.path.join(out + ".parts", f"{idx:05d}"), "rb") as fi:
                fo.write(fi.read())
    size = os.path.getsize(out)
    print(f"完成: {out} {size} 字节" + ("  (大小一致)" if size == total else "  (大小不符!)"), flush=True)


if __name__ == "__main__":
    fetch(sys.argv[1], sys.argv[2],
          int(sys.argv[3]) if len(sys.argv) > 3 else 4,
          int(sys.argv[4]) if len(sys.argv) > 4 else 8)
