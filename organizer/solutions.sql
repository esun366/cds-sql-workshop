-- ORGANIZER ONLY: all evidence is fictional. Do not put this file in the participant site.
-- Mission 1: raw export contains two copies of audit-771; DISTINCT shows the event once.
SELECT DISTINCT source_event_id, event_time, table_name, rows_affected
FROM query_logs
WHERE environment = 'production' AND operation = 'DELETE' AND status = 'SUCCEEDED';

-- Mission 2: the executing service account is not the human launcher.
SELECT DISTINCT q.source_event_id, j.job_id, m.name, j.service_account
FROM query_logs q
JOIN job_runs j ON q.job_id = j.job_id
JOIN members m ON j.submitted_by_member_id = m.member_id
WHERE q.source_event_id = 'audit-771';

-- Mission 3: follow the exact deployed version and explicit configuration.
SELECT j.job_id, m.name AS author, j.requested_env, j.resolved_env,
       c.commit_id, c.file_path, c.message, c.diff
FROM job_runs j
JOIN git_commits c ON j.commit_id = c.commit_id
JOIN members m ON c.author_member_id = m.member_id
WHERE j.job_id = 'job-884';

-- Rule out the suspicious staging cleanup using its actual run, not its title.
SELECT j.job_id, c.commit_id, m.name AS author, j.resolved_env,
       q.source_event_id, q.status, q.rows_affected
FROM job_runs j
JOIN git_commits c ON c.commit_id = j.commit_id
JOIN members m ON m.member_id = c.author_member_id
JOIN query_logs q ON q.job_id = j.job_id
WHERE c.commit_id = 'commit-demo-42';

-- Mission 4: establish that event copies agree before using MAX to deduplicate.
SELECT source_event_id, COUNT(*) AS copies,
       COUNT(DISTINCT rows_affected) AS distinct_affected_counts,
       MIN(rows_affected) AS minimum_rows, MAX(rows_affected) AS maximum_rows
FROM query_logs
GROUP BY source_event_id
HAVING COUNT(*) > 1;

WITH events AS (
 SELECT source_event_id, MAX(rows_affected) AS affected
 FROM query_logs
 WHERE environment = 'production' AND operation = 'DELETE' AND status = 'SUCCEEDED'
 GROUP BY source_event_id
)
SELECT COUNT(*) AS operations, SUM(affected) AS affected_rows FROM events;

-- Mission 5: intention and impact. LEFT JOIN retains bot alerts with NULL member_id.
SELECT s.message_id, COALESCE(m.name, 'BOT') AS sender, s.sent_at, s.body
FROM slack_messages s LEFT JOIN members m ON m.member_id = s.member_id
WHERE s.sent_at >= '2026-10-16 19:00:00'
ORDER BY s.sent_at;

-- Optional: the latest ingested copy per original event.
WITH ranked AS (
 SELECT *, ROW_NUMBER() OVER (
   PARTITION BY source_event_id ORDER BY ingested_at DESC, ingestion_id DESC
 ) AS copy_rank
 FROM query_logs
)
SELECT source_event_id, ingestion_id, rows_affected
FROM ranked WHERE copy_rank = 1 AND source_event_id = 'audit-771';

-- Optional: last successful production metrics refresh before the deletion.
SELECT job_id, started_at, submitted_by_member_id
FROM job_runs
WHERE job_name = 'metrics-refresh' AND resolved_env = 'production'
  AND status = 'SUCCEEDED' AND started_at < '2026-10-16 19:41:58'
ORDER BY started_at DESC LIMIT 1;
