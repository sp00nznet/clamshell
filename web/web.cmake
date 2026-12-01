# Added by azahar-web (2026-11-30). Cache settings for the browser build:
#   emcmake cmake -S . -B build-web -G Ninja -C web/web.cmake
# Everything the browser can't use is switched off here, not deleted from the tree.
set(CMAKE_BUILD_TYPE Release CACHE STRING "")
set(ENABLE_WEB ON CACHE BOOL "")
set(ENABLE_QT OFF CACHE BOOL "")
set(ENABLE_SDL2 OFF CACHE BOOL "")
set(ENABLE_TESTS OFF CACHE BOOL "")
set(ENABLE_ROOM OFF CACHE BOOL "")
set(ENABLE_WEB_SERVICE OFF CACHE BOOL "")
set(ENABLE_SCRIPTING OFF CACHE BOOL "")
set(ENABLE_GDBSTUB OFF CACHE BOOL "")
set(ENABLE_CUBEB OFF CACHE BOOL "")
set(ENABLE_OPENAL OFF CACHE BOOL "")
set(ENABLE_LIBUSB OFF CACHE BOOL "")
set(ENABLE_OPENGL OFF CACHE BOOL "")
set(ENABLE_VULKAN OFF CACHE BOOL "")
set(ENABLE_DISCORD_RPC OFF CACHE BOOL "")
set(ENABLE_SSE42 OFF CACHE BOOL "")
# No keys in the build: homebrew .3dsx files don't need them.
set(ENABLE_BUILTIN_KEYBLOB OFF CACHE BOOL "")
set(ENABLE_LTO OFF CACHE BOOL "")
set(CITRA_USE_PRECOMPILED_HEADERS OFF CACHE BOOL "")
set(CITRA_WARNINGS_AS_ERRORS OFF CACHE BOOL "")
