# SELECT * FROM suspects — complete SQL workshop

A fictional Cornell Data Science incident investigation for a 60-minute DE meeting.

## Hosting status

The complete site is built and browser-tested locally. Hosted upload was blocked by automatic approval review pending explicit approval to upload the fictional member records. No hosted link is live yet. The local hosting option below is available now.

## What to share

Share the participant website URL. Everyone opens the same link on their own computer and gets an independent SQLite query workspace. Teams should compare findings and nominate one person to download and submit the final report. No account is needed once public access is enabled.

The app saves progress only in that browser. There is no shared editing, automatic grading, central submission inbox, or real Slack/GitHub connection. All activity is fictional. The local organizer materials contain spoilers and must not be put on the participant site.

## Bundle contents

- `site/dist/`: participant website, SQL engine, 287-record database, reproducible SQL setup, printable guide.
- `organizer/FACILITATOR.md`: run of show, answer key, scoring, troubleshooting.
- `organizer/solutions.sql`: executable solutions.
- `organizer/reveal.html`: standalone printable organizer reveal sheet. Open in a browser.
- `tools/build_data.py`: deterministic dataset generator.
- `tools/verify.py` and `tools/verify-engine.cjs`: dataset and SQL-engine checks.

## Run locally (backup or your own hosting)

On the host laptop, open a terminal in this folder and run:

    python3 -m http.server 8080 --bind 0.0.0.0 --directory site/dist

Open http://localhost:8080 on that laptop. Other computers on the same reachable network use `http://HOST_LAN_IP:8080`, replacing HOST_LAN_IP with the host's Wi-Fi IPv4 address. Allow incoming connections if your firewall asks. Keep the host laptop awake. Stop with Ctrl+C.

Campus or guest Wi-Fi may isolate devices; test from a second computer before the meeting. A deployed HTTPS website is the recommended workshop path. A local server alone does not provide remote internet access.

Host only `site/dist/` on any static host. It contains everything required; there is no build step, backend, API key, external font, or runtime CDN dependency. Use the participant-only ZIP for third-party static hosting. Never upload the complete organizer ZIP as the website root.

## Design and provenance

The technical setting is inspired by https://github.com/CornellDataScience/computecluster (Slurm, shared storage, jobs). All commit IDs, diffs, messages, room labels, and activity are fabricated for teaching. Gates, Upson, Duffield, and Rhodes are Cornell building names; fictional workshop spaces do not describe actual cluster locations.

SQLite runs through vendored sql.js 1.13.0, licensed under MIT; see `site/dist/vendor/SQL-JS-LICENSE.txt`. Every query uses a fresh read-only database in a worker. The database download contains evidence, not an answer table. Players can inspect all evidence; this is a learning exercise, not a tamper-proof exam.
