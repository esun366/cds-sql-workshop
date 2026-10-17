from pathlib import Path
import re, sqlite3, textwrap, html
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle, Preformatted, KeepTogether
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
R=Path.cwd();out=R/'output/pdf/SQL-Workshop-Organizer-Answer-Key.pdf'
green=colors.HexColor('#244c3b'); muted=colors.HexColor('#647067'); light=colors.HexColor('#edf1e9')
styles=getSampleStyleSheet()
styles.add(ParagraphStyle(name='TitleX',fontName='Times-Roman',fontSize=31,leading=35,textColor=green,spaceAfter=18))
styles.add(ParagraphStyle(name='SubX',fontName='Helvetica-Bold',fontSize=14,leading=18,textColor=green,spaceBefore=12,spaceAfter=8))
styles.add(ParagraphStyle(name='BodyX',fontName='Helvetica',fontSize=10,leading=14,spaceAfter=9))
styles.add(ParagraphStyle(name='SmallX',fontName='Helvetica',fontSize=8.5,leading=11.5,spaceAfter=6))
styles.add(ParagraphStyle(name='CodeX',fontName='Courier',fontSize=8.1,leading=10.4,backColor=light,borderPadding=9,spaceBefore=5,spaceAfter=13))
styles.add(ParagraphStyle(name='LabelX',fontName='Helvetica-Bold',fontSize=8,leading=11,textColor=muted,spaceAfter=12))
story=[]
def p(text,style='BodyX'):story.append(Paragraph(text,styles[style]))
def h(text):p(text,'SubX')
def page(title,kicker):
 if story:story.append(PageBreak())
 p(kicker.upper(),'LabelX');p(title,'TitleX')
def table(headers,rows,widths):
 data=[[Paragraph(html.escape(str(c)),styles['SmallX']) for c in row] for row in [headers]+rows]
 t=Table(data,colWidths=widths,repeatRows=1,hAlign='LEFT');t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),light),('VALIGN',(0,0),(-1,-1),'TOP'),('LINEBELOW',(0,0),(-1,0),.6,green),('LINEBELOW',(0,1),(-1,-1),.3,colors.HexColor('#d9dfd5')),('LEFTPADDING',(0,0),(-1,-1),7),('RIGHTPADDING',(0,0),(-1,-1),7),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),5)]));story.append(t);story.append(Spacer(1,12))
queries=[];pending=''
for line in (R/'organizer/solutions.sql').read_text().splitlines(True):
 pending+=line
 if sqlite3.complete_statement(pending):
  queries.append('\n'.join(l for l in pending.strip().splitlines() if not l.startswith('--')).strip());pending=''
def code(i):
 s=queries[i]
 # Wrap SQL at whitespace while retaining executable syntax.
 lines=[]
 for l in s.splitlines():lines.extend(textwrap.wrap(l,87,subsequent_indent='    ',replace_whitespace=False,drop_whitespace=True) or [''])
 story.append(Preformatted('\n'.join(lines),styles['CodeX']))
