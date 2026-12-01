// src/slic3r/GUI/RemoteAPI/RemoteAPIConfig.cpp
#include "RemoteAPIConfig.hpp"

#include "libslic3r/AppConfig.hpp"
#include "slic3r/GUI/GUI_App.hpp"

#include <boost/log/trivial.hpp>
#include <openssl/rand.h>

#include <boost/filesystem.hpp>
#include <cstdlib>
#include <fstream>
#include <string>
#include <nlohmann/json.hpp>

#ifdef _WIN32
#include <process.h>
#define ORCA_GETPID _getpid
#else
#include <unistd.h>
#define ORCA_GETPID getpid
#endif

namespace Slic3r { namespace GUI { namespace RemoteAPI {

Config Config::load()
{
    AppConfig *app_config = wxGetApp().app_config;
    Config     cfg;
    cfg.enabled  = app_config->get_bool("remote_api_enabled");
    cfg.bind_lan = app_config->get_bool("remote_api_bind_lan");
    if (app_config->has("remote_api_notify")) {
        cfg.notify = app_config->get_bool("remote_api_notify");
    } else {
        cfg.notify = true;
        app_config->set_bool("remote_api_notify", true); // persist default so the Preferences checkbox reflects it
    }
    if (app_config->has("remote_api_port")) {
        try { cfg.port = std::stoi(app_config->get("remote_api_port")); }
        catch (...) { cfg.port = 13130; }
    }
    cfg.token = app_config->get("remote_api_token");
    if (cfg.token.empty()) {
        cfg.token = generate_token();
        app_config->set("remote_api_token", cfg.token);
        // No save() here: AppConfig is dirty-flagged and the idle handler persists it.
    }
    return cfg;
}

void Config::save() const
{
    AppConfig *app_config = wxGetApp().app_config;
    app_config->set_bool("remote_api_enabled", enabled);
    app_config->set_bool("remote_api_bind_lan", bind_lan);
    app_config->set_bool("remote_api_notify", notify);
    app_config->set("remote_api_port", std::to_string(port));
    app_config->set("remote_api_token", token);
    app_config->save();
}

std::string Config::generate_token()
{
    // std::random_device is not required by the standard to be a CSPRNG - on MinGW
    // it is a fixed deterministic sequence - and this token is the only thing
    // guarding the API once the user opts into LAN binding. Use OpenSSL's CSPRNG,
    // as Utils/OrcaCloudServiceAgent.cpp already does for PKCE secrets.
    static const char hex[] = "0123456789abcdef";
    unsigned char     bytes[16];
    if (RAND_bytes(bytes, sizeof(bytes)) != 1) {
        // Fail closed: an empty token makes check_token() reject every request,
        // which is the safe outcome. Never fall back to a weaker generator.
        BOOST_LOG_TRIVIAL(error) << "RemoteAPI: CSPRNG unavailable, refusing to generate a guessable token";
        return {};
    }
    std::string tok(2 * sizeof(bytes), '0');
    for (size_t i = 0; i < sizeof(bytes); ++i) {
        tok[2 * i]     = hex[bytes[i] >> 4];
        tok[2 * i + 1] = hex[bytes[i] & 0x0F];
    }
    return tok;
}

// --- Discovery -------------------------------------------------------------------
// orcaslicer-mcp's discovery.py reads, best first: a running build's app.remote_api_*
// keys from <OrcaSlicer datadir>/OrcaSlicer.conf, then
// orca_plugins/plugin_data/*/connection.json written by the plugin while it runs.
// This fork's datadir carries a different name, so neither of the first two paths can
// see it: publish the plugin-style file instead, in upstream OrcaSlicer's datadir,
// which is where the connector looks. The token is the same one the server checks; the
// file is removed again when the API stops, so a stale entry cannot outlive the app
// (and if the process dies, the pid in the file lets the connector notice).
static boost::filesystem::path discovery_dir()
{
#ifdef _WIN32
    if (const char *appdata = std::getenv("APPDATA"); appdata && *appdata)
        return boost::filesystem::path(appdata) / "OrcaSlicer";
    if (const char *profile = std::getenv("USERPROFILE"); profile && *profile)
        return boost::filesystem::path(profile) / "AppData" / "Roaming" / "OrcaSlicer";
#elif defined(__APPLE__)
    if (const char *home = std::getenv("HOME"); home && *home)
        return boost::filesystem::path(home) / "Library" / "Application Support" / "OrcaSlicer";
#else
    if (const char *xdg = std::getenv("XDG_CONFIG_HOME"); xdg && *xdg)
        return boost::filesystem::path(xdg) / "OrcaSlicer";
    if (const char *home = std::getenv("HOME"); home && *home)
        return boost::filesystem::path(home) / ".config" / "OrcaSlicer";
#endif
    return {};
}

static boost::filesystem::path discovery_file()
{
    const boost::filesystem::path dir = discovery_dir();
    if (dir.empty())
        return {};
    return dir / "orca_plugins" / "plugin_data" / "snapmaker_orca_remote_api" / "connection.json";
}

void Config::write_discovery() const
{
    const boost::filesystem::path file = discovery_file();
    if (file.empty() || token.empty())
        return;
    try {
        boost::filesystem::create_directories(file.parent_path());
        nlohmann::json j = {
            // The connector only accepts files that name this product.
            { "product", "orcaslicer-mcp-plugin" },
            { "name",    "Snapmaker Orca Remote API" },
            { "url",     "http://127.0.0.1:" + std::to_string(port) },
            { "token",   token },
            { "pid",     static_cast<int>(ORCA_GETPID()) },
        };
        std::ofstream out(file.string(), std::ios::binary | std::ios::trunc);
        out << j.dump(2) << std::endl;
    } catch (const std::exception &e) {
        // Discovery is a convenience: the connector can still be pointed at the address
        // and token by hand (ORCA_API_URL / ORCA_API_TOKEN), so never fail the start.
        BOOST_LOG_TRIVIAL(warning) << "RemoteAPI: could not write discovery file: " << e.what();
    }
}

void Config::remove_discovery()
{
    const boost::filesystem::path file = discovery_file();
    if (file.empty())
        return;
    boost::system::error_code ec;
    boost::filesystem::remove(file, ec);
}

}}} // namespace
