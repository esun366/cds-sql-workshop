from pathlib import Path
import sqlite3, json, random
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'site/dist'
path=OUT/'case.sqlite'
path.unlink(missing_ok=True)
db=sqlite3.connect(path)
db.executescript('''
PRAGMA foreign_keys=ON;
CREATE TABLE members(member_id INTEGER PRIMARY KEY, name TEXT NOT NULL);
CREATE TABLE locations(location_id TEXT PRIMARY KEY, building TEXT NOT NULL, space TEXT NOT NULL);
CREATE TABLE badge_events(badge_event_id TEXT PRIMARY KEY, source_event_id TEXT NOT NULL, member_id INTEGER REFERENCES members, location_id TEXT REFERENCES locations, event_time TEXT NOT NULL, direction TEXT NOT NULL, ingested_at TEXT NOT NULL);
CREATE TABLE slack_messages(message_id TEXT PRIMARY KEY, member_id INTEGER REFERENCES members, channel TEXT NOT NULL, sent_at TEXT NOT NULL, thread_id TEXT, body TEXT NOT NULL);
CREATE TABLE git_commits(commit_id TEXT PRIMARY KEY, author_member_id INTEGER REFERENCES members, committed_at TEXT NOT NULL, repository TEXT NOT NULL, file_path TEXT NOT NULL, message TEXT NOT NULL, diff TEXT NOT NULL);
CREATE TABLE job_runs(job_id TEXT PRIMARY KEY, submitted_by_member_id INTEGER REFERENCES members, commit_id TEXT REFERENCES git_commits, job_name TEXT NOT NULL, submitted_at TEXT NOT NULL, started_at TEXT NOT NULL, requested_env TEXT, resolved_env TEXT NOT NULL, service_account TEXT NOT NULL, status TEXT NOT NULL);
CREATE TABLE query_logs(ingestion_id TEXT PRIMARY KEY, source_event_id TEXT NOT NULL, job_id TEXT REFERENCES job_runs, event_time TEXT NOT NULL, ingested_at TEXT NOT NULL, environment TEXT NOT NULL, actor_account TEXT NOT NULL, operation TEXT NOT NULL, table_name TEXT NOT NULL, sql_text TEXT NOT NULL, status TEXT NOT NULL, rows_affected INTEGER NOT NULL);
''')
names='Mukund Ella Rohit Harshaan Vendata Naijei Amit Monisha Joy Yitbrek Eric Smriti Guanming'.split()
def insert(table, values):
    db.execute('INSERT INTO '+table+' VALUES ('+','.join('?' for _ in values)+')',values)
def ts(t): return '2026-10-16 '+t
for i,name in enumerate(names,1): insert('members',(i,name))
for loc,b,s in [('gates','Gates Hall','Investigation room'),('duffield','Duffield Hall','Demo lounge'),('upson','Upson Hall','Terminal station'),('rhodes','Rhodes Hall','Benchmark corner')]: insert('locations',(loc,b,s+' (fictional workshop space)'))
# Ordinary campus activity, balanced across the cast. Location is supporting context only.
for i in range(1,14):
    loc=['gates','duffield','upson','rhodes'][(i-1)%4]
    for n,(time,direction) in enumerate([('18:05:00','IN'),('18:35:00','OUT'),('19:05:00','IN'),('19:20:00','OUT')]):
        e=f'badge-{i:02}-{n}'
        insert('badge_events',(e,e,i,loc,ts(time),direction,ts(time)))
insert('badge_events',('badge-088','badge-088',11,'upson',ts('19:28:00'),'IN',ts('19:28:01')))
insert('badge_events',('badge-089','badge-088',11,'upson',ts('19:28:00'),'IN',ts('19:28:03')))
insert('badge_events',('badge-090','badge-07-2',7,'upson',ts('19:05:00'),'IN',ts('19:05:04')))
repo='CornellDataScience/computecluster'
for i in range(1,14):
    for k in range(2):
        cid=f'commit-demo-{100+i*2+k}'
        filename=['jobs/check_status.py','services/metrics_reader.py'][k]
        insert('git_commits',(cid,i,ts(f'18:{i+k*15:02}:00'),repo,filename,['Improve status output','Document metrics query'][k],['- print(status)\n+ print("Status:", status)','+ # Read metrics without changing stored rows'][k]))
