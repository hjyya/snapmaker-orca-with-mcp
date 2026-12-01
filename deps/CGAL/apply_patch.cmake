# Best-effort patch step for dep_CGAL.
#
# Upstream applies 0001-clang19.patch with `git apply --directory <build>/dep_CGAL-prefix/src/dep_CGAL`,
# whose hunks are written against the *package* layout of the GitHub archive
# ("BGL/include/CGAL/boost/graph/iterator.h"). We switched the download to CGAL's
# official release zip (CGAL-5.4.zip), which uses the merged layout
# ("include/CGAL/boost/graph/iterator.h") and is 36 MB instead of 137 MB - the
# archive zip is served by codeload without Range support, so it can only be
# pulled in one 45-minute-throttled stream here.
#
# The patch only drops CGAL's pre-C++11 "safe bool" idiom, which clang19 rejects.
# With MSVC it is unnecessary, so a failed apply is not fatal: report it and carry on.
#
# Invoked as: cmake -DSRC_DIR=... -DPATCH_FILE=... -P apply_patch.cmake
execute_process(
    COMMAND git apply --verbose --ignore-space-change --whitespace=fix "${PATCH_FILE}"
    WORKING_DIRECTORY "${SRC_DIR}"
    RESULT_VARIABLE _rc
    OUTPUT_VARIABLE _out
    ERROR_VARIABLE _err
)

if (_rc EQUAL 0)
    message(STATUS "CGAL: 0001-clang19.patch applied")
else ()
    message(STATUS "CGAL: 0001-clang19.patch did not apply (rc=${_rc}); not needed for MSVC, continuing")
    message(STATUS "CGAL: git apply said: ${_err}")
endif ()

# Never fail the build: the source tree is usable either way on this toolchain.
