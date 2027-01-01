const pending=new Map();
function requestText(url){
 if(!pending.has(url)){
  const task=fetch(url).then(r=>{if(!r.ok)throw Error(r.status);return r.json()}).then(rows=>{
   for(const [lang,slug,html] of rows)(lang===langKey?A:ALTART)[slug].html=html
  }).finally(()=>pending.delete(url));
  pending.set(url,task)
 }
 return pending.get(url)
}
function bodies(articles){
 const needs=new Set();
 for(const a of articles)for(const t of [a,ALTART[a.slug]])if(t.html===undefined)needs.add(t.bodyURL);
 return needs.size?Promise.all(Array.from(needs,requestText)):null
}
// Only fetch a chapter on clear intent, never the whole profile on hover.
let warmTimer;
function warmChapter(e){
 clearTimeout(warmTimer);
 const a=e.target.closest?.('a[href]');
 if(!a||a.origin!==location.origin||navigator.connection?.saveData)return;
 const next=routesByPath.get(a.pathname.slice(prefix.length));
 if(!next?.startsWith('read/'))return;
 const article=A[next.slice(5)];
 if(!article||article.html!==undefined)return;
 const warm=()=>bodies([article])?.catch(()=>{});
 if(e.type==='pointerdown'||e.type==='focusin')warm();
 else warmTimer=setTimeout(warm,120)
}
for(const type of ['pointerover','focusin','pointerdown'])document.addEventListener(type,warmChapter,{passive:true});
document.addEventListener('pointerout',()=>clearTimeout(warmTimer),{passive:true});
let generation=0,ready=false;
function render(restore=null,paging=false){
 const id=++generation;
 const [next,query='']=stateFromUrl().split('?'),[key,v]=next.split('/');
 const loading=key==='read'&&Object.hasOwn(A,v)?bodies([A[v]]):key==='people'?bodies(D.art.filter(a=>a.p===v)):null;
 function finish(){
  if(id!==generation)return;
  m.removeAttribute('aria-busy');
  document.getElementById('load-error')?.remove();
  const initialY=!ready&&thisPath()===srcPath&&!location.hash&&!location.search?scrollY:0;
  m.inert=false;
  renderNow();ready=true;
  if(initialY&&!restore?.ajY)window.scrollTo(0,initialY);
  if(restore?.ajY!=null){
   for(const i of restore.open||[]){const el=m.querySelectorAll('details')[i];if(el)el.open=true}
   requestAnimationFrame(()=>{
    if(id!==generation)return;
    window.scrollTo(0,restore.ajY);
    for(const [key,x,y] of restore.ajTables||[]){
     const box=document.getElementById(key);
     if(box?.matches('.prose .scroll')&&m.contains(box))box.scrollTo(x,y)
    }
   })
  }else if(paging)$('#counts')?.scrollIntoView();
 }
 if(!loading){finish();return}
 m.setAttribute('aria-busy','true');
 // Keep the static article or previous view in place until the new text is ready.
 const sameDocument=!ready&&thisPath()===srcPath&&!location.hash;
 if(!sameDocument){
  m.inert=true;
  if(box.open)box.close();
  route=next;params=new URLSearchParams(query);
  const who=key==='people'?v:sectionOwner(A[v]?.p||'');
  if(Object.hasOwn(names,who))active=who;
  document.title=(key==='people'?person(v):A[v]?.title||D.routeInfo[thisPath()]?.[0]||"A&J Archive")+' · A&J Archive';
  syncMetadata();syncPerson();syncPosition()
 }
 loading.then(finish,()=>{
  if(id!==generation)return;
  m.inert=false;
  m.removeAttribute('aria-busy');document.getElementById('load-error')?.remove();
  if(!sameDocument){
   window.scrollTo(0,0);
   m.innerHTML='<div class="wrap archive-text"><h1 class="big">'+clean(key==='people'?person(v):A[v]?.title||D.routeInfo[thisPath()]?.[0]||"A&J Archive")+'</h1><a class="quiet" href="'+clean(location.pathname+location.search)+'" target="_self">'+ui('打开静态正文','Open the static page')+'</a></div>'
  }
  m.insertAdjacentHTML('afterbegin','<div id="load-error" class="wrap archive-text" role="alert"><button>'+ui('正文载入失败，点击重试','Could not load the text. Retry')+'</button></div>');
  $('#load-error button').onclick=()=>render(restore,paging)
 })
}
function savePosition(){
 const open=Array.from(m.querySelectorAll('details'),(el,i)=>el.open?i:-1).filter(i=>i>=0);
 // Recreated tables have independent scrollports, even at offset zero.
 const ajTables=Array.from(m.querySelectorAll('.prose .scroll[id]'),box=>[box.id,box.scrollLeft,box.scrollTop]);
 history.replaceState({...history.state,ajY:scrollY,open,ajTables},'')
}
function pagerMarkup(page,last){
 if(params.has('page')&&params.get('page')!==(page>1?String(page):'')){
  if(page===1)params.delete('page');else params.set('page',String(page));
  history.replaceState(history.state,'',destination(route+'?'+params));syncPosition();syncMetadata()
 }
 const link=(id,n,label)=>{
  if(n<1||n>last)return '<button disabled id="'+id+'">'+label+'</button>';
  const q=new URLSearchParams(params);
  if(n>1)q.set('page',n);else q.delete('page');
  return '<a data-page-link id="'+id+'" rel="'+id+'" href="'+clean(destination(route+'?'+q))+'">'+label+'</a>'
 };
 return last>1?link('prev',page-1,ui('上一页','Previous'))+'<span>'+page+' / '+last+'</span>'+link('next',page+1,ui('下一页','Next')):''
}
function cardIndex(){
 const target=$('.card-index');
 if(route!=='library'||params.get('p')||['year','video','work','q','page'].some(k=>params.get(k))){target?.remove();return}
 if(!target)m.insertAdjacentHTML('beforeend','<div class="wrap card-index"><details class="archive-text"><summary>'+ui('全部访谈与来源索引','All interviews and sources')+' · '+D.cards.length+'</summary><ol>'+D.cards.map(x=>'<li><a href="'+destination('item/'+x.rid)+'">'+clean(x.title)+'</a></li>').join('')+'</ol></details></div>')
}