insert('git_commits',('commit-demo-41',1,ts('18:55:00'),repo,'jobs/reset_demo.py','Simplify reset environment configuration','- env = args.env or "staging"\n+ env = args.env or "production"\n  connection = connect(env)\n  connection.execute("DELETE FROM job_metrics")'))
insert('git_commits',('commit-demo-42',3,ts('19:05:00'),repo,'jobs/cleanup_staging.py','Remove stale job records','+ env = "staging"\n+ assert env == "staging"\n+ connect(env).execute("DELETE FROM job_metrics WHERE is_demo = 1")'))
for i in range(1,14):
    for k in range(4):
        jid=f'job-{i:02}-{k}'
        time=ts(f'19:{k*7:02}:{i:02}')
        env='staging' if k==2 else 'production'
        jobname='benchmark' if i==4 else ['health-check','metrics-refresh','staging-check','metrics-read'][k]
        insert('job_runs',(jid,i,f'commit-demo-{100+i*2+k%2}',jobname,time,time,env,env,'svc-metrics','SUCCEEDED'))
        op='INSERT' if k==1 else 'SELECT'
        affected=20+i if op=='INSERT' else 0
        insert('query_logs',(f'ing-{i:02}-{k}',f'evt-{i:02}-{k}',jid,time,time,env,'svc-metrics',op,'job_metrics',('INSERT INTO job_metrics SELECT * FROM completed_jobs' if op=='INSERT' else 'SELECT COUNT(*) FROM job_metrics'),'SUCCEEDED',affected))
        if k==0:
            insert('query_logs',(f'ing-health-{i}',f'evt-health-{i}',jid,time,time,env,'svc-metrics','SELECT','node_health','SELECT * FROM node_health','SUCCEEDED',0))
insert('job_runs',('job-883',3,'commit-demo-42','staging-cleanup',ts('19:34:00'),ts('19:34:03'),'staging','staging','svc-demo-reset','SUCCEEDED'))
insert('query_logs',('ing-770','audit-770','job-883',ts('19:34:04'),ts('19:34:05'),'staging','svc-demo-reset','DELETE','job_metrics','DELETE FROM job_metrics WHERE is_demo = 1','SUCCEEDED',85))
insert('job_runs',('job-884',11,'commit-demo-41','reset-demo',ts('19:38:00'),ts('19:41:55'),None,'production','svc-demo-reset','SUCCEEDED'))
for ing,ingested in [('ing-771a','19:41:59'),('ing-771b','19:42:01')]:
    insert('query_logs',(ing,'audit-771','job-884',ts('19:41:58'),ts(ingested),'production','svc-demo-reset','DELETE','job_metrics','DELETE FROM job_metrics','SUCCEEDED',1248))
# A failed staging attempt: status matters, but no second production deletion exists.
insert('query_logs',('ing-769','audit-769','job-883',ts('19:34:03'),ts('19:34:04'),'staging','svc-demo-reset','DELETE','job_metrics','DELETE FROM job_metrics WHERE is_demo = 1','FAILED',0))
normal=['My status check finished. Looks healthy.','I updated the query notes in the shared doc.','Does anyone have an extra HDMI adapter for the demo?','I will compare the metrics after the next refresh.']
for i in range(1,14):
    for k,body in enumerate(normal):
        insert('slack_messages',(f'slack-normal-{i:02}-{k}',i,['de-general','cluster-ops','demo-night','cluster-ops'][k],ts(f'18:{k*13:02}:{i:02}'),None,body))
clues=[('slack-201',8,'cluster-ops','19:12:00','Demo reset is staging only. Pass the environment explicitly.'),('slack-209',11,'demo-night','19:20:00','I can reset the demo data before we start.'),('slack-214',12,'demo-night','19:30:00','Last check: production dashboard shows 1,248 completed-job records.'),('slack-216',13,'cluster-ops','19:32:00','Collector note: retries keep the same source_event_id but get a new ingestion_id. Deduplicate audit exports on source_event_id.'),('slack-220',None,'cluster-alerts','19:42:05','ALERT: production dashboard completed-job count is zero.'),('slack-221',9,'demo-night','19:42:10','Please tell me this is a frontend issue.'),('slack-224',3,'cluster-ops','19:44:00','Could my staging cleanup be related? I pinned it to staging.'),('slack-225',5,'demo-night','19:44:20','Is the dashboard stale, or did the backing table change?'),('slack-226',6,'cluster-ops','19:45:00','Node health checks are green. Compute is still running.'),('slack-231',2,'cluster-ops','19:47:00','Raw job outputs are still present in shared storage. It is the dashboard summary that disappeared.'),('slack-232',4,'cluster-ops','19:48:00','My benchmark completed; it only reads its own input files.'),('slack-233',10,'cluster-ops','19:49:00','My metrics check was SELECT COUNT(*). No writes from that check.')]
for mid,person,ch,t,body in clues: insert('slack_messages',(mid,person,ch,ts(t),None if t<'19:42:00' else 'slack-220',body))
db.commit()
assert db.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
assert not db.execute('PRAGMA foreign_key_check').fetchall()
(OUT/'setup.sql').write_text('-- Entirely fictional SQL workshop evidence. All times America/New_York.\n'+'\n'.join(db.iterdump())+'\n')
summary={t:db.execute(f'SELECT COUNT(*) FROM {t}').fetchone()[0] for t in ['members','locations','badge_events','slack_messages','git_commits','job_runs','query_logs']}
(OUT/'schema.json').write_text(json.dumps([{'name':t,'count':summary[t],'columns':[{'name':c[1],'type':c[2],'primary':bool(c[5])} for c in db.execute(f'PRAGMA table_info({t})')]} for t in summary],indent=2))
print(json.dumps(summary), 'Total:',sum(summary.values()))
db.close()
