#!/data/data/com.termux/files/usr/bin/bash
export TMPDIR=/data/data/com.termux/files/usr/tmp
cd "$(dirname "$0")"
tmux kill-session -t =fun-sites 2>/dev/null
tmux new -d -s fun-sites 'python -m http.server 8000 --bind 127.0.0.1'
