#!/bin/bash
cd "$(dirname "$0")" || exit 1
printf 'SQL workshop starting. Open http://localhost:8080 on this laptop.\n'
printf 'Other laptops on the same reachable network: use http://YOUR_WIFI_IP:8080\n'
printf 'Keep this window open. Press Control+C to stop.\n'
python3 -m http.server 8080 --bind 0.0.0.0 --directory site/dist
