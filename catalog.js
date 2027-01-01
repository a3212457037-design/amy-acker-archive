// A direct chapter or profile already contains readable HTML. Reuse it on first paint.
function adoptStaticText(){
 const source=document.querySelector('main .preload');
 if(!source)return;
 const [kind,slug]=(routesByPath.get(srcPath)||'').split('/');
 if(kind==='people'){
  const list=D.art.filter(a=>a.p===slug), nodes=source.querySelectorAll('.prose>article');
  if(nodes.length===list.length)nodes.forEach((node,i)=>list[i].html=node.innerHTML);
 }else if(kind==='read'&&A[slug]&&names[A[slug].p]){
  const body=source.querySelector('article.prose');
  if(body)A[slug].html=body.innerHTML;
 }
}
const extraCaptionIds=new Map(),altCaptionIndex=new Map();
function setupCaptions(){
 for(const c of ALT.cap)altCaptionIndex.set(c.id,c);
 for(const c of ARCHIVE.cap)if(Number.isInteger(c.rid)){
  const ids=extraCaptionIds.get(c.rid)||[];ids.push(c.id);extraCaptionIds.set(c.rid,ids)
 }
}
let complete=!!(ARCHIVE.cap?.length&&ALT.cap?.length),catalogTask;
if(complete)setupCaptions();
function ensureCatalog(){
 if(complete)return null;
 if(!catalogTask)catalogTask=Promise.all(Object.entries(__CATALOG__).map(([lang,url])=>{
  if(PACK[lang].cap?.length)return;
  return new Promise((resolve,reject)=>{
   const s=document.createElement('script');s.src=url;
   s.onload=()=>PACK[lang].cap?.length?resolve():reject(Error(url));
   s.onerror=()=>{s.remove();reject(Error(url))};
   document.head.append(s)
  })
 })).then(()=>{
  for(const [d,k] of [[D,langKey],[ALT,altKey]]){
   d.cards=PACK[k].cards;d.cap=PACK[k].cap;d.videos=PACK[k].videos
  }
  V=D.videos;setupCaptions();complete=true;
 }).finally(()=>catalogTask=null);
 return catalogTask
}
function requiredData(key,v,query){
 if(key==='read'&&Object.hasOwn(A,v)){
  const q=new URLSearchParams(query);
  const dual=q.has('parallel')?q.get('parallel')==='1':parallel;
  if(A[v].html!==undefined&&!dual)return null;
  return bodies([A[v]])
 }
 if(key==='people'){
  const list=D.art.filter(a=>a.p===v);
  if(!new URLSearchParams(query).get('q')&&list.every(a=>a.html!==undefined))return null;
  return bodies(list)
 }
 if(['library','records','time','captions','find','videos','notes','item'].includes(key))return ensureCatalog();
 return null
}
