# Added by azahar-web (2026-12-01). Writes third-party-notices.txt next to the built player:
# the license of everything linked into citra_web.wasm, so it ships with the binary.
#   cmake -DSRC=<repo> -DEMSCRIPTEN_ROOT=<emscripten dir> -DOUT=<file> -P web/notices.cmake
# Run by src/citra_web/CMakeLists.txt after each link. Keep the list in step with the link line.

set(entries
    # name, where it's from, license file (relative to SRC. EM: Emscripten's tree. HEAD: see below).
    # No semicolons in these strings: CMake would split the entry.
    "Azahar (Citra) emulator core|https://github.com/azahar-emu/azahar|LICENSE.txt"
    "Azahar, files under GPLv2 or any later version|https://github.com/azahar-emu/azahar|misc/licenses/gplv2.txt"
    "Boost (serialization, iostreams, headers)|https://www.boost.org|externals/boost/LICENSE_1_0.txt"
    "Crypto++ (cryptopp-modern)|https://github.com/cryptopp-modern/cryptopp-modern|externals/cryptopp/LICENSE"
    "dds-ktx|https://github.com/septag/dds-ktx|externals/dds-ktx/LICENSE"
    "ENet|https://github.com/lsalzman/enet|externals/enet/LICENSE"
    "FAAD2. Code from FAAD2 is copyright (c) Nero AG, www.nero.com|https://github.com/knik0/faad2|externals/faad2/faad2/COPYING"
    "{fmt}|https://github.com/fmtlib/fmt|externals/fmt/LICENSE"
    "GameMode client header|https://github.com/FeralInteractive/gamemode|HEAD:externals/gamemode/include/gamemode_client.h"
    "cpp-httplib|https://github.com/yhirose/cpp-httplib|HEAD:externals/httplib/httplib.h"
    "JSON for Modern C++|https://github.com/nlohmann/json|HEAD:externals/json/json.hpp"
    "LibreSSL (OpenSSL and SSLeay licenses)|https://www.libressl.org|externals/libressl/COPYING"
    "LodePNG|https://github.com/lvandeve/lodepng|externals/lodepng/lodepng/LICENSE"
    "microtar|https://github.com/rxi/microtar|externals/microtar/LICENSE"
    "nihstro|https://github.com/neobrain/nihstro|externals/nihstro/license.txt"
    "robin-map|https://github.com/Tessil/robin-map|externals/dynarmic/externals/robin-map/LICENSE"
    "SoundTouch (LGPL-2.1)|https://codeberg.org/soundtouch/soundtouch|externals/soundtouch/COPYING.TXT"
    "Teakra|https://github.com/wwylele/teakra|externals/teakra/LICENSE"
    "xxHash|https://github.com/Cyan4973/xxHash|externals/xxHash/LICENSE"
    "Zstandard|https://github.com/facebook/zstd|externals/zstd/LICENSE"
    "Open-source system archives (system font from Montserrat and GNU Unifont 10.0.05. Unifont is GPLv2 or later with a font embedding exception, see the GPLv2 text above)|https://github.com/B3n30/citra_system_archives|externals/open_source_archives/Readme.md"
    "Montserrat font|https://github.com/JulietaUla/Montserrat|web/licenses/Montserrat-OFL.txt"
    "Emscripten runtime|https://emscripten.org|EM:LICENSE"
    "musl libc (via Emscripten)|https://musl.libc.org|EM:system/lib/libc/musl/COPYRIGHT"
    "libc++ (via Emscripten)|https://libcxx.llvm.org|EM:system/lib/libcxx/LICENSE.TXT"
    "libc++abi (via Emscripten)|https://libcxx.llvm.org|EM:system/lib/libcxxabi/LICENSE.TXT"
    "libunwind (via Emscripten)|https://llvm.org|EM:system/lib/libunwind/LICENSE.TXT"
    "compiler-rt (via Emscripten)|https://compiler-rt.llvm.org|EM:system/lib/compiler-rt/LICENSE.TXT"
)

set(text "Third-party software in this build of azahar-web (citra_web.wasm and citra_web.js).\n")
string(APPEND text "The player as a whole is GPL-3.0-or-later. Its source is linked from the page footer.\n")
foreach(entry IN LISTS entries)
    string(REPLACE "|" ";" parts "${entry}")
    list(GET parts 0 name)
    list(GET parts 1 url)
    list(GET parts 2 file)
    # HEAD: a header-only library. Its notice is the comment before the first # line.
    set(head OFF)
    if (file MATCHES "^HEAD:(.*)$")
        set(head ON)
        set(file ${CMAKE_MATCH_1})
    endif()
    if (file MATCHES "^EM:(.*)$")
        set(path "${EMSCRIPTEN_ROOT}/${CMAKE_MATCH_1}")
    else()
        set(path "${SRC}/${file}")
    endif()
    if (NOT EXISTS "${path}")
        message(FATAL_ERROR "notices: missing license file ${path}")
    endif()
    file(READ "${path}" body)
    if (head)
        string(FIND "${body}" "\n#" cut)
        string(SUBSTRING "${body}" 0 ${cut} body)
    endif()
    string(APPEND text "\n================================================================\n${name}\n${url}\n================================================================\n\n${body}\n")
endforeach()
file(WRITE "${OUT}" "${text}")
