# Organizer only — SELECT * FROM suspects

All activity is fictional. Never share this folder or the full organizer bundle with players before the reveal. Publish only `site/dist/`.

## What you are running

A 60-minute SQL investigation for teams of 3–4. Participants visit one website, run SQLite queries in their own browser, and download a Markdown report for you. No installs, database login, or LLM key is required. There is no live shared editor, centralized submission inbox, or automatic grading. People on separate laptops can compare their results; nominate one report writer per team.

Give participants the website URL and `participant-guide.html` only. The 18-minute demo deadline is story flavor, not a real timer. All evidence timestamps are October 16, 2026, America/New_York.

## Before the meeting (10 minutes)

1. Open the deployed website in a signed-out browser to confirm the intended audience can access it. Owner-private hosting will not admit participants; public access must be enabled before sharing widely.
2. Run `SELECT * FROM members;` and confirm 13 rows.
3. Open the printable participant guide. Have a copy available if needed.
4. Set up one submission channel or folder. Tell teams where to send their downloaded report; the website does not send it for them.
5. Keep `solutions.sql`, this guide, and `reveal.html` on the facilitator's computer only.
6. If using local hosting, follow `../README.md` and test a second laptop first. Cornell Wi-Fi may prevent device-to-device connections; a hosted link avoids this.
7. For mostly new SQL users, allow 75 minutes and demonstrate filtering and joins before starting.

## Opening script

“At 7:42 p.m., the CDS dashboard reports zero completed jobs. The demo is coming up. Thirteen members had access, a suspicious commit exists, and Slack is not helping. Your job is to explain what happened using SQL. Guessing a name is not enough: bring evidence IDs and queries. Everything in this story is fictional.”

## Run of show

| Minute | Activity | Facilitator action |
|---|---|---|
| 0–5 | Story and teams | Share link, form teams, pick call signs |
| 5–12 | SQL orientation | Demonstrate SELECT, WHERE, LIMIT; show schema and relationships |
| 12–20 | Mission 1 | Ask teams to distinguish the alert from the operation |
| 20–28 | Mission 2 | Introduce joins if needed; service account versus launcher |
| 28–36 | Mission 3 | Remind teams to follow the actual commit ID |
| 36–44 | Mission 4 | Ask what one row represents in an exported log |
| 44–52 | Mission 5 and reports | Require evidence IDs and explanations; download reports |
| 52–60 | Reveal and debrief | Open reveal.html and compare approaches |

Rotate keyboard control after every mission. All three hint levels are free. The completion checkboxes are self-checks, not correctness validation. The third hint gives a near-complete query. Use it to keep beginners participating.

## Canonical solution

Eric launched `job-884`, intending to reset demo data. The job executed `commit-demo-41`, authored by Mukund. That fictional version defaults a missing environment to production. Eric omitted the environment (`requested_env IS NULL`), and the run records `resolved_env = 'production'`.

At 19:41:58, the service account executed `DELETE FROM job_metrics`, removing 1,248 summary rows. The event is `audit-771`. A retry exported the same event twice, with ingestion IDs `ing-771a` and `ing-771b`. There was one destructive production operation, not two, affecting 1,248 rows rather than 2,496.

Rohit's `commit-demo-42` looks suspicious but was not executed by the incident job. Its actual job, `job-883`, ran in staging. It had a failed attempt affecting 0 rows and a successful cleanup affecting 85 rows. Neither operation caused the production incident.

Ella's Slack message says raw job outputs survived. This was an accidental reset of a summary table, not malicious sabotage or loss of all compute outputs.

## Evidence timeline

| Time | ID | Fact |
|---|---|---|
| 18:55 | commit-demo-41 | Mukund changes missing-env fallback from staging to production |
| 19:05 | commit-demo-42 | Rohit adds an explicitly staging-only cleanup |
| 19:12 | slack-201 | Monisha says reset must target staging explicitly |
| 19:20 | slack-209 | Eric volunteers to reset demo data |
| 19:28 | badge-088 | Eric enters fictional Upson terminal space (supporting context only) |
| 19:30 | slack-214 | Smriti records 1,248 completed-job records |
| 19:32 | slack-216 | Guanming explains collector retry IDs |
| 19:34 | job-883 / audit-770 | Staging-only cleanup succeeds after a failed attempt |
| 19:38 | job-884 | Eric submits reset with no environment |
| 19:41:55 | job-884 | Job starts on commit-demo-41 |
| 19:41:58 | audit-771 | Successful production DELETE affects 1,248 rows |
| 19:41:59 | ing-771a | First ingestion of the event |
| 19:42:01 | ing-771b | Duplicate ingestion of the same event |
| 19:42:05 | slack-220 | Bot announces empty production dashboard |
| 19:47 | slack-231 | Ella confirms raw outputs survived |

