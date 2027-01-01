 const target=$('#hits');let serial=0;
 const filter=()=>{
 const needle=keys($('#term').value), token=++serial;
 syncContinuousReading(k);
 const pending=needle.length&&bodies(list);
 if(pending){
  target.setAttribute('aria-busy','true');
  target.textContent=ui('正在载入双语正文…','Loading both editions…');
  pending.then(()=>{if(target.isConnected&&serial===token)filter()},()=>{
   if(!target.isConnected||serial!==token)return;
   target.removeAttribute('aria-busy');
   const retry=document.createElement('button');
   retry.textContent=ui('加载失败，点击重试','Could not load the text. Retry');
   retry.onclick=filter;target.replaceChildren(retry)
  });
  return
 }
 target.removeAttribute('aria-busy');
