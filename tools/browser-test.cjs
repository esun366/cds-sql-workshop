const {chromium}=require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const assert=require('node:assert/strict'),path=require('node:path'),fs=require('node:fs');
(async()=>{
const browser=await chromium.launch({headless:true,channel:'chrome'});
try{
const context=await browser.newContext({viewport:{width:1440,height:1100},acceptDownloads:true});const page=await context.newPage();const errors=[];page.on('pageerror',e=>errors.push(e.message));
await page.goto('http://127.0.0.1:8087/');await page.waitForFunction(()=>!document.getElementById('run').disabled);await page.locator('#run').click();await page.waitForFunction(()=>document.querySelectorAll('#results tbody tr').length===13);
await page.screenshot({path:path.join(__dirname,'../desktop-preview.png'),fullPage:true});
async function run(q){await page.locator('#sql').fill(q);await page.locator('#run').click();await page.waitForFunction(()=>!document.getElementById('run').disabled);}
await run("SELECT DISTINCT q.source_event_id,j.job_id,m.name FROM query_logs q JOIN job_runs j ON q.job_id=j.job_id JOIN members m ON m.member_id=j.submitted_by_member_id WHERE q.source_event_id='audit-771'");assert.match(await page.locator('#results').innerText(),/Eric/);
await run('DELETE FROM members;');assert.match(await page.locator('#results').innerText(),/read.only/i);
await run('SELECT * FROM members; SELECT * FROM locations;');assert.match(await page.locator('#results').innerText(),/one statement/i);
await run("WITH x AS (SELECT 42 AS n) SELECT * FROM x;");assert.match(await page.locator('#results').innerText(),/42/);
await run('SELECT * FROM members WHERE member_id=-1');assert.match(await page.locator('#results').innerText(),/No matching rows/);
await run('SELECT * FROM made_up_table');assert.match(await page.locator('#results').innerText(),/no such table/i);
await run('SELECT a.name FROM members a CROSS JOIN members b CROSS JOIN members c');assert.equal(await page.locator('#results tbody tr').count(),500);assert.match(await page.locator('#query-status').innerText(),/capped/);
await run('WITH RECURSIVE t(n) AS (SELECT 1 UNION ALL SELECT n+1 FROM t) SELECT SUM(n) FROM t;');assert.match(await page.locator('#results').innerText(),/stopped after 5 seconds/);await page.waitForFunction(()=>!document.getElementById('run').disabled);
await run('SELECT COUNT(*) AS people FROM members;');assert.match(await page.locator('#results').innerText(),/13/);
await page.locator('#team').fill('Test Team');await page.locator('#mission-note').fill('Evidence saved');await page.locator('#finding').fill('Test report');await page.locator('.completion input').check();await page.getByRole('button',{name:'Hint 1',exact:true}).click();assert(await page.locator('.hint-text').isVisible());
await page.reload();await page.waitForFunction(()=>!document.getElementById('run').disabled);assert.equal(await page.locator('#team').inputValue(),'Test Team');assert.equal(await page.locator('#mission-note').inputValue(),'Evidence saved');assert(await page.locator('.completion input').isChecked());
const report=page.waitForEvent('download');await page.locator('#download-report').click();const dl=await report;const txt=fs.readFileSync(await dl.path(),'utf8');assert.match(txt,/Test Team/);assert.match(txt,/Evidence saved/);assert.match(txt,/Test report/);
await run('SELECT * FROM locations');const csv=page.waitForEvent('download');await page.locator('#csv').click();assert.match(fs.readFileSync(await (await csv).path(),'utf8'),/Gates Hall/);
await page.locator('#brief-button').click();assert(await page.locator('#brief').isVisible());await page.locator('#start').click();
const other=await browser.newContext();const p2=await other.newPage();await p2.goto('http://127.0.0.1:8087/');await p2.waitForFunction(()=>!document.getElementById('run').disabled);assert.equal(await p2.locator('#team').inputValue(),'');await other.close();
await page.setViewportSize({width:390,height:844});assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));await page.screenshot({path:path.join(__dirname,'../mobile-preview.png'),fullPage:true});
assert.equal((await page.request.get('http://127.0.0.1:8087/participant-guide.html')).status(),200);assert.equal((await page.request.get('http://127.0.0.1:8087/organizer/solutions.sql')).status(),404);assert.deepEqual(errors,[]);
console.log('PASS: browser loading, queries, joins, CTEs, read-only, multi-statement rejection, errors, row cap, timeout recovery, hints, persistence, report/CSV exports, briefing, independent browsers, mobile width, guide and spoiler separation.');
}finally{await browser.close();}})().catch(e=>{console.error(e);process.exit(1)});
