#!/bin/bash
# Serves this folder at http://localhost:8000 and opens the tracker.
cd "$(dirname "$0")"
(sleep 1 && open "http://localhost:8000/index.html") &
python3 -m http.server 8000