page('SELECT * FROM suspects','Cornell Data Science / Data Engineering')
p('Organizer answer key','SubX')
p('The Great Compute Cluster Incident | 60-minute SQL workshop')
p('<b>SPOILERS: for facilitators only.</b> All activity, Slack messages, commit IDs, and room records are fictional. Keep this PDF separate from the participant website.')
h('The answer in one minute')
p('Eric launched <b>job-884</b> to reset demo data. It executed Mukund\'s <b>commit-demo-41</b>, which defaults a missing environment to production. Eric omitted the environment, so the job ran against production.')
p('At <b>19:41:58</b>, event <b>audit-771</b> records a successful <b>DELETE FROM job_metrics</b>, affecting <b>1,248 rows</b>. The service account was <b>svc-demo-reset</b>.')
p('The collector exported the same event twice. There was <b>one</b> destructive production operation, affecting <b>1,248</b> rows, not two operations affecting 2,496 rows.')
p('Rohit\'s suspicious <b>commit-demo-42</b> ran in staging as <b>job-883</b>. It did not cause this incident. Ella confirms that raw outputs survived; only the dashboard summary was reset.')
h('The causal chain')
p('Eric launches job-884 &rarr; commit-demo-41 runs &rarr; missing environment resolves to production &rarr; audit-771 deletes 1,248 summary rows &rarr; dashboard shows zero.')
h('How to use this key')
table(['Page','Reference'],[['2','Evidence timeline'],['3','Missions 1 and 2: identify and attribute'],['4','Mission 3: exact version and configuration'],['5','Mission 4: deduplicate the audit export'],['6','Mission 5: explanation and report grading'],['7','Optional hard mode: window functions'],['8','Facilitator run of show and hint ladder']],[45,459])
p('All evidence timestamps: October 16, 2026, America/New_York. The story deadline is 18 minutes; the actual workshop is 60 minutes.','SmallX')
page('The evidence timeline','Organizer reference / Fictional incident')
rows=[('18:55','commit-demo-41','Mukund changes missing-environment fallback from staging to production.'),('19:05','commit-demo-42','Rohit adds an explicitly staging-only cleanup.'),('19:12','slack-201','Monisha instructs everyone to pass staging explicitly.'),('19:20','slack-209','Eric volunteers to reset the demo data.'),('19:28','badge-088','Eric enters the fictional Upson terminal space.'),('19:30','slack-214','Smriti records 1,248 completed-job rows.'),('19:32','slack-216','Guanming explains source event IDs and retry ingestion IDs.'),('19:34','job-883 / audit-770','Staging cleanup succeeds after a failed attempt; 85 rows affected.'),('19:38','job-884','Eric submits reset with no requested environment.'),('19:41:55','job-884','Reset starts on commit-demo-41.'),('19:41:58','audit-771','Successful production DELETE affects 1,248 rows.'),('19:41:59','ing-771a','First ingestion of audit-771.'),('19:42:01','ing-771b','Second ingestion of the same event.'),('19:42:05','slack-220','Bot reports empty production dashboard.'),('19:47','slack-231','Ella confirms raw outputs survived.')]
table(['Time','Evidence ID','What it proves'],rows,[60,126,318])
p('<b>Evidence boundaries:</b> machine records establish execution; Slack supports intention and impact. Badge records provide context, not proof of who used a computer. Remote access remains possible.')
page('Find it. Then trace it.','Missions 1 and 2 / 35 points')
h('Mission 1 - Find the incident | 15 points')
p('<b>Expected:</b> audit-771; job_metrics; 2026-10-16 19:41:58; 1,248 affected rows; successful production DELETE.')
code(0)
p('<b>Scoring:</b> 5 for the event ID; 5 for operation, table, and time; 5 for affected rows and a working query.')
p('<b>Facilitator note:</b> a raw query returns two copies. Accept that at this stage; Mission 4 explains why. DISTINCT in this solution displays the original event once.')
h('Mission 2 - Trace the launcher | 20 points')
code(1)
table(['Event','Job','Launcher','Executing account'],[['audit-771','job-884','Eric','svc-demo-reset']],[107,90,90,217])
p('<b>Scoring:</b> 10 for the job and launcher; 10 for a query connecting the records. Guessing from Slack alone is insufficient.')
p('<b>Teaching point:</b> the service account executed the SQL on behalf of a job submitted by a person. Join on the job ID to establish that connection.')
page('Follow the exact version.','Mission 3 / 20 points')
p('<b>Expected:</b> job-884 executed commit-demo-41, authored by Mukund. requested_env is NULL; resolved_env is production. The diff changes the fallback from staging to production.')
code(2)
h('Rule out the misleading staging cleanup')
code(3)
p('<b>Expected comparison:</b> job-883 executed Rohit\'s commit-demo-42 in staging. audit-769 failed and affected 0 rows; audit-770 succeeded and affected 85 rows. Neither event is the production deletion.')
p('<b>Scoring:</b> 8 for the executed version; 8 for the missing-value/default mechanism; 4 for ruling out the staging cleanup.')
p('<b>Teaching point:</b> the latest or most suspicious-looking commit is not necessarily the version that ran. Follow the exact commit_id stored on the incident job.')
page('Count events, not copies.','Mission 4 / 15 points')
h('First, find duplicate source events')
code(4)
p('<b>Expected:</b> audit-771 has 2 copies, 1 distinct affected-row count, minimum 1,248, and maximum 1,248. Both copies agree.')
h('Then calculate the true impact')
code(5)
table(['Unique production deletions','Affected rows'],[['1','1,248']],[252,252])
p('<b>Scoring:</b> 5 for detecting duplicate IDs; 5 for the correct count and total; 5 for sound deduplication.')
p('<b>Why this works:</b> source_event_id identifies the original operation; ingestion_id identifies each exported copy. MAX per event is valid here because the values agree.')
p('<b>Do not accept SUM(DISTINCT rows_affected) as a general fix.</b> Two separate real operations can affect the same number of rows. Deduplicate by event identity, not by the numeric amount.')
p('The naive total is 2,496. It double-counts a collector retry, not a second production deletion.')
page('Show us the receipts.','Mission 5 / 30 points')
code(6)
h('Slack records to look for')
table(['ID','Sender','Contribution'],[['slack-201','Monisha','Reset instructions specify staging explicitly.'],['slack-209','Eric','Intends to reset demo data.'],['slack-214','Smriti','Last known count: 1,248 rows.'],['slack-216','Guanming','Explains repeated source event IDs.'],['slack-220','BOT','Reports empty production dashboard.'],['slack-231','Ella','Confirms raw outputs survived.']],[93,77,334])
h('Full-credit explanation')
p('Eric launched job-884 to reset demo data. It ran commit-demo-41 with a missing environment, which resolved to production because of the unsafe fallback. audit-771 records one successful deletion of 1,248 summary rows. Rohit\'s staging cleanup did not run in the incident job. Duplicate ingestion exaggerated the apparent count. Raw outputs survived.')
p('<b>Scoring:</b> 10 for the causal explanation; 10 for at least three relevant evidence IDs; 5 for distinguishing summary loss from total output loss; 5 for two prevention ideas.')
h('Good prevention ideas')
p('Require an explicit environment. Give demo-reset jobs staging-only credentials. Guard destructive production actions. Preview affected rows. Deduplicate audit ingestion on stable event IDs. Keep summaries rebuildable from raw outputs.')
p('<b>Debrief:</b> separate the launcher, the unsafe default, and the missing safeguards. The scenario is fictional and should not become personal blame.')
page('Optional forensic SQL','Hard mode / Tie-breaker')
h('Keep the latest ingested copy')
code(7)
table(['Source event','Latest ingestion','Affected rows'],[['audit-771','ing-771b','1,248']],[168,168,168])
p('ROW_NUMBER assigns a rank within each original event. The newest ingestion wins; ingestion_id provides a stable tie-breaker.')
h('Find the last successful production refresh')
code(8)
table(['Job','Started at','Member'],[['job-13-1','2026-10-16 19:07:13','13 / Guanming']],[120,220,164])
p('This is the latest successful <b>metrics-refresh job in the supplied evidence</b> before the deletion. The later Slack message is a human observation, not a recorded refresh job.')
p('<b>Tie-breaker:</b> favor evidence quality and clear queries before speed. Equivalent SQLite queries that produce the correct evidence are valid.')
page('Run the room.','Facilitator quick reference')
table(['Minutes','Activity'],[['0-5','Story, teams of 3-4, and call signs.'],['5-12','Demonstrate SELECT, WHERE, LIMIT, and schema relationships.'],['12-20','Mission 1: identify the successful production operation.'],['20-28','Mission 2: connect the operation to a job and launcher.'],['28-36','Mission 3: inspect the actual executed commit.'],['36-44','Mission 4: distinguish event identity from export copies.'],['44-52','Mission 5: write and download the report.'],['52-60','Reveal the chain and discuss prevention.']],[70,434])
h('Progressive hints - all free')
table(['Mission','First nudge','Next nudge'],[['1','Look for an action, not an alert.','Filter query_logs by production, DELETE, and SUCCEEDED.'],['2','A bot account is not the launcher.','query_logs -> job_runs -> members.'],['3','Newest does not mean executed.','Join exact commit_id; compare requested_env and resolved_env.'],['4','An exported row may be a copy.','GROUP BY source_event_id; HAVING COUNT(*) > 1.'],['5','Explain a causal chain.','Use job, commit, and audit records, then Slack context.']],[48,190,266])
p('For a third hint, show the corresponding solution query with its event or job ID replaced by a placeholder. Rotate keyboard control after every mission. Allow 75 minutes if most players are new to SQL.')
h('Before participants arrive')
p('Test access from a second computer. Verify SELECT * FROM members returns 13 rows. Choose where teams should send downloaded reports. Keep this PDF off the participant site. Hosted publication was still pending explicit approval when this PDF was prepared; confirm access before sharing a hosted link.')
p('<b>App behavior:</b> browser-local notes, no shared editor or automatic submission; self-check completion boxes; one read-only statement at a time; 500 displayed rows; five-second timeout. Query errors do not alter the evidence.','SmallX')
def footer(c,doc):
 c.setStrokeColor(colors.HexColor('#cbd3c7'));c.line(54,45,558,45)
 c.setFont('Helvetica',8);c.setFillColor(muted);c.drawString(54,32,'CDS SQL WORKSHOP  /  ORGANIZER ONLY  /  FICTIONAL EVIDENCE');c.drawRightString(558,32,str(doc.page))
 c.setFont('Helvetica',7);c.drawRightString(558,758,'SELECT * FROM suspects')
doc=SimpleDocTemplate(str(out),pagesize=(612,792),rightMargin=54,leftMargin=54,topMargin=51,bottomMargin=59,title='SQL Workshop - Organizer Answer Key',author='Cornell Data Science Workshop',subject='Fictional SQL investigation: solutions, evidence, and facilitator guide')
doc.build(story,onFirstPage=footer,onLaterPages=footer)
from pypdf import PdfReader
pdf=PdfReader(out)
assert len(pdf.pages)==8,len(pdf.pages)
text='\n'.join(p.extract_text() for p in pdf.pages)
for term in ['audit-771','job-884','Eric','1,248','ROW_NUMBER','slack-231']:assert term in text
print(out);print('Verified 8 pages and key evidence references.')
