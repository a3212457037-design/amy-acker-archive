const fs=require('fs'),assert=require('node:assert/strict');
const src=fs.readFileSync('_worker.js','utf8');
const base='https://amy.19761205.best',limits=JSON.parse(src.match(/const limits = (.*);/)[1]);
(async()=>{
 const cf=(await import('data:text/javascript;base64,'+Buffer.from(src).toString('base64'))).default;
 let path;
 const env={ASSETS:{fetch:async r=>{path=new URL(r.url).pathname;return new Response('served')}}};
 async function run(url){
  path=null;
  return cf.fetch(new Request(url),env)
 }
 let count=0;
 for (const p of ['/','/en/']) for (const [key,max] of Object.entries(limits)){
  const root=p+key+'/';
  for(let n=1;n<=max;n++){
   const q=n>1?'?page='+n:'',url=base+root+q;
   assert.equal((await run(url)).status,200);
   assert.equal(path,root+(n>1?'page/'+n+'/':''));
   const data=fs.readFileSync('site'+path+'index.html','utf8');
   for(const tag of ['rel="canonical" href="'+url+'"','property="og:url" content="'+url+'"','hreflang="zh-CN" href="'+base+'/'+key+'/'+q+'"','hreflang="en" href="'+base+'/en/'+key+'/'+q+'"','<span>'+n+' / '+max+'</span>','id="language" href="'+(p==='/'?'/en/':'/')+key+'/'+q+'"'])assert.ok(data.includes(tag),url+' missing '+tag);
   if(n>1)assert.ok(data.includes('rel="prev" href="'+root+(n>2?'?page='+(n-1):'')+'"'),url)
   if(n<max)assert.ok(data.includes('rel="next" href="'+root+'?page='+(n+1)+'"'),url)
   if(n>1)assert.equal((await run(base+path)).headers.get('location'),url);
   count++;
  }
  assert.equal((await run(base+root+'?page=999')).headers.get('location'),base+root+'?page='+max);
  assert.equal((await run(base+root+'?page=0')).headers.get('location'),base+root);
  await run(base+root+'?page=2&q=Root');assert.equal(path,root);
 }
 assert.equal((await run('https://amy-acker-archive.pages.dev/videos/?page=2')).headers.get('location'),base+'/videos/?page=2');
 assert.equal((await run('https://amy.qqbot2145.eu.cc/amy/6/?at=L163')).headers.get('location'),base+'/amy/6/?at=L163');
 await run(base+'/googlebcded55ca2881030.html');assert.equal(path,'/googlebcded55ca2881030')
 console.log('Worker routing, first HTML, pager, canonical, og:url, language pair, bounds, old hosts OK',count)
})().catch(e=>{console.error(e);process.exitCode=1})
