# Added by azahar-web (2026-11-30): the browser frontend.
if (NOT EMSCRIPTEN)
    message(FATAL_ERROR "citra_web only builds with Emscripten (emcmake cmake ...)")
endif()

add_executable(citra_web citra_web.cpp)
set_target_properties(citra_web PROPERTIES SUFFIX ".html")
target_link_libraries(citra_web PRIVATE citra_common citra_core video_core audio_core input_common)

set(CITRA_WEB_SHELL "${PROJECT_SOURCE_DIR}/web/shell.html")
target_link_options(citra_web PRIVATE
    --shell-file "${CITRA_WEB_SHELL}"
    -lidbfs.js
    # main() runs on a pthread so the emulator loop can block; the page thread stays free.
    -sPROXY_TO_PTHREAD=1
    # Emulator threads (CPU, audio, timing, input) plus headroom; more are created on demand.
    -sPTHREAD_POOL_SIZE=8
    -sSTACK_SIZE=4MB
    -sDEFAULT_PTHREAD_STACK_SIZE=2MB
    # The emulator settles at about 613 MB (phase-lock-3ds, hanging); start there so it rarely grows.
    # A 1 GB ceiling (not 2 GB) keeps what a browser reserves per page small: Safari failed to
    # start a second game in the same tab with a 2 GB ceiling.
    -sINITIAL_MEMORY=640MB
    -sMAXIMUM_MEMORY=1GB
    -sALLOW_MEMORY_GROWTH=1
    -sINVOKE_RUN=0
    -sEXIT_RUNTIME=0
    -sENVIRONMENT=web,worker
    -sEXPORTED_FUNCTIONS=_main,_malloc
    -sEXPORTED_RUNTIME_METHODS=FS,IDBFS,callMain,wasmMemory,UTF8ToString,addRunDependency,removeRunDependency
)
set_property(TARGET citra_web APPEND PROPERTY LINK_DEPENDS "${CITRA_WEB_SHELL}")

# Ship the licenses with the binary: the GPL text and every linked library's notice.
add_custom_command(TARGET citra_web POST_BUILD
    COMMAND ${CMAKE_COMMAND} -E copy "${PROJECT_SOURCE_DIR}/LICENSE.txt" "$<TARGET_FILE_DIR:citra_web>/LICENSE.txt"
    COMMAND ${CMAKE_COMMAND} -DSRC=${PROJECT_SOURCE_DIR} -DEMSCRIPTEN_ROOT=${EMSCRIPTEN_ROOT_PATH}
            -DOUT=$<TARGET_FILE_DIR:citra_web>/third-party-notices.txt -P "${PROJECT_SOURCE_DIR}/web/notices.cmake"
    VERBATIM)
