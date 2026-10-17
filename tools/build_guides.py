from pathlib import Path
import json,html
R=Path(__file__).resolve().parents[1]
style='''body{font:16px/1.65 Arial,sans-serif;color:#233a2d;background:#f6f4ee;margin:0 auto;padding:40px;max-width:960px}h1{font:48px/1.1 Georgia,serif}h2{font:28px Georgia,serif;border-top:1px solid #bec9bd;padding-top:24px;margin-top:35px}h3{font-size:17px}p,li{max-width:850px}table{border-collapse:collapse;width:100%;font-size:13px}td,th{border:1px solid #c9d1c5;padding:10px;text-align:left;vertical-align:top}pre,code{background:#e4eade;padding:3px;font:13px/1.6 monospace}pre{white-space:pre-wrap;padding:14px}.kicker{font:12px monospace;letter-spacing:2px;color:#687966}.callout{padding:20px;border-left:4px solid #8da06f;background:#e8ecdf}button{padding:10px 18px;background:#244c38;color:white;border:0;cursor:pointer}@media print{body{padding:0;font-size:11pt;background:white}button{display:none}h1{font-size:30pt}h2{break-after:avoid}table,pre,.callout{break-inside:avoid}}'''
def page(title,body):return '<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+title+'</title><style>'+style+'</style><body>'+body+'</body></html>'
schema=json.loads((R/'site/dist/schema.json').read_text())
rows=''.join('<tr><th>'+s['name']+'</th><td>'+str(s['count'])+'</td><td>'+', '.join(c['name']+(' [PK]' if c['primary'] else '') for c in s['columns'])+'</td></tr>' for s in schema)
body='''<p class="kicker">CORNELL DATA SCIENCE · PARTICIPANT FIELD GUIDE</p><h1>SELECT * FROM suspects</h1><p>The Great Compute Cluster Incident</p><button onclick="window.print()">Print / save as PDF</button>
<h2>Your brief</h2><p>It is 19:42. The CDS demo starts in 18 minutes. The production dashboard shows zero completed jobs. Thirteen members had access, a suspicious commit appeared, and Slack is filling up with questions. Use the evidence to explain what happened.</p><div class="callout">All events, Slack messages, commits, and room labels are fictional. The real computecluster repository inspires the setting only. The 18-minute deadline is part of the story; the workshop lasts 60 minutes.</div>
<h2>Get started</h2><ol><li>Open the workshop link on your computer. No SQL install or database account is needed.</li><li>Enter your team call sign. Work in teams of 3–4 and rotate keyboard control.</li><li>Run <code>SELECT * FROM members;</code>. You should see 13 people.</li><li>Inspect table columns in the evidence locker. All evidence is available from the start.</li><li>Follow the five missions. Save evidence IDs and your reasoning in each mission's notes.</li><li>Download your incident report and send it to the facilitator using their chosen channel.</li></ol><p>Each browser has an independent workspace. Notes and queries save locally; they do not synchronize across teammates or devices. Mission checkboxes are self-checks, not grading. Hints are free.</p>
<h2>The cast and setting</h2><p>Mukund, Ella, Rohit, Harshaan, Vendata, Naijei, Amit, Monisha, Joy, Yitbrek, Eric, Smriti, and Guanming.</p><p>Gates Hall, Duffield Hall, Upson Hall, and Rhodes Hall. The room descriptions in the dataset are fictional. Being in a room is supporting context, not proof of remote computer activity.</p>
<h2>Five missions</h2><table><tr><th>Mission</th><th>Question</th><th>Deliverable</th></tr><tr><td>1 · Find the incident</td><td>What successful operation emptied the production dashboard's backing table?</td><td>Event ID, time, table, affected rows</td></tr><tr><td>2 · Trace the launcher</td><td>Which job executed it, and who submitted that job?</td><td>Joined evidence and launcher</td></tr><tr><td>3 · Follow the version</td><td>What exact code ran, and how did configuration affect it?</td><td>Commit ID, diff, requested and resolved environment</td></tr><tr><td>4 · Count unique events</td><td>Are exported rows the same thing as unique operations?</td><td>Corrected operation count and affected-row total</td></tr><tr><td>5 · Explain the incident</td><td>What happened, what survives, and what rules out the distraction?</td><td>Report with at least three evidence IDs and prevention ideas</td></tr></table>
<h2>Evidence schema</h2><p>287 records across seven tables. PK means primary key. All times use <code>YYYY-MM-DD HH:MM:SS</code> on October 16, 2026, America/New_York, so chronological text comparisons work.</p><table><tr><th>Table</th><th>Rows</th><th>Columns</th></tr>'''+rows+'''</table>
<h3>Join map</h3><pre>query_logs.job_id → job_runs.job_id
job_runs.submitted_by_member_id → members.member_id
job_runs.commit_id → git_commits.commit_id
git_commits.author_member_id → members.member_id
slack_messages.member_id → members.member_id
badge_events.member_id → members.member_id
badge_events.location_id → locations.location_id</pre>
<p><code>source_event_id</code> identifies an original event; <code>ingestion_id</code> identifies an exported copy. For badges, <code>badge_event_id</code> identifies the exported record. <code>event_time</code> is when an action occurred; <code>ingested_at</code> is when a collector recorded it. <code>rows_affected</code> counts writes; SELECT events use zero. NULL Slack member IDs represent bot messages. NULL configuration values mean omitted values.</p>
<h2>SQL field guide</h2><pre>-- Inspect a table
SELECT * FROM locations LIMIT 20;

-- Filter and sort
SELECT message_id, sent_at, body
FROM slack_messages
WHERE channel = 'demo-night'
ORDER BY sent_at;

-- Join two tables
SELECT m.name, b.event_time, b.direction
FROM members m
JOIN badge_events b ON m.member_id = b.member_id;

-- Count per group
SELECT channel, COUNT(*) AS messages
FROM slack_messages
GROUP BY channel;

-- Find repeated IDs
SELECT source_event_id, COUNT(*) AS copies
FROM badge_events
GROUP BY source_event_id
HAVING COUNT(*) > 1;

-- Build a reusable intermediate result
WITH recent AS (
  SELECT * FROM slack_messages
  WHERE sent_at >= '2026-10-16 19:00:00'
)
SELECT * FROM recent ORDER BY sent_at;</pre><p>Use single quotes around text, <code>IS NULL</code> for missing values, and <code>LEFT JOIN</code> when unmatched rows must remain. The website accepts one SELECT, WITH, or EXPLAIN statement at a time. It displays up to 500 rows and stops queries after five seconds. Downloaded CSV contains the displayed rows.</p>
<h2>Report template</h2><pre>Team:
Our finding:
Incident time / event ID:
Job / launcher:
Executed commit and configuration:
Three evidence IDs and what each proves:
Ruled-out suspect and supporting evidence:
Distinct destructive operations / affected rows:
What data survived:
Two prevention ideas:</pre>
<h2>Optional hard mode</h2><p>Use ROW_NUMBER() to keep the latest ingested copy of each audit event. Find the last successful production metrics-refresh job before the incident.</p><h2>Scoring</h2><p>Incident: 15 · Launcher: 20 · Version and configuration: 20 · Corrected counts: 15 · Evidence-backed report: 30. Evidence quality and clear queries beat speed.</p><p class="kicker">FOLLOW THE RECORDS. CHECK YOUR ASSUMPTIONS.</p>'''
(R/'site/dist/participant-guide.html').write_text(page('SQL Casefiles — Participant guide',body))
reveal='''<p class="kicker">ORGANIZER ONLY · REVEAL SHEET</p><h1>The case, reconstructed.</h1><p>Do not share until teams have submitted their reports.</p><button onclick="window.print()">Print / save as PDF</button><h2>01 / The operation</h2><p>At <strong>19:41:58</strong>, <code>audit-771</code> records a successful production <code>DELETE FROM job_metrics</code>. It affects <strong>1,248 summary rows</strong>.</p><h2>02 / The launcher</h2><p><code>audit-771 → job-884 → Eric</code>. The executing account is <code>svc-demo-reset</code>; Eric submitted the job. A service account is not the human launcher.</p><h2>03 / The configuration trap</h2><p>The job executed Mukund's <code>commit-demo-41</code>. Its fallback changed from staging to production. Eric supplied no environment, so the job resolved to production.</p><div class="callout">Missing argument → unsafe default → production reset.</div><h2>04 / The misleading commit</h2><p>Rohit's <code>commit-demo-42</code> ran as <code>job-883</code>, explicitly in staging. Its successful cleanup affected 85 staging rows. It was not the code executed by the production incident job.</p><h2>05 / The duplicate</h2><p><code>ing-771a</code> and <code>ing-771b</code> are two ingestions of one source event. The correct result is <strong>one destructive production operation, 1,248 rows</strong>—not two operations or 2,496 rows.</p><h2>06 / The impact and intention</h2><p>Eric's <code>slack-209</code> describes a demo reset. Ella's <code>slack-231</code> confirms the raw outputs survived. The evidence supports an accidental summary-table reset.</p><h2>What should the system have done?</h2><ul><li>Require an explicit environment.</li><li>Give demo reset jobs staging-only permissions.</li><li>Guard destructive production operations.</li><li>Deduplicate audit ingestion by source event ID.</li><li>Make summary tables rebuildable from raw outputs.</li></ul><p>Discuss the launcher, unsafe code default, and missing safeguards separately. This fictional incident is a lesson in evidence and system design, not personal blame.</p>'''
(R/'organizer/reveal.html').write_text(page('Organizer only — The reveal',reveal))
p=R/'README.md';p.write_text(p.read_text().replace('standalone organizer reveal presentation. Open in a browser, use arrow keys or buttons.','standalone printable organizer reveal sheet. Open in a browser.'))
print('Built participant guide and separate organizer reveal sheet.')
