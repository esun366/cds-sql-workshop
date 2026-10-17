importScripts('vendor/sql-wasm.js');
let engine, bytes;
const ready=(async()=>{engine=await initSqlJs({locateFile:f=>'vendor/'+f});const r=await fetch('case.sqlite');if(!r.ok)throw Error('Could not load evidence database.');bytes=new Uint8Array(await r.arrayBuffer());postMessage({type:'ready'});})();
onmessage=async({data})=>{
 if(data.type!=='query')return;
 let db;
 try{
  await ready;db=new engine.Database(bytes);db.run('PRAGMA query_only = ON');
  let count=0,columns=[],values=[],truncated=false;
  for(const stmt of db.iterateStatements(data.sql)){
   count++;if(count>1)throw Error('Run one statement at a time. Use a CTE to combine steps.');
   const clean=stmt.getSQL().replace(/\/\*[\s\S]*?\*\//g,' ').replace(/--[^\n]*/g,' ').trim();
   if(!/^(SELECT|WITH|EXPLAIN)\b/i.test(clean))throw Error('Evidence is read-only. Use SELECT, WITH, or EXPLAIN.');
   columns=stmt.getColumnNames();
   while(stmt.step()){if(values.length>=500){truncated=true;break;}values.push(stmt.get());}
  }
  if(!count)throw Error('Enter a SELECT query first.');
  postMessage({type:'result',columns,values,truncated});
 }catch(e){postMessage({type:'error',message:e.message});}finally{if(db)db.close();}
};
ready.catch(e=>postMessage({type:'error',message:'Startup failed: '+e.message}));
