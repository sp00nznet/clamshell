#!/bin/sh
# azahar-web: builds the browser player and serves it. See README, Getting Started.
exec python3 "$(dirname "$0")/tools/setup.py" "$@"
