from pathlib import Path
import sqlite3
R=Path(__file__).resolve().parents[1]
db=sqlite3.connect(R/'site/dist/case.sqlite')
assert db.execute('PRAGMA integrity_check').fetchone()==('ok',)
assert db.execute('PRAGMA foreign_key_check').fetchall()==[]
assert [r[0] for r in db.execute('SELECT name FROM members ORDER BY member_id')]=='Mukund Ella Rohit Harshaan Vendata Naijei Amit Monisha Joy Yitbrek Eric Smriti Guanming'.split()
assert db.execute("SELECT DISTINCT source_event_id,job_id,rows_affected FROM query_logs WHERE environment='production' AND operation='DELETE' AND status='SUCCEEDED'").fetchall()==[('audit-771','job-884',1248)]
assert db.execute("SELECT m.name,j.commit_id,j.requested_env,j.resolved_env FROM job_runs j JOIN members m ON m.member_id=j.submitted_by_member_id WHERE job_id='job-884'").fetchone()==('Eric','commit-demo-41',None,'production')
assert db.execute("SELECT COUNT(*),SUM(rows_affected) FROM query_logs WHERE source_event_id='audit-771'").fetchone()==(2,2496)
assert db.execute("SELECT COUNT(DISTINCT source_event_id) FROM query_logs WHERE source_event_id='audit-771'").fetchone()==(1,)
assert db.execute("SELECT resolved_env,commit_id FROM job_runs WHERE job_id='job-883'").fetchone()==('staging','commit-demo-42')
# Validate every answer query, export its actual result for the facilitator.
queries=(R/'organizer/solutions.sql').read_text().split(';')
# Use complete_statement instead: comments can themselves contain semicolons.
queries=[];pending=''
for line in (R/'organizer/solutions.sql').read_text().splitlines(True):
    pending+=line
    if sqlite3.complete_statement(pending): queries.append(pending);pending=''
outputs=[]
for i,q in enumerate(queries,1):
    cursor=db.execute(q); rows=cursor.fetchall();assert rows, f'Empty answer query {i}'
    outputs.append(f'QUERY {i}\n'+str([d[0] for d in cursor.description])+'\n'+'\n'.join(map(str,rows)))
assert len(queries)==9
assert db.execute(queries[5]).fetchall()==[(1,1248)]
assert db.execute(queries[7]).fetchall()==[('audit-771','ing-771b',1248)]
assert db.execute(queries[8]).fetchall()==[('job-13-1','2026-10-16 19:07:13',13)]
(R/'organizer/expected-results.txt').write_text('\n\n'.join(outputs)+'\n')
# Rebuilding from the distributed SQL must reproduce every table exactly.
copy=sqlite3.connect(':memory:');copy.executescript((R/'site/dist/setup.sql').read_text())
for (t,) in db.execute("SELECT name FROM sqlite_master WHERE type='table'"):
    assert db.execute(f'SELECT * FROM {t} ORDER BY 1').fetchall()==copy.execute(f'SELECT * FROM {t} ORDER BY 1').fetchall()
# No answer guide or answer queries in the web root.
assert not any('solution' in p.name or 'FACILITATOR' in p.name or 'reveal' in p.name for p in (R/'site/dist').rglob('*'))
print('PASS: database integrity, foreign keys, cast, unique incident, attribution, deduplication, all 9 solution queries, SQL round trip, spoiler separation.')