## Mission answer key and scoring

### Mission 1 — 15 points

Expected: `audit-771`, `job_metrics`, `2026-10-16 19:41:58`, 1,248 rows, successful production DELETE.

Award 5 for identifying the event, 5 for operation/table/time, 5 for affected rows plus a working query. Two raw export rows are fine at this stage; do not spoil Mission 4.

### Mission 2 — 20 points

Expected: `audit-771 → job-884 → Eric`; executing account `svc-demo-reset`.

Award 10 for correct job and launcher, 10 for a query connecting the records. A guess based on a Slack message is insufficient.

### Mission 3 — 20 points

Expected: `commit-demo-41`, Mukund; fallback changes staging to production; requested environment is NULL; resolved environment is production. `commit-demo-42` did not execute in job-884.

Award 8 for executed version, 8 for configuration mechanism, 4 for ruling out the staging cleanup.

### Mission 4 — 15 points

Expected duplicate: audit-771 appears twice. Both copies agree on rows_affected = 1248. Corrected result: operations = 1, affected_rows = 1248.

Award 5 for detecting duplicate IDs, 5 for correct count and total, 5 for sound deduplication. Do not accept `SUM(DISTINCT rows_affected)` as a general solution: separate events can affect equal row counts. MAX per event is valid here because the duplicate values agree. Discuss conflicting duplicates as a harder real-world problem.

### Mission 5 — 30 points

Award 10 for a correct causal explanation, 10 for at least three relevant evidence IDs, 5 for distinguishing partial summary loss from total output loss, and 5 for two prevention ideas.

Machine records establish execution. Slack supports stated intention. Badge location does not prove who used a computer, and physical absence does not rule out remote access.

### Hard mode (optional tie-breaker)

ROW_NUMBER result for audit-771: `ing-771b`, 1,248 rows.

Last successful production metrics-refresh job: `job-13-1`, `2026-10-16 19:07:13`, submitted_by_member_id 13 (Guanming).

Use query clarity and evidence quality before speed to break ties.

## Character roles

Mukund: unsafe default author. Ella: surviving outputs. Rohit: staging cleanup distraction. Harshaan: harmless benchmark. Vendata: stale-dashboard question. Naijei: healthy cluster check. Amit: duplicated badge scan. Monisha: reset instructions. Joy: first human reaction. Yitbrek: read-only query. Eric: incident launcher. Smriti: last known count. Guanming: collector retry explanation.

Do not turn the reveal into personal blame. The failure requires an unsafe default and insufficient permissions as well as the omitted argument.

## Debrief

Ask why the launcher differs from the executing account, why exact versions matter, and why exported rows differ from unique events. Discuss:

- Reject missing environment values instead of guessing.
- Give demo jobs staging-only credentials.
- Add a production confirmation or guard.
- Preview destructive operations and affected-row estimates.
- Deduplicate ingestion with stable source event IDs.
- Keep raw outputs and make summaries rebuildable.

## Troubleshooting

- Blank or blocked SQL engine: reload; try a current browser with WebAssembly enabled. The page serves the engine itself, with no runtime CDN dependency.
- Query errors: SQLite syntax, one statement at a time. Only SELECT, WITH, and EXPLAIN are accepted. Reading sql_text in the log does not execute that recorded command.
- Slow query: the app terminates queries after five seconds. Add filters or reduce cross joins. Notes remain intact.
- Many results: output is capped at 500 rows; CSV exports the displayed result. Use aggregation for complete totals.
- Missing notes after switching devices: progress is browser-local; export the report before changing devices. Queries and notes do not synchronize.
- Network outage: downloads can be opened in a local SQLite client. An organizer can also serve the complete participant site locally; do not double-click index.html because browser workers need HTTP.

## Rebuild and verify

From the workshop folder:

    python3 tools/build_data.py
    python3 tools/verify.py
    node tools/verify-engine.cjs

Browser smoke testing is in `tools/browser-test.cjs`. It requires Playwright and a browser installation. The workshop itself needs neither.

The dataset, schema, relationships, solutions, read-only behavior, and browser workflow were checked during creation. Browser checks passed in desktop Chrome and at a 390-pixel mobile viewport, including timeout recovery, independent browser contexts, persisted notes, and report/CSV downloads. If changing the evidence, rerun validation before using the answer key.
