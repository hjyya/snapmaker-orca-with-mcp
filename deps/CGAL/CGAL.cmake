# CGAL (header-only) - see apply_patch.cmake for why this pulls the release zip
# instead of the GitHub archive zip.
Snapmaker_Orca_add_cmake_project(
    CGAL
    # The GitHub archive (archive/refs/tags/v5.4.zip) is 137 MB and codeload
    # refuses Range requests, so behind a throttled proxy it only arrives as one
    # ~50 KB/s stream (>45 min). The release asset is the same library in the
    # merged source layout (36 MB) and does support Range, so it downloads in
    # parallel in ~2 min. Hash is of the file in deps/DL_CACHE/CGAL.
    URL      https://github.com/CGAL/cgal/releases/download/v5.4/CGAL-5.4.zip
    URL_HASH SHA256=b0a16738fac6de5e8d7ead7687c0ad2a72a9307c363d502b7f0e4ae8e2ddeddb
    PATCH_COMMAND ${CMAKE_COMMAND}
        -DSRC_DIR=${CMAKE_CURRENT_BINARY_DIR}/dep_CGAL-prefix/src/dep_CGAL
        -DPATCH_FILE=${CMAKE_CURRENT_LIST_DIR}/0001-clang19.patch
        -P ${CMAKE_CURRENT_LIST_DIR}/apply_patch.cmake
    DEPENDS dep_Boost dep_GMP dep_MPFR
)

include(GNUInstallDirs)
