// Shared by both editions. The static directory tree stays usable without JS.
const routesByPath=new Map(), pathsByRoute=new Map();
function register(path,r){routesByPath.set(path,r);pathsByRoute.set(r,path)}
for(const [k,r] of Object.entries(D.routes))register(k==='home'?'/':'/'+k+'/',r);
for(const [k,r] of Object.entries({journal:'journal',photos:'photos',videos:'videos',credits:'credits',notes:'notes','all-interviews':'library',chronology:'time'}))register('/'+k+'/',r);
for(const a of D.art)if(['amy','james'].includes(a.p))register('/'+a.p+'/'+a.n+'/','read/'+a.slug);
for(const c of D.cards)register('/item/'+c.rid+'/','item/'+c.rid);
const prefix=EN?'/en':'';
const thisPath=()=>location.pathname.slice(prefix.length).replace(/index\.html$/,'');
const srcPath=thisPath(), srcTitle=document.title;
const srcDescription=document.querySelector('meta[name="description"]')?.content;
function destination(r,lang=EN){
 let [view,q='']=r.replace(/^#/,'').split('?'),p=new URLSearchParams(q);
 if(view==='people')view='people/'+(p.get('profile')==='james'?'james':active);
 if(view==='library'||view==='time'){
  const person=p.get('p'),work=p.get('work');
  if(['amy','james'].includes(person)){
   view+='?p='+person;p.delete('p');
   if(pathsByRoute.has(view+'&work='+work)){view+='&work='+work;p.delete('work')}
  }
 }
 const target=pathsByRoute.get(view);
 return target?(lang?'/en':'')+target+(p.size?'?'+p:''):null
}
function stateFromUrl(){
 const base=routesByPath.get(thisPath())||'home';
 let h=location.hash.slice(1);
 if(h==='people'||h.startsWith('people?')){
  const state=new URLSearchParams(h.slice(7));
  const who=Object.hasOwn(names,state.get('profile'))?state.get('profile'):active;
  state.delete('profile');
  return 'people/'+who+(state.size?'?'+state:'')
 }
 if(h.startsWith('caption--'))return 'captions?id='+encodeURIComponent(h.slice(9));
 if(h.startsWith('/'))return line(h).slice(1)||D.routes[h.replaceAll('/','')]||base;
 const [view,q='']=base.split('?'),p=new URLSearchParams(q);
 for(const [k,v] of new URLSearchParams(location.search))p.set(k,v);
 if(/^L\d+$/.test(h)){
   const old=line(thisPath()+'#'+h);
   if(old)return old.slice(1);
   p.set('at',h)
 }else if(h&&destination(h))return h;
 return view+(p.size?'?'+p:'')
}
function linksIn(root){
 const rewrite=a=>{
  let raw=a.getAttribute('href');
  if(!raw||!raw.startsWith('#')||a.id==='language')return;
  let href=destination(raw);if(href)a.setAttribute('href',href)
 };
 if(root.matches?.('a[href^="#"]'))rewrite(root);
 root.querySelectorAll?.('a[href^="#"]').forEach(rewrite)
}
function syncContinuousReading(v){
 const existing=m.querySelector('[data-continuous]');
 const all=ui('全部章节','All sections');
 if(params.get('t')===all)remember('t','');
 if(params.get('t')||(params.get('q')||'').trim()){
  existing?.remove();
  return
 }
 if(!existing&&names[v]){
  const articles=D.art.filter(a=>a.p===v);
  m.insertAdjacentHTML('beforeend','<div class="wrap" data-continuous><details class="archive-text"><summary>'+ui('展开全文，连续阅读','Read all sections on one page')+'</summary>'+articles.map(a=>'<article class="prose"><h2><a href="'+jump(a.slug)+'">'+a.n+'. '+clean(a.title)+'</a></h2>'+a.html+'</article>').join('')+'</details></div>')
 }
}
const primary='https://amy.19761205.best';
function syncMetadata(){
 if(['library','records','time','captions','videos'].includes(route)&&Object.hasOwn(names,params.get('p'))){active=params.get('p');syncPerson()}
 if(location.hash){
   const path=destination(route+'?'+params);
   if(path)history.replaceState(null,'',path)
 }
 const path=thisPath(),plain=path===srcPath,info=D.routeInfo[path];
 const pg=Number(params.get('page'));
 const suffix=Number.isSafeInteger(pg)&&pg>1&&['time','library','records','videos','captions'].includes(route)&&!['q','year','source','video','work','p','id','state'].some(k=>new URLSearchParams(location.search).has(k))?'?page='+pg:'';
 const base=primary+prefix+path+suffix;
 if(info||plain)document.title=info?.[0]||srcTitle;
 if(suffix)document.title+=ui(' · 第 '+pg+' 页',' · Page '+pg);
 const image=document.querySelector('meta[property="og:image"]');
 const james=/^\/james(?:-|\/)/.test(path)||(/^\/item\//.test(path)&&D.cards[path.split('/')[2]]?.person==='James');
 if(image)image.content=D.pics[james?'james':'amy'].replace('@root/',primary+'/');
 const canonical=document.querySelector('link[rel=canonical]');
 if(canonical)canonical.href=base;
 for(const a of document.querySelectorAll('link[hreflang]'))a.href=primary+(a.hreflang==='en'?'/en':'')+path+suffix;
 const description=info?info[1]:plain?srcDescription:m.hasAttribute('aria-busy')?document.title:(m.querySelector('.prose p,.leadCopy,.intro,.foreword p')?.textContent||document.title).slice(0,180);
 for(const [sel,val] of Object.entries({'name="description"':description,'property="og:description"':description,'property="og:title"':document.title,'property="og:url"':base})){
  const meta=document.querySelector('meta['+sel+']');if(meta)meta.content=val
 }
}
function syncPerson(){
 for(const a of document.querySelectorAll('a[data-route="#people"]'))a.href=prefix+'/'+active+'/'
}
function updatePage(key,v){
 if(key==='item'&&D.cards[v])active=D.cards[v].person.toLowerCase()==='james'?'james':'amy';
 syncPerson();
 syncMetadata();
 let robots=document.querySelector('meta[name="robots"]');
 if(key==='find'){
  if(!robots){robots=document.createElement('meta');robots.name='robots';document.head.append(robots)}
  robots.content='noindex,follow'
 }else if(robots&&robots.content==='noindex,follow')robots.remove();
 for(const p of m.querySelectorAll('.lists .listing p'))if(p.textContent.trimStart().startsWith('《'))p.classList.add('hang-title');
 linksIn(document);
 for(const a of document.querySelectorAll('nav a')){
  const state=routesByPath.get(a.pathname.slice(prefix.length))||'';
  a.classList.toggle('on',state.split(/[/?]/)[0]===selectedTab(key,v))
 }
}
function selectedTab(key,v){return ['videos','records','item','captions'].includes(key)?'library':key==='read'?(names[A[v]?.p]?'people':'journal'):key}
function drawTheme(){
 const dark=DOC.classList.contains('night'),b=$('#theme');
 b.setAttribute('aria-label',b.title=dark?ui('切换到浅色模式','Switch to light mode'):ui('切换到深色模式','Switch to dark mode'));
 b.innerHTML='<svg aria-hidden="true" viewBox="0 0 24 24">'+(dark?'<circle cx="12" cy="12" r="4"/><path d="M12 1v3m0 16v3M1 12h3m16 0h3M4.2 4.2l2.2 2.2m11.2 11.2 2.2 2.2m0-15.6-2.2 2.2M6.4 17.6l-2.2 2.2"/>':'<path d="M21 14A9 9 0 0 1 10 3a9.2 9.2 0 1 0 11 11Z"/>')+'</svg>'
}
function follow(path,paging=false){
 if(path!==location.pathname+location.search+location.hash){savePosition();history.pushState(null,'',path)}
 render(null,paging)
}
drawTheme();
$('#theme').addEventListener('click',drawTheme);
document.addEventListener('click',e=>{
 if(e.defaultPrevented||e.button!==0||e.metaKey||e.ctrlKey||e.shiftKey||e.altKey)return;
 const a=e.target.closest('a[href]');
 if(!a||a.target||a.hasAttribute('download')||a.id==='language'||a.origin!==location.origin||a.hash)return;
 if(a.pathname.startsWith('/en/')!==EN||!routesByPath.has(a.pathname.slice(prefix.length)))return;
 e.preventDefault();follow(a.pathname+a.search,a.hasAttribute('data-page-link'));
});
new MutationObserver(records=>{
 for(const r of records)for(const n of r.addedNodes)if(n.nodeType===1)linksIn(n)
}).observe(document.body,{childList:true,subtree:true});
addEventListener('popstate',e=>render(e.state));
langToggle.addEventListener('click',savePosition);
addEventListener('hashchange',()=>{if(location.hash)render()});
render(history.state)
