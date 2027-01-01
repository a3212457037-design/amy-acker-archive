if((document.documentElement.dataset.offline==='1'?new URLSearchParams(location.search).get('lang')==='en':document.documentElement.lang==='en')){
(()=>{
"use strict";

const PACK=typeof ARCHIVE_PACK==='undefined'?JSON.parse(document.getElementById('archive-payload').textContent):ARCHIVE_PACK;
const DOC=document.documentElement;
const OFFLINE=DOC.dataset.offline==='1';
const EN=OFFLINE?new URLSearchParams(location.search).get('lang')==='en':DOC.lang==='en';
const langKey=EN?'en':'zh';
const altKey=EN?'zh':'en';
const ui=(a,b)=>EN?b:a;
const ARCHIVE={...PACK.shared,...PACK[langKey]};
const ALT={...PACK.shared,...PACK[altKey]};
const ALTART=Object.fromEntries(ALT.art.map(a=>[a.slug,a]));
const rootPrefix=DOC.dataset.root||'./';
if(OFFLINE&&EN){
 DOC.lang='en';
 document.querySelector('header').outerHTML=PACK.shell.head;
 document.querySelector('footer').outerHTML=PACK.shell.foot
}
function swapLabel(key){
 const map=PACK.pairs;
 return EN?Object.keys(map).find(s=>map[s]===key)||key:map[key]||key
}
const comparisonFlag='aj-bilingual-compare';
let parallel=false;
try{parallel=sessionStorage.getItem(comparisonFlag)==='yes'}catch{}
const primaryName=EN?'English':'中文';
const secondaryName=EN?'中文':'English';
function namesForSwitch(route,params){
 const copy=new URLSearchParams(params);
 for(const k of ['g','t','type','work'])if(copy.has(k))copy.set(k,swapLabel(copy.get(k)));
 if(route.startsWith('read/')){
  const y=document.querySelector('header').getBoundingClientRect().bottom+4;
  const here=[...document.querySelectorAll('.prose [id]')].find(n=>{
   if(!n.id.match(/^L\d+$/))return false;
   let b=n.getBoundingClientRect();return b.bottom>y&&b.top<innerHeight&&b.height>0
  });
  const anchored=document.querySelector('.prose .hit');
  if(anchored&&anchored.getBoundingClientRect().bottom>y&&anchored.getBoundingClientRect().top<innerHeight)copy.set('at',anchored.id);
  else if(here&&scrollY>125)copy.set('at',here.id);else if(scrollY<=125&&document.querySelector('.hit'))copy.delete('at')
 }
 if(route==='home'||route==='people'){if(active==='james')copy.set('profile','james');else copy.delete('profile')}
 if(parallel)copy.set('parallel','1');else if(params.has('parallel'))copy.set('parallel','0');else copy.delete('parallel');
 return '#'+route+(copy.size?'?'+copy:'')
}
function altUrl(){
 let url;
 if(OFFLINE){
  url=new URL(location.href);
  if(EN)url.searchParams.delete('lang');else url.searchParams.set('lang','en')
 }else{
  const page=DOC.dataset.page;
  const sub=page&&page!=='home'?page+'/':'';
  const end=location.protocol==='file:'||location.pathname.endsWith('index.html')?'index.html':'';
  url=new URL(rootPrefix+(EN?'':'en/')+sub+end,location.href)
 }
 url.hash=namesForSwitch(route,params);return url.href
}
function syncPosition(){
 const anchor=document.getElementById('language');
 if(anchor)anchor.href=altUrl()
}
function otherText(title,text){
 return '<div class="counterpart" lang="'+(EN?'zh-CN':'en')+'"><span class="versionName">'+secondaryName+'</span>'+(title?'<h2>'+clean(title)+'</h2>':'')+(text?'<p>'+clean(text)+'</p>':'')+'</div>'
}
function compareReading(a){
 const article=document.querySelector('.prose');
 const parallelArt=ALTART[a.slug];
 if(!parallel||!parallelArt||!article)return;
 document.querySelector('.readtitle h1').insertAdjacentHTML('afterend','<div class="parallelTitle" lang="'+(EN?'zh-CN':'en')+'">'+clean(parallelArt.title)+'</div>');
 const frag=document.createElement('template');
 frag.innerHTML=parallelArt.html;
 const alts=new Map([...frag.content.querySelectorAll('[id]')].map(n=>[n.id,n]));
 for(const el of [...article.querySelectorAll('div[id]')]){
  if(el.classList.contains('jumpmark'))continue;
  const right=alts.get(el.id);
  if(!right)continue;
  if(el.querySelector('table')){
   if(a.p.endsWith('-links'))continue;
   const cells=el.querySelectorAll('th,td'),pairs=right.querySelectorAll('th,td');
   if(cells.length!==pairs.length)continue;
   for(let i=0;i<cells.length;i++){
    if(cells[i].textContent.trim()===pairs[i].textContent.trim())continue;
    const alt=document.createElement('div');alt.className='altText';alt.lang=EN?'zh-CN':'en';
    alt.innerHTML=pairs[i].innerHTML;cells[i].append(alt)
   }
  }else if(el.querySelector('li')){
   const aa=el.querySelectorAll('li'),bb=right.querySelectorAll('li');
   for(let i=0;i<Math.min(aa.length,bb.length);i++){
    const clone=bb[i].cloneNode(true);clone.querySelectorAll('ol,ul').forEach(t=>t.remove());
    const secondary=document.createElement('div');secondary.className='altText';secondary.lang=EN?'zh-CN':'en';
    secondary.innerHTML=clone.innerHTML;
    if(aa[i].textContent.trim()!==clone.textContent.trim())aa[i].insertBefore(secondary,aa[i].querySelector('ul,ol'))
   }
  }else if(el.textContent.trim()!==right.textContent.trim()){
   const z=document.createElement('div');z.lang=EN?'zh-CN':'en';z.className='altText';
   for(const n of right.querySelectorAll('[id]'))n.removeAttribute('id');
   z.innerHTML=right.innerHTML;
   for(const h of z.querySelectorAll('h2,h3,h4')){const b=document.createElement('strong');b.innerHTML=h.innerHTML;h.replaceWith(b)}
   el.append(z)
  }
 }
}
function dualBar(){
 const box=document.querySelector('.readtitle .tools')||document.querySelector('.item>.row');
 if(!box)return;
 const btn=document.createElement('button');btn.id='compare';btn.className='compare';btn.setAttribute('aria-pressed',String(parallel));btn.textContent=ui('中英对照','Bilingual');btn.title=ui('逐段显示中英两种文本','Show both languages for each passage');
 btn.onclick=()=>{
  parallel=!parallel;
  try{sessionStorage.setItem(comparisonFlag,parallel?'yes':'no')}catch{}
  remember('parallel',parallel?'1':'0');render()
 };
 box.prepend(btn)
}
function enhancePage(key,v){
 if(key==='read'&&A[v]){
  dualBar();
  compareReading(A[v])
 }
 if(key==='item'&&D.cards[v]){
  dualBar();
  if(parallel){
   const twin=ALT.cards[v];document.querySelector('.leadCopy').insertAdjacentHTML('afterend',otherText(twin.title,twin.state));
   const notes=Object.entries(twin.fields).filter(([q])=>!['归属索引','Speaker index'].includes(q));
   document.querySelectorAll('dl dd').forEach((dd,i)=>{if(!notes[i])return;const [k,b]=notes[i];if(b!==dd.textContent)dd.insertAdjacentHTML('beforeend','<div class="altText" lang="'+(EN?'zh-CN':'en')+'"><strong>'+clean(k)+'</strong> · '+clean(b)+'</div>')})
  }
 }
 syncPosition()
}
function norm(s){
 return String(s||'').toLowerCase().normalize('NFKC')
 .replace(/\bpoi\b/g,'personofinterest').replace(/[.\s·—《》\-’']/g,'')
 .replaceAll('疑犯追踪','personofinterest').replaceAll('天赋异禀','thegifted')
 .replaceAll('神盾局特工','agentsofshield').replaceAll('无事生非','muchadoaboutnothing')
 .replaceAll('大提琴','cello').replaceAll('上海','shanghai')
}

const altCaptionIndex=new Map(ALT.cap.map(c=>[c.id,c]));
const extraCaptionIds=new Map();
for(const c of ARCHIVE.cap)if(Number.isInteger(c.rid)){
 const ids=extraCaptionIds.get(c.rid)||[];ids.push(c.id);extraCaptionIds.set(c.rid,ids)
}
const byReporter=v=>v?.cards.some(i=>['记者重发版','Reporter’s reupload'].includes(ARCHIVE.cards[i].vlabel))||false;
const relatedClip=(v,x)=>['相关视频','Related video'].includes(x?.vlabel);
const watchLabel=(v,x)=>byReporter(v)?ui('记者重发版','Reporter’s reupload'):relatedClip(v,x)?ui('相关视频','Related video'):ui('观看视频','Watch video');
const extraLabel=h=>h.includes('archive.org/')?ui('查看存档','View archived copy'):ui('原始记录','Original listing');
const showCategory=(tag,tab)=>!EN?tag:({Person:tab==='photos'?'Portraits':'Characters',Work:'Productions','Watch Picks':'Video picks',Collaboration:'Collaborations',Interview:'Interviews'})[tag]||tag;



const D=ARCHIVE,$=x=>document.querySelector(x),m=$('#main'),A=Object.fromEntries(D.art.map(a=>[a.slug,a]));
const clean=x=>String(x??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const photoURL={};
function imageUrl(k){
 if(!D.pics[k])throw new Error('Missing image '+k);
 if(!D.pics[k].startsWith('data:'))return D.pics[k].replace('@root/',rootPrefix);
 if(!photoURL[k]){const [prefix,b64]=D.pics[k].split(',');photoURL[k]=URL.createObjectURL(new Blob([Uint8Array.from(atob(b64),ch=>ch.charCodeAt(0))],{type:prefix.slice(5).split(';')[0]}))}
 return photoURL[k];
}
function img(k,alt=''){
 const ph=D.media[k],kind=ph?.kind;
 return '<img class="'+(kind==='Video Thumbnail'?'vid square':'')+'" src="'+imageUrl(k)+'" style="object-position:'+(ph?.focus||'50% 33%')+'" alt="'+clean(alt||ph?.caption||'')+'"'+(ph?' width="'+ph.width+'" height="'+ph.height+'"':'')+'>'
}
const names={amy:'Amy Acker',james:'James Carpinello'},person=k=>names[k]||'Features';
const outside=(label,url)=>`<a target="_blank" rel="noopener noreferrer" href="${clean(url)}">${clean(label)}</a>`;
const jump=(slug,id='')=>'#read/'+slug+(id?'?at='+id:'');
const fHref=f=>jump(f[1],D.covers[f[1]]||f[2]==='L6402'?'':f[2]),info=(a,b)=>`<div class="meta">${clean(a)}${b?'<em>'+clean(b)+'</em>':''}</div>`;
const headline=(name,en,who='')=>`<div class="cover-mini"><div><div class="en">${en}</div><h1 class="big">${name}</h1></div>${who?img(who,name):''}</div>`;
let active='amy',route,params,curpage=0,topic='',size=1.14;
const feats=D.feat,role={amy:'Actor · Writer',james:'Actor · Producer'};
const works={amy:[['Angel','amy-3'],['Person of Interest','amy-6'],['Much Ado About Nothing','amy-5']],james:[['Rock of Ages','james-4'],['The Lost Boys','james-8']]};

const P=D.media,box=$('#lightbox'),picKeys=Object.keys(P);
const photoLink=r=>jump(r.slug,r.mode==='top'||r.id==='gYjYFTpcIT4'?'':r.route.split('#')[1]);
const fig=(k,isClip=false)=>{const r=P[k];return `<button type="button" class="openpic" aria-label="View full image · ${clean(r.title)}" data-img="${k}">${img(k,r.caption)}${isClip?`<time>${r.duration}</time>`:''}</button>`};
const clipLink=r=>r.video||(/youtube\.com\/watch/.test(r.page)?r.page:null);
function shot(k){
 const r=P[k],clip=clipLink(r);
 return `<figure class="print ${r.width<550?'mini':''}">${fig(k)}<figcaption>${clean(r.caption)}<span class="viewsrc">${clean(r.credit)} ${outside(clip&&clip===r.page?'Watch video':'Image source',r.page)} ${clip&&clip!==r.page?outside('Watch video',clip):''}</span></figcaption></figure>`
}
function insertShots(a){
 for(const [id,k,after] of D.bodies[a.slug]||[]){
  const target=document.getElementById(id);if(!target)continue;
  const parent=target.closest('details.evidence')||target;
  parent.insertAdjacentHTML(after?'afterend':'beforebegin',shot(k));
 }
}
function viewing(){
 return `<section class="block">${cap('Video picks','Watch','Viewing guide','read/watch-picks-1')}<div class="watchdesk">${D.picked.map(k=>{
 const r=P[k];return `<article>${fig(k,true)}<h3><a href="${jump('watch-picks-1',r.watch)}">${clean(r.title)}</a></h3><div class="meta">${outside('Original video',r.page)}<a href="${photoLink(r)}">${k==='gYjYFTpcIT4'?'In depth':'Interview notes'}</a></div></article>`}).join('')}</div></section>`
}
let currentGroup=picKeys,atPic=0;
function photos(){
 const filter=params.get('g')||'All';
 const opts=['All','Film & TV','Stage','Collaboration','Interview','Live Events','Watch Picks','Person'];
 currentGroup=picKeys.filter(k=>filter==='All'||P[k].group===filter);
 document.title='Photos · A&J Archive';
 m.innerHTML=`<section class="wrap" id="photoList">${headline('Photos','Photo archive')}<div class="vmenu"><a href="#videos" class="jumpVid quiet">${filmicon} Videos</a></div><div class="tabs">${opts.map(t=>`<a href="#photos?g=${encodeURIComponent(t)}" class="${filter===t?'on':''}">${showCategory(t,'photos')}</a>`).join('')}</div>
 <div class="shots">${currentGroup.map(k=>{
   const r=P[k];return `<figure>${fig(k).replace('</button>',`<span>${r.kind}</span></button>`)}<figcaption><h3><a href="${photoLink(r)}">${clean(r.title)}</a></h3>
   <div class="meta"><a href="${photoLink(r)}">${r.label}</a><em>${outside(clipLink(r)?'Original video':'Source',clipLink(r)||r.page)}</em></div></figcaption></figure>`}).join('')}</div></section>`
}
function popPhoto(k){videoOpen=false;box.classList.remove('videoDlg');
 if(route!=='photos'||!currentGroup.includes(k))currentGroup=picKeys;
 atPic=currentGroup.indexOf(k);
 const r=P[k],clip=clipLink(r);
 box.innerHTML=`<div class="row ctrl"><div class="row"><button data-dir="-1">Previous</button><span class="dim">${atPic+1} / ${currentGroup.length}</span><button data-dir="1">Next</button></div><button id="shut">Close</button></div>
 <div class="view">${img(k,r.caption)}</div>
 <div class="caption"><div class="row"><h2 id="poptitle">${clean(r.title)}</h2><span class="dim">${r.kind} · ${r.width} × ${r.height}</span></div>
 <p>${clean(r.caption)}</p><div class="dim">${clean(r.credit)}</div>
 <div class="actions"><a href="${photoLink(r)}" data-rel="1">${r.label}</a>${outside(clip===r.page?'Original video':'Image source',r.page)}${clip&&clip!==r.page?outside('Original video',clip):''}${r.extra&&r.extra!==r.route?`<a href="${jump(D.ix[r.extra],r.extra.split('#')[1])}" data-rel="1">Profile notes</a>`:''}</div></div>`;
 if(!box.open)box.showModal();$('#shut').focus({preventScroll:true});box.scrollTop=0
}
function photoMove(n){if(videoOpen){shiftVideo(n);return;}popPhoto(currentGroup[(atPic+n+currentGroup.length)%currentGroup.length])}
document.addEventListener('click',e=>{
 const v=e.target.closest('[data-img]');if(v){popPhoto(v.dataset.img);return}
 const b=e.target.closest('[data-dir]');if(b){photoMove(Number(b.dataset.dir));return}
 if(e.target.closest('#shut,[data-rel]')||e.target===box)box.close()
});
box.addEventListener('keydown',e=>{if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();photoMove(e.key==='ArrowLeft'?-1:1)}});


const V=D.videos;
const filmicon='<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="2" y="4" width="20" height="16" rx="2"/><path d="M10 8.5 16 12l-6 3.5Z"/></svg>';
const vThumb=(v,ix='')=>`<button class="vthumb${(!v.wide||v.width/v.height>1.91)?' portrait':''}" data-video="${v.id}" data-record="${ix}" aria-label="View thumbnail · ${clean(v.title)}"><img loading="lazy" decoding="async" src="${imageUrl(v.img)}" alt="${clean(v.title)}" width="${v.width}" height="${v.height}"><span class="zoomIcon"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 10V4h6M14 4h6v6M20 14v6h-6M10 20H4v-6"/></svg></span></button>`;
function vSource(v,item){
 if(byReporter(v)||relatedClip(v,item))return watchLabel(v,item);
 if(item?.vlabel==='Archived original')return 'Archived original';
 return v.platform==='YouTube'?'YouTube':'Video';
}
const vDate=v=>v.cards.map(i=>D.cards[i].publicationDate).filter(Boolean).sort().at(-1)||'';
let vGroup=[],vAt=0,videoOpen=false;
const vDest=(v,s='')=>{
 const matching=v.refs.find(ref=>ref[0]===s);
 const c=v.cards.map(i=>D.cards[i]).find(c=>D.ix[c.readRoute||c.route]);
 const point=matching||v.refs[0];
 if(s&&matching)return jump(s,matching[1]);
 return c?jump(D.ix[c.readRoute||c.route],(c.readRoute||c.route).split('#')[1]):(point?jump(point[0],point[1]):'')
};
const vTitle=v=>v.cards.length?D.cards[v.cards[0]].title:v.title;
function galleryTile(v,slug=''){
 const target=vDest(v,slug);
 return `<div class="pictable">${vThumb(v)}<div class="vsource">${clean(v.channel)}${!slug&&vDate(v)?' · '+clean(vDate(v).slice(0,4)):''}</div><h3><button data-video="${v.id}">${clean(slug?v.title:vTitle(v))}</button></h3><div class="vidlink">${outside(watchLabel(v),v.url)}${target?`<a href="${target}">${slug?'Read passage':'Related sections'}</a>`:''}</div></div>`
}
function videoPanel(a){
 const keys=D.sections[a.slug]||[];if(a.p==='watch-picks')return;
 if(!keys.length)return;
 const article=$('.prose'),panel=document.createElement('details');
 panel.className='vstrip';
 panel.innerHTML=`<summary>Videos in this section (${keys.length})</summary><div class="vgrid"></div>`;
 panel.addEventListener('toggle',()=>{
  if(panel.open&&!panel.querySelector('.pictable'))panel.querySelector('.vgrid').innerHTML=keys.map(k=>galleryTile(V[k],a.slug)).join('')
 });
 article.prepend(panel);
}
function videoPage(){
 document.title='Videos · A&J Archive';
 const list=Object.values(V).sort((a,b)=>vDate(b).localeCompare(vDate(a))||vTitle(a).localeCompare(vTitle(b),'zh-CN'));
 const options=(k,title,items)=>`<label class="select"><select aria-label="${title}" id="${k}"><option value="">${title}</option>${items.map(([id,t])=>`<option value="${id}" ${params.get(k)===id?'selected':''}>${t}</option>`).join('')}</select></label>`;
 m.innerHTML=`<div class="wrap" id="videoList">${headline('Videos','Video index')}${libraryTabs("videos")}<div class="filters">${searchbar()}${options('p','Both people',[['amy','Amy Acker'],['james','James Carpinello']])}${options('source','All sources',[['cards','Interviews'],['chapters','From the articles'],['other','Other platforms']])}<button id="clear" class="quiet">Reset</button></div>
 <div class="tabs">${['Root','Angel','Live with Lil','Shanghai','The Lost Boys','Rock of Ages'].map(s=>`<button data-q="${s}">${s}</button>`).join('')}</div>
 <div class="vcount" aria-live="polite"></div><div class="vgrid"></div><div class="pager"></div></div>`;
 function showList(){
 const q=norm($('#q').value),p=$('#p').value,sel=$('#source').value;
 const matches=list.filter(v=>(!p||v.people.some(n=>n.toLowerCase()===p))&&(!sel||sel==='cards'&&v.cards.length||sel==='chapters'&&!v.cards.length||sel==='other'&&v.platform!=='YouTube')&&(!q||norm([v.id,v.platform,v.title,ALT.videos[v.id]?.title,v.channel,...v.cards.map(i=>{const c=D.cards[i];return [c.title,ALT.cards[i].title,ALT.cards[i].state,ALT.cards[i].workName,c.state,c.category,c.workName,c.person].join(' ')}),...v.refs.map(r=>A[r[0]].title+' '+ALTART[r[0]].title)].join(' ')).includes(q)));
 const maxPage=Math.max(1,Math.ceil(matches.length/18)),pg=Math.max(1,Math.min(maxPage,Number(params.get('page'))||1));
 const page=matches.slice((pg-1)*18,pg*18);
 $('.vcount').textContent=matches.length+(matches.length===1?' video':' videos')+' · Select a thumbnail for details and sources';
 $('.vgrid').innerHTML=page.length?page.map(v=>galleryTile(v)).join(''):'<p class="empty">No matching videos. Try resetting the filters.</p>';
 $('.pager').innerHTML=maxPage>1?`<button id="prev" ${pg===1?'disabled':''}>Previous</button><span>${pg} / ${maxPage}</span><button id="next" ${pg===maxPage?'disabled':''}>Next</button>`:'';
 if(maxPage>1)for(const [id,n]of [['prev',-1],['next',1]])$('#'+id).onclick=()=>{remember('page',pg+n);showList();window.scrollTo(0,0)}
 }
 for(const k of ['q','p','source'])$('#'+k).oninput=()=>{remember(k,$('#'+k).value);remember('page','');showList()};
 $('#clear').onclick=()=>{for(const k of ['q','p','source'])$('#'+k).value='';params=new URLSearchParams();remember('q','');showList()};
 showList()
}
function videoPopup(id,rid){
 const v=V[id];if(!v)return;
 const from=(rid!==undefined&&rid!==''&&v.cards.includes(Number(rid)))?D.cards[Number(rid)]:null;
 vAt=vGroup.indexOf(id);videoOpen=true;box.classList.add('videoDlg');
 const places=new Map();
 for(const i of v.cards){
  const c=D.cards[i],ref=c.readRoute||c.route,slug=D.ix[ref],a=A[slug];if(!a)continue;
  places.set(jump(slug,ref.split('#')[1]),c.person+' · '+(names[a.p]?'Section '+a.n+'':a.title));
 }
 for(const [slug,line] of v.refs){
  if([...places.keys()].some(h=>h.startsWith('#read/'+slug+'?')))continue;
  const a=A[slug];if(!a)continue;
  places.set(jump(slug,line),names[a.p]?person(a.p).split(' ')[0]+' · Section '+a.n+'':a.title)
 }
 const extra=[...new Set(v.cards.map(i=>D.cards[i]).filter(c=>c.page!==v.url&&!c.oldMoved).map(c=>c.page))];
 const card=from||D.cards[v.cards[0]],repost=byReporter(v);
 box.innerHTML=`<div class="row ctrl"><div class="row">${vGroup.length>1?`<button data-vdir="-1">Previous</button><span class="dim">${vAt+1} / ${vGroup.length}</span><button data-vdir="1">Next</button>`:'Video Thumbnail'}</div><button id="shut">Close</button></div>
 <div class="view"><img src="${imageUrl(v.img)}" alt="${clean(v.title)}"></div><div class="caption"><h2 class="videoTitle" id="poptitle">${clean(v.title)}</h2><div class="videoCredit">${clean(v.channel)} · ${v.width} × ${v.height}</div>
 ${repost?'<p class="sourceNote">The original reporter reuploaded this video. Both the original article and the reupload are linked here.</p>':''}
 <div class="actions"><a class="videoGo" target="_blank" rel="noopener noreferrer" href="${clean(v.url)}">${watchLabel(v,card)}</a>${[...places].map(([h,t])=>`<a href="${h}" data-rel="1">${clean(t)}</a>`).join('')}${extra.map(h=>outside(extraLabel(h),h)).join('')}</div></div>`;
 if(!box.open)box.showModal();$('#shut').focus({preventScroll:true});box.scrollTop=0;
}
function shiftVideo(delta){videoPopup(vGroup[(vAt+delta+vGroup.length)%vGroup.length])}
document.addEventListener('click',ev=>{
 const t=ev.target.closest('[data-video]');if(t){
  vGroup=[...new Set(Array.from(m.querySelectorAll('[data-video]'),x=>x.dataset.video))];videoPopup(t.dataset.video,t.dataset.record);return
 }
 const b=ev.target.closest('[data-vdir]');if(b)shiftVideo(Number(b.dataset.vdir))
});
box.addEventListener('close',()=>{videoOpen=false;box.classList.remove('videoDlg')});

function hero(){
 const k=active,fn=person(k).split(' ');
 return `<div class="visual">${img(k,person(k))}</div><div class="cover"><div class="role">${role[k]}</div><h1 class="${k=='james'?'wide':''}">${fn[0]} <i>${fn[1]}</i></h1>
 <div class="works">${works[k].map(w=>`<a href="#read/${w[1]}">${w[0]}</a>`).join('')}</div>
 <div class="actions"><a class="primary" href="#people/${k}">Profile</a><a class="quiet" href="#library?p=${k}">Interviews</a></div>
 <div class="picker" aria-label="Choose a profile">${['amy','james'].map(x=>`<button data-choice="${x}" class="${k===x?'on':''}" aria-pressed="${k===x}">${img(x)}${person(x)}</button>`).join('')}</div></div>`
}
function tile(f,small=false){
 const image=`<figure>${img(f[3],f[0])}</figure>`;
 return `<a class="${small?'tile':'lead'}" href="${fHref(f)}">${image}<div>${EN&&f[4]===f[0]?'':info(f[4],'')}<h3>${clean(f[0])}</h3>${small?'<span>'+f[5]+'</span>':'<p>'+clean(f[7])+'</p>'}</div></a>`
}
const cap=(zh,en,label,href)=>`<div class="cap"><h2>${zh} <span class="en">${en}</span></h2><a class="quiet" href="#${href}">${label}</a></div>`;
function people(k){
 active=k;topic=params.get('t')||'All sections';
 const list=D.art.filter(a=>a.p===k),tags=['All sections',...new Set(list.map(a=>a.topic))];
 m.innerHTML=`<div class="wrap">${headline(person(k),'Profiles',k)}
 <div class="filters"><div class="tabs">${Object.keys(names).map(n=>`<a class="${k===n?'on':''}" href="#people/${n}">${person(n)}</a>`).join('')}</div><a class="quiet" href="#library?p=${k}">Interviews</a></div>
 <p class="deck intro">${clean(detail(k))}</p><div class="index"><aside>${tags.map(t=>`<button class="${topic===t?'on':''}" data-topic="${clean(t)}">${clean(t)}</button>`).join('')}</aside>
 <div><div class="query">${$('.tools a').innerHTML}<input type="search" id="term" placeholder="Search titles and text" aria-label="Search titles and text" value="${clean(params.get('q'))}"></div><div id="hits"></div></div></div></div>`;
 const filter=()=>{
 const needle=keys($('#term').value);
 let hits=list.filter(a=>(topic==='All sections'||a.topic===topic)&&(!needle.length||matches(needle,norm(a.title+' '+a.html.replace(/<[^>]*>/g,'')+' '+ALTART[a.slug].title+' '+ALTART[a.slug].html.replace(/<[^>]*>/g,'')))));
 $('#hits').innerHTML='<div class="dim" style="margin-top:12px">'+hits.length+(hits.length===1?' section':' sections')+'</div>'+hits.map(a=>`<a href="${jump(a.slug)}" class="chapter"><span class="dim">Section ${a.n}</span><h3>${clean(a.title)}</h3><span class="dim">${clean(a.topic)}</span></a>`).join('')+(!hits.length?'<p class="empty">No matches in this topic. Try a shorter search or select All sections.</p>':'');
 };
 $('#term').oninput=()=>{remember('q',$('#term').value);filter()};filter()
}
function remember(key,value){value?params.set(key,value):params.delete(key);try{history.replaceState(null,'','#'+route+(params.size?'?'+params:''))}catch{};if(document.getElementById('language'))syncPosition()}

const searchbar=()=>`<label class="query">${$('.tools a').innerHTML}<input id="q" type="search" aria-label="Search the archive" placeholder="Title, character, show or keyword" value="${clean(params.get('q'))}"></label>`;
function focusLine(id,highlight=true){
 const el=document.getElementById(id);
 if(!el)return;
 for(const details of document.querySelectorAll('.evidence'))if(details.contains(el))details.open=true;
 document.querySelectorAll('.hit').forEach(x=>x.classList.remove('hit'));
 if(highlight&&el.textContent.trim())el.classList.add('hit');
 const figEl=el.closest('details')||el; (figEl.previousElementSibling?.classList.contains('print')?figEl.previousElementSibling:el).scrollIntoView({block:'start'})
}
function read(slug){
 const a=A[slug];if(!a)return home();
 if(names[a.p])active=a.p;
 const f=feats.find(f=>f[1]===slug),k=a.p;
 let siblings=D.art.filter(x=>x.p===k),before=siblings[a.n-2],after=siblings[a.n],title=a.title;
 if(!names[k]){const grp=groups.find(g=>g[1].includes(k))?.[1]||[],i=grp.indexOf(k);before=A[grp[i-1]+'-1'];after=A[grp[i+1]+'-1']}
 document.title=title+' · A&J Archive';
 m.innerHTML=`<div class="wrap paper"><div class="readtitle"><div class="row"><a class="quiet" href="${names[k]?'#people/'+k:'#journal'}">${person(k)}${names[k]?' / Section '+a.n+'':''}</a><div class="tools"><button aria-label="Smaller text" data-size="-1">A−</button><button aria-label="Larger text" data-size="1">A+</button></div></div><h1 class="big">${clean(title)}</h1></div>
 <div class="read"><article class="prose">${D.covers[slug]?shot(D.covers[slug]):''}${a.html}<div class="pager">${before?`<a class="quiet" href="${jump(before.slug)}">Previous</a>`:''}<a href="${names[k]?'#people/'+k:'#journal'}">Contents</a>${after?`<a class="quiet" href="${jump(after.slug)}">Next</a>`:''}</div></article><aside class="side"></aside></div></div>`;
 insertShots(a);videoPanel(a);const local=[...document.querySelectorAll('.prose h2,.prose h3,.prose h4')].filter(t=>t.parentNode.id);
 const subs=local.map(x=>`<a href="${jump(slug,x.parentNode.id)}">${clean(x.textContent)}</a>`).join('');
 const rel=siblings.filter(x=>x!==a&&x.topic===a.topic).slice(0,4).map(x=>`<a href="${jump(x.slug)}">${clean(x.title)}</a>`).join('');
 $('.side').innerHTML=`<details ${innerWidth>740?'open':''}><summary>${local.length?'On this page':'Related sections'}</summary>${subs}${rel&&subs?'<h3>Related sections</h3>':''}${rel}<h3>Keep reading</h3><a href="#contents">Archive index</a><a href="#journal">Editor’s picks</a><a href="#library${names[k]?'?p='+k:''}">Interviews</a></details>`;
 const pos=params.get('at');
 if(a.p==='audio')$('.prose').insertAdjacentHTML('afterbegin','<div class="tabs"><a href="#records">Browse all 396 sources</a></div>');
 if(a.p==='watch-picks')$('.prose').insertAdjacentHTML('afterbegin','<div class="tabs"><a href="#videos">Videos</a></div>');
 if(pos&&/^L[0-9]+$/.test(pos)&&pos!==a.head&&pos!=='L1')requestAnimationFrame(()=>focusLine(pos))
}

const H=D.home, M=D.memo, namesByPage={amy:'Amy Acker',james:'James Carpinello'};
const to=k=>'#'+D.routes[k], line=u=>D.ix[u]?jump(D.ix[u],u.split('#')[1]):'',txt=x=>clean(x.replace(/^#+\s*/,''));
const label=(k)=>M[k][0], detail=(k)=>M[k][1];
const groups=[
 ['Profile',['amy','james']],['Features and guides',['feature-work','james-update','lil-deep','watch-picks','topics','guide']],
 ['Interviews and panels',['asr-shanghai','asr-denver-paris','asr-panels','asr-loopback','asr-short','asr-redson','asr-update']],
 ['Social media',['amy-ig','amy-x','james-ig','james-x']],['Posts and sources',['amy-ig-links','amy-x-links','james-ig-links','james-x-links','audio']],
 ['By title and date',['interviews','interviews-poi','interviews-angel','interviews-other','timeline','james-interviews','james-timeline']],
 ['Reference',['library','captions','search','home','documents']]
];
const linkBlock=k=>`<a class="listing" href="${to(k)}"><h3>${clean(label(k))}</h3><p>${clean(detail(k))}</p></a>`;
const groupRows=(n)=>`<section class="block">${cap(groups[n][0],'','Archive index','contents')}<div class="lists">${groups[n][1].map(linkBlock).join('')}</div></section>`;
const intro=k=>`<p class="deck intro">${clean(D.intros[k][2])}</p>`;
function directory(){
 document.title='Archive index · A&J Archive';
 m.innerHTML=`<div class="wrap">${headline('Archive index','Contents')}${intro('documents')}${groups.map(([t,items])=>`<section class="block"><div class="cap"><h2>${t}</h2><span class="en">${items.length}</span></div><div class="lists">${items.map(linkBlock).join('')}</div></section>`).join('')}</div>`
}
function home(){
 const recent=D.cards.filter(x=>!x.extra&&x.publicationDate).sort((a,b)=>b.publicationDate.localeCompare(a.publicationDate)).slice(0,4);
 const entry=(n,url)=>`<a class="listing" href="${url}"><span class="en">${n===3?'Amy Acker':'James Carpinello'}</span><h3>${txt(H[n][1])}</h3><p>${clean(H[n][2])}</p></a>`;
 m.innerHTML=`<section class="hero">${hero()}</section><div class="wrap">
 <div class="foreword"><p>${clean(H[1][2])}</p><a class="quiet" href="#contents">Archive index ↗</a></div>
 <section class="block featured">${cap('Editor’s picks','Features','All features','journal')}<div class="press">${tile(feats[0])}<div class="stack">${[1,2,3].map(i=>tile(feats[i],true)).join('')}</div></div></section>
 <section class="block">${cap('Recent work','On record','Timeline','time')}<div class="lists">${entry(3,line('/amy/#L6519'))}${entry(7,line('/james/#L2520'))}</div></section>
 ${viewing()}<section class="block">${cap('Recent interviews','Interviews','Browse interviews','library')}${recent.map(x=>card(x,false)).join('')}</section>
 <section class="block">${cap('By title','By work','Browse by title','library?p=amy')}<div class="lists thirds">${['poi','angel','other'].map((v,i)=>`<a class="listing" href="#library?p=amy&work=${v}"><h3>${txt(H[8][5+7*i])}</h3><p>${clean(H[8][6+7*i])}</p></a>`).join('')}</div></section></div>`
}
function journal(){
 const group=params.get('type')||'All',all=group==='All';
 document.title='Features · A&J Archive';
 m.innerHTML=`<div class="wrap">${headline('Features','Features')}<div class="tabs">${['All','Person','Collaboration','Work','Stage','Interview','Live Events','Social media'].map(t=>`<a href="#journal?type=${encodeURIComponent(t)}" class="${group===t?'on':''}">${showCategory(t,'journal')}</a>`).join('')}<a href="#contents">Archive index ↗</a></div>
 <section class="gallery">${feats.filter(f=>all||f[6]===group).map(f=>tile(f)).join('')}</section>
 ${all||group==='Person'||group==='Interview'?groupRows(1):''}${all||group==='Live Events'||group==='Interview'?groupRows(2):''}${all||group==='Social media'?groupRows(3)+groupRows(4):''}</div>`
}
const selectBox=(k,title,items)=>`<label class="select"><select aria-label="${title}" id="${k}"><option value="">${title}</option>${items.map(([id,t])=>`<option value="${clean(id)}" ${params.get(k)===id?'selected':''}>${clean(t)}</option>`).join('')}</select></label>`;
const pickWho=()=>selectBox('p','Both people',[['amy','Amy Acker'],['james','James Carpinello']]);
const libraryTabs=(which)=>`<div class="tabs primaryTabs">${[['library','Interviews'],['records','Source library'],['videos','Videos'],['captions','Captions and speakers']].map(([k,t])=>`<a class="${which===k?'on':''}" href="#${k}">${k==='videos'?filmicon:''}${t}</a>`).join('')}</div>`;
const keys=s=>s.split(/\s+/).map(norm).filter(Boolean), matches=(q,t)=>q.every(a=>t.includes(a));
const metaText=x=>[x.title,ALT.cards[x.rid].title,ALT.cards[x.rid].state,ALT.cards[x.rid].workName,ALT.cards[x.rid].dateText,...Object.values(ALT.cards[x.rid].fields),ALT.videos[x.vk]?.title,x.person,x.workName,x.state,x.category,x.vk,x.page,x.key,x.dateText,...Object.values(x.fields),V[x.vk]?.channel,V[x.vk]?.title].join(' ');
function bindFilters(fn){
 const bind=[...m.querySelectorAll('.filters input,.filters select,#withVid')];
 bind.forEach(i=>i.oninput=()=>{remember(i.id==='withVid'?'video':i.id,i.type==='checkbox'?(i.checked?'1':''):i.value);remember('page','');fn()});
 $('#clear').onclick=()=>{params=new URLSearchParams();remember('q','');render()};
 fn()
}
function paginate(results,fn,size=12){
 const pages=Math.max(1,Math.ceil(results.length/size)),pg=Math.max(1,Math.min(pages,parseInt(params.get('page'),10)||1));
 $('#hits').innerHTML=results.length?results.slice((pg-1)*size,pg*size).map(x=>fn(x)).join(''):'<p class="empty">No matches. Try a shorter search or reset the filters.</p>';
 const pager=$('.pager');pager.innerHTML=pages>1?`<button id="prev" ${pg===1?'disabled':''}>Previous</button><span>${pg} / ${pages}</span><button id="next" ${pg===pages?'disabled':''}>Next</button>`:'';
 if(pages>1)for(const [k,d]of [['prev',-1],['next',1]])$('#'+k).onclick=()=>{remember('page',pg+d);paginate(results,fn,size);$('#counts').scrollIntoView()}
}
const outputArea='<div id="counts" class="dim" aria-live="polite"></div><div id="hits"></div><div class="pager"></div>';
const shortcuts=()=>`<div class="tabs">${['Root','Person of Interest','Angel','Live with Lil','Cello','The Lost Boys','Outside'].map(t=>`<button data-q="${t}">${t}</button>`).join('')}</div>`;
const targetOf=x=>line(x.readRoute||x.route);
function card(x,time=false,rec=false){
 const v=V[x.vk],dest=targetOf(x),d=rec?x.recDate:time?(x.timelineDate||x.publicationDate):x.publicationDate;
 const tag=rec?'Catalog date':time&&x.interviewDate&&x.interviewDate===d?'Interview or event':'Published';
 const head=info(x.person+(x.extra?' · Related material':''),x.workName||({poi:'Person of Interest',angel:'Angel'})[x.category]||'');
 const pic=v?vThumb(v,x.rid):D.byurl[x.page]?'<div class="miniature">'+fig(D.byurl[x.page])+'</div>':'';
 return `<article class="result ${v?'rVideo':''}"><div>${pic||`<div class="date">${clean(d||'Date unknown')}</div><span class="dim">${d?tag:''}</span>`}</div><div>
 ${pic?info(x.person+(x.extra?' · Related material':''),d?tag+' '+d:'Date unknown'):head}
 <h3><a href="#item/${x.rid}">${clean(x.title)}</a></h3><p>${clean(rec&&x.fields['Catalog overview']||x.state)}</p>
 ${v?`<div class="vsource">${vSource(v,x)} · ${clean(v.channel)}</div>`:''}</div>
 <div class="links"><a href="#item/${x.rid}">Details</a>${dest?`<a href="${dest}">Read passage</a>`:''}${outside(v?(watchLabel(v,x)):'Original source',v?.url||x.page)}</div></article>`
}
function library(time=false,rec=false){
 const day=time?'timelineDate':rec?'recDate':'publicationDate';
 const data=D.cards.filter(x=>rec?x.record:!x.extra);
 const years=[...new Set(data.map(c=>(c[day]||'').slice(0,4)).filter(x=>/^\d{4}$/.test(x)))].sort().reverse();
 const work=[['poi','Person of Interest'],['angel','Angel'],['other','Amy · Other work and career'],...[...new Set(D.cards.filter(x=>x.person==='James'&&x.workName).map(x=>x.workName))].map(n=>[n,'James · '+n])];
 const heading=time?'Timeline':rec?'Source library':'Interviews';
 document.title=heading+' · A&J Archive';
 m.innerHTML=`<div class="wrap">${headline(heading,time?'Timeline':rec?'Source library':'Interviews')}
 ${time?'':libraryTabs(route)}<div class="filters">${searchbar()}${pickWho()}${selectBox('year',rec||time?'All years':'Publication year',years.map(y=>[y,y]))}${selectBox('work','All titles',work)}<button id="clear" class="quiet">Reset</button></div>
 ${shortcuts()}<div id="blurb"></div><div class="vmenu"><label class="vopt"><input id="withVid" type="checkbox" ${params.get('video')==='1'?'checked':''}>Only entries with video thumbnails</label><a class="quiet" href="${rec?'#read/audio-1':time?'#library':'#records'}">${rec?'Audio index':time?'Browse interviews':'All 396 sources'}</a></div>${outputArea}</div>`;
 bindFilters(()=>{
 const who=$('#p').value,yr=$('#year').value,w=$('#work').value,q=keys($('#q').value);
 const results=data.filter(x=>(!$('#withVid').checked||!!x.vk)&&(!who||x.person.toLowerCase()===who)&&(!yr||x[day].startsWith(yr))&&(!w||(x.person==='James'?x.workName===w:x.category===w))&&(!q.length||matches(q,norm(metaText(x))))).sort((a,b)=>(b[day]||'').localeCompare(a[day]||''));
 const sub=rec?'library':time?(who==='james'?'james-timeline':'timeline'):who==='james'?'james-interviews':['angel','poi','other'].includes(w)?'interviews-'+w:who==='amy'?'interviews':'';
 $('#blurb').innerHTML=sub?intro(sub):'';
 $('#counts').textContent=results.length+(rec?(results.length===1?' source':' sources'):(results.length===1?' interview entry':' interview entries'))+' · '+results.filter(x=>x.vk).length+' with video thumbnails';
 paginate(results,x=>card(x,time,rec))
 })
}
function item(n){
 const x=D.cards[n];if(!x||!Number.isInteger(x.rid))return library();
 const v=V[x.vk],dest=targetOf(x),codes=[...new Set([...(x.fields['Speaker index']||'').split('、').filter(Boolean),...(extraCaptionIds.get(x.rid)||[])])];
 document.title=x.title+' · A&J Archive';
 m.innerHTML=`<div class="wrap credits item"><div class="row"><a class="quiet" href="#${x.extra?'records':'library?p='+x.person.toLowerCase()}">← ${x.extra?'Source library':x.person+' interviews'}</a><a href="#time?p=${x.person.toLowerCase()}">Timeline</a></div>
 <h1 class="big">${clean(x.title)}</h1><div class="meta">${clean(x.dateText||x.fields['Format'])}</div>
 ${v?`<div class="still">${vThumb(v,x.rid)}<div class="dim">${vSource(v,x)} · ${clean(v.channel)}</div></div>`:''}
 <p class="leadCopy">${clean(x.state)}</p><div class="tabs linksOut">${dest?`<a class="quiet" href="${dest}">Read passage</a>`:''}
 ${v?outside(watchLabel(v,x),v.url):''}${!v||(!x.oldMoved&&v.url!==x.page)?outside(v?extraLabel(x.page):'Original source',x.page):''}${x.more?outside('Catalog source',x.more):''}</div>
 <dl>${Object.entries(x.fields).filter(([k])=>k!=='Speaker index').map(([k,t])=>`<dt>${k}</dt><dd>${clean(t)}</dd>`).join('')}</dl>
 ${codes.length?`<h2>Captions and speakers</h2><div class="tabs">${codes.map((c,i)=>`<a href="#captions?id=${encodeURIComponent(c)}">Timecodes${codes.length>1?' · Version '+(i+1):''}</a>`).join('')}</div>`:''}
 ${!dest?'<p class="dim">There is no separate article for this entry. See the source linked above.</p>':''}</div>`
}


let lineIndex;
function getPairedIndex(slug){
 const template=document.createElement('template');template.innerHTML=ALTART[slug].html;
 const idx=new Map();
 for(const e of template.content.querySelectorAll('[id]')){
  if(e.querySelector('tr[id]'))continue;
  let text=e.textContent;
  if(e.querySelector('li[id]'))text=e.querySelector('li')?.textContent||text;
  idx.set(e.id,norm(text))
 }
 return idx
}
function makeIndex(){
 if(lineIndex)return lineIndex;
 lineIndex=[];
 for(const a of D.art){
  const template=document.createElement('template');
  template.innerHTML=a.html;
  const texts=[],paired=getPairedIndex(a.slug);
  for(const el of template.content.querySelectorAll('[id]')){
   if(el.querySelector('tr[id]'))continue;
   const pieces=[...el.childNodes].filter(n=>!n.id).map(n=>n.textContent);
   let text=pieces.join(' ').replace(/\s+/g,' ').trim();
   if(el.querySelector('li[id]'))text=el.querySelector('li')?.textContent||text;
   if(!text)continue;
   texts.push([el.id,text,norm(text)+' '+(paired.get(el.id)||'')])
  }
  const who=a.p.startsWith('james')?'james':a.p==='audio'||a.p==='topics'?'': 'amy';
  const title=norm([a.title,a.topic,ALTART[a.slug].title,ALTART[a.slug].topic,person(who)].join(' '));
  lineIndex.push({a,who,texts,title,all:title+texts.map(t=>t[2]).join(' ')})
 }
 return lineIndex
}
function find(){
 document.title='Search · A&J Archive';
 m.innerHTML=`<div class="wrap">${headline('Search','Find a passage')}${intro('search')}
 <div class="filters">${searchbar()}${pickWho()}${selectBox('scope','All content',[['text','Articles and features'],['profiles','Profiles'],['cards','Interviews and sources'],['index','Source index']])}<button id="clear" class="quiet">Reset</button></div>
 ${shortcuts()}${outputArea}</div>`;
 function paint(){
 const query=$('#q').value.trim(),q=keys(query),p=$('#p').value,scope=$('#scope').value;
 if(!q.length){$('#counts').textContent='';$('#hits').innerHTML=`<div class="lists">${['amy','james','watch-picks','feature-work','lil-deep','james-update'].map(linkBlock).join('')}</div>`;$('.pager').innerHTML='';return}
 const result=[],isIdx=k=>k.endsWith('-links')||k==='audio'||k==='topics';
 if(scope!=='cards')for(const r of makeIndex()){
  const a=r.a;
  if((p&&r.who&&p!==r.who)||(scope==='profiles'&&!names[a.p])||(scope==='index'&&!isIdx(a.p))||(scope==='text'&&isIdx(a.p))||!matches(q,r.all))continue;
  let best=null,rank=-1;
  for(const row of r.texts){
   const score=q.filter(t=>row[2].includes(t)).length;
   if(score>rank){best=row;rank=score}
   if(score===q.length)break
  }
  const text=best?.[1]||'',idx=Math.max(0,...query.split(/\s+/).map(q=>text.toLowerCase().indexOf(q.toLowerCase())).filter(z=>z>=0).slice(0,1)),start=Math.max(0,idx-42);
  const excerpt=(start?'…':'')+text.slice(start,start+155)+(text.length>start+155?'…':'');
  result.push({score:(matches(q,r.title)?20:0)+rank-(isIdx(a.p)?2:0),href:jump(a.slug,rank>0?best[0]:''),label:names[a.p]?person(a.p)+' · Section '+a.n+'':isIdx(a.p)?'Source index':'Features',title:a.title,excerpt});
 }
 const count=result.length;
 if(!scope||scope==='cards')for(const x of D.cards){
  if(p&&x.person.toLowerCase()!==p||!matches(q,norm(metaText(x))))continue;
  result.push({score:matches(q,norm(x.title+' '+ALT.cards[x.rid].title))?15:q.length-0.5,href:'#item/'+x.rid,label:x.person+' · '+(x.extra?'Related material':'Interview')+' '+(x.publicationDate||''),title:x.title,excerpt:x.state});
 }
 if(!scope)for(const [k,v]of Object.entries(M)){
  if(!D.intros[k]&&k!=='home'||p&&k.startsWith(p==='james'?'amy':'james'))continue;
  if(matches(q,norm([...v,...(D.intros[k]||[]),...(ALT.memo[k]||[]),...(ALT.intros[k]||[])].join(' '))))result.push({href:to(k),title:v[0],label:'Section',excerpt:v[1],score:0})
 }
 result.sort((a,b)=>b.score-a.score);
 $('#counts').textContent=result.length+(result.length===1?' result · ':' results · ')+count+(count===1?' article or index':' articles and indexes');
 paginate(result,r=>`<a class="match" href="${r.href}"><span class="dim">${clean(r.label)}</span><h3>${clean(r.title)}</h3><p>${clean(r.excerpt)}</p></a>`)
 }
 bindFilters(paint);if(!params.has('q'))$('#q').focus({preventScroll:true})
}
const statuses={human:'Confirmed by a reviewer · Amy',likely:'Likely',possible:'Possible',mixed:'Multiple speakers',pending:'Unconfirmed'};
function timecode(t){
 const n=Math.floor(t),hh=Math.floor(n/3600),pad=m=>String(m).padStart(2,'0');
 return (hh?hh+':':'')+pad(Math.floor(n%3600/60))+':'+pad(n%60)
}
function capEntry(c){
 const x=D.cards[c.rid],target=x&&targetOf(x)||line(c.route),url=c.url||x?.page,s=($('#state')?.value||'');
 const slots=c.slots.filter(t=>!s||s===t[0]);const spanCount=slots.reduce((n,t)=>n+t[1].length,0);
 const clock=([a,b])=>{
  const span=timecode(a)+'–'+timecode(b);
  if(url&&/^https?:\/\/(?:(?:www\.|m\.)?youtube\.com\/watch|youtu\.be\/)/.test(url)){
   const u=new URL(url);u.searchParams.set('t',Math.floor(a)+'s');return outside(span,u.href)
  }
  return span
 };
 return `<article class="cueBlock"><div class="dim">${c.kind==='caption'?'Captions':'Transcript'} · ${spanCount} ${spanCount===1?'segment':'segments'}${c.version?' · '+clean(c.version):''}</div><h3>${clean(c.name)}</h3>
 <div class="tabs">${url?outside('Original source',url):''}${target?`<a href="${target}">Read passage</a>`:''}${x?`<a href="#item/${x.rid}">View entry</a>`:''}</div>
 ${slots.length?`<details ${params.has('id')||s?'open':''}><summary>Timecodes and speakers</summary><div class="cueTime">${slots.map(([stat,spans,id])=>`<div><span class="dim">${statuses[stat]}</span><span>${spans.map(clock).join(' ')}${['CTX0168','CTX0169'].includes(id)?' · Speaker unconfirmed':''}</span></div>`).join('')}</div></details>`:'<span class="dim">No timecoded passages are listed.</span>'}</article>`
}
function captions(){
 document.title='Captions and speakers · A&J Archive';
 m.innerHTML=`<div class="wrap">${headline('Captions and speakers','Captions') }${libraryTabs(route)}${intro('captions')}
 <div class="filters">${searchbar()}${pickWho()}${selectBox('state','All statuses',Object.entries(statuses))}<button id="clear" class="quiet">Reset</button></div>
 <p class="dim intro">The person filter groups related sources. Only entries marked “Confirmed by a reviewer” identify a verified speaker. Other timecodes help locate passages and may include several voices.</p>${outputArea}</div>`;
 bindFilters(()=>{
 const p=$('#p').value,s=$('#state').value,q=keys($('#q').value),id=params.get('id');
 const results=D.cap.filter(c=>(!id||c.id===id)&&(!p||c.person.toLowerCase()===p)&&(!s||c.slots.some(t=>t[0]===s))&&(!q.length||matches(q,norm([c.name,altCaptionIndex.get(c.id)?.name,ALT.cards[c.rid]?.workName,ALT.cards[c.rid]?.title,D.cards[c.rid]?.title,c.url,c.id,c.slots.map(t=>t[2]).join(' '),D.cards[c.rid]?.workName].join(' ')))));
 $('#counts').innerHTML=results.length+(results.length===1?' source':' sources')+(id?' <a class="quiet" href="#captions">All sources</a>':'');
 paginate(results,capEntry,12)
 })
}
function notes(){
 document.title='Source notes · A&J Archive';
 m.innerHTML=`<div class="wrap credits"><h1 class="big">Source notes</h1><p>Use these references to check the interviews against their sources.</p><h2>Live interviews</h2><p>The Shanghai interviews distinguish the interpreter’s words from the original English answers. The speakers at 02:42–03:31 and 00:55–01:41 in two MTV group interviews remain unconfirmed.</p><div class="tabs"><a href="#read/amy-74">MTV interviews</a><a href="#read/asr-shanghai-1">Shanghai panels</a><a href="#captions?state=pending">Unconfirmed segments</a></div>
 <h2>James’s Stage Interviews</h2><p>Some Playbill recording dates are estimates based on countdowns mentioned in the episodes. Certain speakers in the group interviews have yet to be identified.</p><div class="tabs"><a href="#read/james-update-1">Onstage and backstage</a><a href="#captions?p=james">Timecodes</a><a href="#library?p=james&q=Playbill">Playbill interviews</a></div>
 <h2>Related material</h2>${D.cards.filter(x=>x.route.startsWith('/progress/')).map(x=>card(x)).join('')}</div>`
}


function credits(){
 document.title='About the archive · A&J Archive';
 m.innerHTML=`<div class="wrap credits"><div class="en">A&J Archive</div><h1 class="big">About the archive</h1>
 <p>${clean(H[1][2])}</p><p>${clean(H[13][0])}. The archive includes spoilers. <a href="/en/translation/">How the English edition was prepared</a>. Some entries draw on public captions and automatic transcripts. Recording and publication dates are listed separately.</p>
 <div class="tabs"><a href="#contents">Archive index</a><a href="#notes">Source notes</a><a href="#captions">Captions and speakers</a></div>
 <h2>Finding an interview</h2><p>Press Ctrl / ⌘ + K to search articles, features and interviews. Among the 493 interview entries, 390 also appear in Source library. That collection adds 6 related items, including shorts, acknowledgments and interviews with collaborators.</p>
 <h2>Images and video</h2><p><a href="#photos">Photos</a> and <a href="#videos">Videos</a> list the sources, upload channels and related sections. The two portraits on the homepage are credited below. Select an image to view its credit and original source.</p>
 <div class="lists">${Object.entries(D.refs).map(([k,v])=>`<div>${img(k,person(k))}${outside(person(k),v)}</div>`).join('')}</div>
 <h2>Design references</h2><p>${outside('Spurgeon · StyleShout','https://styleshout.com/free-templates/spurgeon/')} ${outside('The Borough Journal','https://freecsstemplates.com/templates/borough/')} ${outside('Quiet Pages','https://github.com/xocothemes/quietpages')}</p></div>`
}
function render(){
 let hash=location.hash.slice(1);
 const initial=document.documentElement.dataset.page||'home';
 if(!hash){
  hash=D.routes[initial]||'home';
  const q=new URLSearchParams(location.search).get('q');
  if(q&&['search','captions','interviews','james-interviews','interviews-poi','interviews-other','interviews-angel','library','timeline','james-timeline'].includes(initial))hash+=(hash.includes('?')?'&':'?')+new URLSearchParams({q}).toString();
 }
 if(/^L\d+$/.test(hash))hash=line('/'+initial+'/#'+hash).slice(1)||D.routes[initial]||'home';
 if(hash.startsWith('caption--'))hash='captions?id='+encodeURIComponent(hash.slice(9));
 if(hash.startsWith('/'))hash=line(hash).slice(1)||D.routes[hash.replaceAll('/','')]||'home';
 const [path,s='']=hash.split('?');route=path;params=new URLSearchParams(s);
 if(params.has('parallel')){parallel=params.get('parallel')==='1';try{sessionStorage.setItem(comparisonFlag,parallel?'yes':'no')}catch{}}
 if(params.get('profile')==='james')active='james';
 const [key,v]=path.split('/');window.scrollTo(0,0);document.title='Amy Acker & James Carpinello · A&J Archive';
 const selected=['videos','records','item','captions'].includes(key)?'library':key==='read'?(names[A[v]?.p]?'people':'journal'):key;
 document.querySelectorAll('nav a').forEach(a=>a.classList.toggle('on',a.hash==='#'+selected));
 if(box.open)box.close();
 if(key==='videos')videoPage();else if(key==='photos')photos();else if(key==='people')people(Object.hasOwn(names,v)?v:active);
 else if(key==='read'&&Object.hasOwn(A,v))read(v);else if(key==='journal')journal();else if(key==='contents')directory();
 else if(['library','records','time'].includes(key))library(key==='time',key==='records');else if(key==='find')find();
 else if(key==='item')item(v);else if(key==='credits')credits();else if(key==='captions')captions();else if(key==='notes')notes();else home();
 enhancePage(key,v);const h=m.querySelector('h1');if(h&&key!=='home')document.title=h.textContent+' · A&J Archive';if(!location.hash&&document.querySelector('meta[property="og:title"]'))document.title=document.querySelector('meta[property="og:title"]').content
}

document.addEventListener('click',e=>{
 const b=e.target.closest('button'),a=e.target.closest('a');
 if(b?.dataset.choice){active=b.dataset.choice;$('.hero').innerHTML=hero();syncPosition()}
 if(b?.dataset.q){$('#q').value=b.dataset.q;$('#q').dispatchEvent(new Event('input'))}
 if(b?.dataset.topic){remember('t',b.dataset.topic);people(active);window.scrollTo(0,0)}
 if(b?.dataset.size){size=Math.min(1.55,Math.max(1,size+Number(b.dataset.size)*.1));document.documentElement.style.setProperty('--fs',size+'rem')}
 if(a&&a.id!=='language'&&a.hash&&a.href===location.href&&!a.target){e.preventDefault();if(params.get('at'))focusLine(params.get('at'));else window.scrollTo(0,0)}
});
try{document.documentElement.classList.toggle('night',localStorage.getItem('aj-theme')==='night')}catch{}
$('#theme').onclick=()=>{const night=document.documentElement.classList.toggle('night');try{localStorage.setItem('aj-theme',night?'night':'light')}catch{}};
document.addEventListener('keydown',e=>{if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==='k'){e.preventDefault();if(box.open)box.close();if(route==='find')$('#q').focus();else location.hash='find'}});
if('scrollRestoration' in history)history.scrollRestoration='manual';

const langToggle=document.getElementById('language');
langToggle.addEventListener('pointerenter',syncPosition);
langToggle.addEventListener('focus',syncPosition);
langToggle.addEventListener('click',syncPosition);
for(const link of document.querySelectorAll('header a[data-route]'))link.setAttribute('href',link.dataset.route);
addEventListener('hashchange',render);render()


})();
}else{
(()=>{
"use strict";

const PACK=typeof ARCHIVE_PACK==='undefined'?JSON.parse(document.getElementById('archive-payload').textContent):ARCHIVE_PACK;
const DOC=document.documentElement;
const OFFLINE=DOC.dataset.offline==='1';
const EN=OFFLINE?new URLSearchParams(location.search).get('lang')==='en':DOC.lang==='en';
const langKey=EN?'en':'zh';
const altKey=EN?'zh':'en';
const ui=(a,b)=>EN?b:a;
const ARCHIVE={...PACK.shared,...PACK[langKey]};
const ALT={...PACK.shared,...PACK[altKey]};
const ALTART=Object.fromEntries(ALT.art.map(a=>[a.slug,a]));
const rootPrefix=DOC.dataset.root||'./';
if(OFFLINE&&EN){
 DOC.lang='en';
 document.querySelector('header').outerHTML=PACK.shell.head;
 document.querySelector('footer').outerHTML=PACK.shell.foot
}
function swapLabel(key){
 const map=PACK.pairs;
 return EN?Object.keys(map).find(s=>map[s]===key)||key:map[key]||key
}
const comparisonFlag='aj-bilingual-compare';
let parallel=false;
try{parallel=sessionStorage.getItem(comparisonFlag)==='yes'}catch{}
const primaryName=EN?'English':'中文';
const secondaryName=EN?'中文':'English';
function namesForSwitch(route,params){
 const copy=new URLSearchParams(params);
 for(const k of ['g','t','type','work'])if(copy.has(k))copy.set(k,swapLabel(copy.get(k)));
 if(route.startsWith('read/')){
  const y=document.querySelector('header').getBoundingClientRect().bottom+4;
  const here=[...document.querySelectorAll('.prose [id]')].find(n=>{
   if(!n.id.match(/^L\d+$/))return false;
   let b=n.getBoundingClientRect();return b.bottom>y&&b.top<innerHeight&&b.height>0
  });
  const anchored=document.querySelector('.prose .hit');
  if(anchored&&anchored.getBoundingClientRect().bottom>y&&anchored.getBoundingClientRect().top<innerHeight)copy.set('at',anchored.id);
  else if(here&&scrollY>125)copy.set('at',here.id);else if(scrollY<=125&&document.querySelector('.hit'))copy.delete('at')
 }
 if(route==='home'||route==='people'){if(active==='james')copy.set('profile','james');else copy.delete('profile')}
 if(parallel)copy.set('parallel','1');else if(params.has('parallel'))copy.set('parallel','0');else copy.delete('parallel');
 return '#'+route+(copy.size?'?'+copy:'')
}
function altUrl(){
 let url;
 if(OFFLINE){
  url=new URL(location.href);
  if(EN)url.searchParams.delete('lang');else url.searchParams.set('lang','en')
 }else{
  const page=DOC.dataset.page;
  const sub=page&&page!=='home'?page+'/':'';
  const end=location.protocol==='file:'||location.pathname.endsWith('index.html')?'index.html':'';
  url=new URL(rootPrefix+(EN?'':'en/')+sub+end,location.href)
 }
 url.hash=namesForSwitch(route,params);return url.href
}
function syncPosition(){
 const anchor=document.getElementById('language');
 if(anchor)anchor.href=altUrl()
}
function otherText(title,text){
 return '<div class="counterpart" lang="'+(EN?'zh-CN':'en')+'"><span class="versionName">'+secondaryName+'</span>'+(title?'<h2>'+clean(title)+'</h2>':'')+(text?'<p>'+clean(text)+'</p>':'')+'</div>'
}
function compareReading(a){
 const article=document.querySelector('.prose');
 const parallelArt=ALTART[a.slug];
 if(!parallel||!parallelArt||!article)return;
 document.querySelector('.readtitle h1').insertAdjacentHTML('afterend','<div class="parallelTitle" lang="'+(EN?'zh-CN':'en')+'">'+clean(parallelArt.title)+'</div>');
 const frag=document.createElement('template');
 frag.innerHTML=parallelArt.html;
 const alts=new Map([...frag.content.querySelectorAll('[id]')].map(n=>[n.id,n]));
 for(const el of [...article.querySelectorAll('div[id]')]){
  if(el.classList.contains('jumpmark'))continue;
  const right=alts.get(el.id);
  if(!right)continue;
  if(el.querySelector('table')){
   if(a.p.endsWith('-links'))continue;
   const cells=el.querySelectorAll('th,td'),pairs=right.querySelectorAll('th,td');
   if(cells.length!==pairs.length)continue;
   for(let i=0;i<cells.length;i++){
    if(cells[i].textContent.trim()===pairs[i].textContent.trim())continue;
    const alt=document.createElement('div');alt.className='altText';alt.lang=EN?'zh-CN':'en';
    alt.innerHTML=pairs[i].innerHTML;cells[i].append(alt)
   }
  }else if(el.querySelector('li')){
   const aa=el.querySelectorAll('li'),bb=right.querySelectorAll('li');
   for(let i=0;i<Math.min(aa.length,bb.length);i++){
    const clone=bb[i].cloneNode(true);clone.querySelectorAll('ol,ul').forEach(t=>t.remove());
    const secondary=document.createElement('div');secondary.className='altText';secondary.lang=EN?'zh-CN':'en';
    secondary.innerHTML=clone.innerHTML;
    if(aa[i].textContent.trim()!==clone.textContent.trim())aa[i].insertBefore(secondary,aa[i].querySelector('ul,ol'))
   }
  }else if(el.textContent.trim()!==right.textContent.trim()){
   const z=document.createElement('div');z.lang=EN?'zh-CN':'en';z.className='altText';
   for(const n of right.querySelectorAll('[id]'))n.removeAttribute('id');
   z.innerHTML=right.innerHTML;
   for(const h of z.querySelectorAll('h2,h3,h4')){const b=document.createElement('strong');b.innerHTML=h.innerHTML;h.replaceWith(b)}
   el.append(z)
  }
 }
}
function dualBar(){
 const box=document.querySelector('.readtitle .tools')||document.querySelector('.item>.row');
 if(!box)return;
 const btn=document.createElement('button');btn.id='compare';btn.className='compare';btn.setAttribute('aria-pressed',String(parallel));btn.textContent=ui('中英对照','Bilingual');btn.title=ui('逐段显示中英两种文本','Show both languages for each passage');
 btn.onclick=()=>{
  parallel=!parallel;
  try{sessionStorage.setItem(comparisonFlag,parallel?'yes':'no')}catch{}
  remember('parallel',parallel?'1':'0');render()
 };
 box.prepend(btn)
}
function enhancePage(key,v){
 if(key==='read'&&A[v]){
  dualBar();
  compareReading(A[v])
 }
 if(key==='item'&&D.cards[v]){
  dualBar();
  if(parallel){
   const twin=ALT.cards[v];document.querySelector('.leadCopy').insertAdjacentHTML('afterend',otherText(twin.title,twin.state));
   const notes=Object.entries(twin.fields).filter(([q])=>!['归属索引','Speaker index'].includes(q));
   document.querySelectorAll('dl dd').forEach((dd,i)=>{if(!notes[i])return;const [k,b]=notes[i];if(b!==dd.textContent)dd.insertAdjacentHTML('beforeend','<div class="altText" lang="'+(EN?'zh-CN':'en')+'"><strong>'+clean(k)+'</strong> · '+clean(b)+'</div>')})
  }
 }
 syncPosition()
}
function norm(s){
 return String(s||'').toLowerCase().normalize('NFKC')
 .replace(/\bpoi\b/g,'personofinterest').replace(/[.\s·—《》\-’']/g,'')
 .replaceAll('疑犯追踪','personofinterest').replaceAll('天赋异禀','thegifted')
 .replaceAll('神盾局特工','agentsofshield').replaceAll('无事生非','muchadoaboutnothing')
 .replaceAll('大提琴','cello').replaceAll('上海','shanghai')
}

const altCaptionIndex=new Map(ALT.cap.map(c=>[c.id,c]));
const extraCaptionIds=new Map();
for(const c of ARCHIVE.cap)if(Number.isInteger(c.rid)){
 const ids=extraCaptionIds.get(c.rid)||[];ids.push(c.id);extraCaptionIds.set(c.rid,ids)
}
const byReporter=v=>v?.cards.some(i=>['记者重发版','Reporter’s reupload'].includes(ARCHIVE.cards[i].vlabel))||false;
const relatedClip=(v,x)=>['相关视频','Related video'].includes(x?.vlabel);
const watchLabel=(v,x)=>byReporter(v)?ui('记者重发版','Reporter’s reupload'):relatedClip(v,x)?ui('相关视频','Related video'):ui('观看视频','Watch video');
const extraLabel=h=>h.includes('archive.org/')?ui('查看存档','View archived copy'):ui('原始记录','Original listing');
const showCategory=(tag,tab)=>!EN?tag:({Person:tab==='photos'?'Portraits':'Characters',Work:'Productions','Watch Picks':'Video picks',Collaboration:'Collaborations',Interview:'Interviews'})[tag]||tag;



const D=ARCHIVE,$=x=>document.querySelector(x),m=$('#main'),A=Object.fromEntries(D.art.map(a=>[a.slug,a]));
const clean=x=>String(x??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const photoURL={};
function imageUrl(k){
 if(!D.pics[k])throw new Error('Missing image '+k);
 if(!D.pics[k].startsWith('data:'))return D.pics[k].replace('@root/',rootPrefix);
 if(!photoURL[k]){const [prefix,b64]=D.pics[k].split(',');photoURL[k]=URL.createObjectURL(new Blob([Uint8Array.from(atob(b64),ch=>ch.charCodeAt(0))],{type:prefix.slice(5).split(';')[0]}))}
 return photoURL[k];
}
function img(k,alt=''){
 const ph=D.media[k],kind=ph?.kind;
 return '<img class="'+(kind==='视频封面'?'vid square':'')+'" src="'+imageUrl(k)+'" style="object-position:'+(ph?.focus||'50% 33%')+'" alt="'+clean(alt||ph?.caption||'')+'"'+(ph?' width="'+ph.width+'" height="'+ph.height+'"':'')+'>'
}
const names={amy:'Amy Acker',james:'James Carpinello'},person=k=>names[k]||'专题';
const outside=(label,url)=>`<a target="_blank" rel="noopener noreferrer" href="${clean(url)}">${clean(label)}</a>`;
const jump=(slug,id='')=>'#read/'+slug+(id?'?at='+id:'');
const fHref=f=>jump(f[1],D.covers[f[1]]||f[2]==='L6402'?'':f[2]),info=(a,b)=>`<div class="meta">${clean(a)}${b?'<em>'+clean(b)+'</em>':''}</div>`;
const headline=(name,en,who='')=>`<div class="cover-mini"><div><div class="en">${en}</div><h1 class="big">${name}</h1></div>${who?img(who,name):''}</div>`;
let active='amy',route,params,curpage=0,topic='',size=1.14;
const feats=D.feat,role={amy:'演员　·　编剧',james:'演员　·　制作人'};
const works={amy:[['Angel','amy-3'],['疑犯追踪','amy-6'],['无事生非','amy-5']],james:[['Rock of Ages','james-4'],['The Lost Boys','james-8']]};

const P=D.media,box=$('#lightbox'),picKeys=Object.keys(P);
const photoLink=r=>jump(r.slug,r.mode==='top'||r.id==='gYjYFTpcIT4'?'':r.route.split('#')[1]);
const fig=(k,isClip=false)=>{const r=P[k];return `<button type="button" class="openpic" aria-label="查看大图 · ${clean(r.title)}" data-img="${k}">${img(k,r.caption)}${isClip?`<time>${r.duration}</time>`:''}</button>`};
const clipLink=r=>r.video||(/youtube\.com\/watch/.test(r.page)?r.page:null);
function shot(k){
 const r=P[k],clip=clipLink(r);
 return `<figure class="print ${r.width<550?'mini':''}">${fig(k)}<figcaption>${clean(r.caption)}<span class="viewsrc">${clean(r.credit)} ${outside(clip&&clip===r.page?'播放原片':'图片出处',r.page)} ${clip&&clip!==r.page?outside('播放原片',clip):''}</span></figcaption></figure>`
}
function insertShots(a){
 for(const [id,k,after] of D.bodies[a.slug]||[]){
  const target=document.getElementById(id);if(!target)continue;
  const parent=target.closest('details.evidence')||target;
  parent.insertAdjacentHTML(after?'afterend':'beforebegin',shot(k));
 }
}
function viewing(){
 return `<section class="block">${cap('观看精选','Watch','精选导读','read/watch-picks-1')}<div class="watchdesk">${D.picked.map(k=>{
 const r=P[k];return `<article>${fig(k,true)}<h3><a href="${jump('watch-picks-1',r.watch)}">${clean(r.title)}</a></h3><div class="meta">${outside('原视频',r.page)}<a href="${photoLink(r)}">${k==='gYjYFTpcIT4'?'单场深读':'访谈笔记'}</a></div></article>`}).join('')}</div></section>`
}
let currentGroup=picKeys,atPic=0;
function photos(){
 const filter=params.get('g')||'全部';
 const opts=['全部','影视','舞台','合作','访谈','现场','观看精选','人物'];
 currentGroup=picKeys.filter(k=>filter==='全部'||P[k].group===filter);
 document.title='影像 · A&J Archive';
 m.innerHTML=`<section class="wrap" id="photoList">${headline('影像','Photo archive')}<div class="vmenu"><a href="#videos" class="jumpVid quiet">${filmicon} 视频目录</a></div><div class="tabs">${opts.map(t=>`<a href="#photos?g=${encodeURIComponent(t)}" class="${filter===t?'on':''}">${showCategory(t,'photos')}</a>`).join('')}</div>
 <div class="shots">${currentGroup.map(k=>{
   const r=P[k];return `<figure>${fig(k).replace('</button>',`<span>${r.kind}</span></button>`)}<figcaption><h3><a href="${photoLink(r)}">${clean(r.title)}</a></h3>
   <div class="meta"><a href="${photoLink(r)}">${r.label}</a><em>${outside(clipLink(r)?'原视频':'出处',clipLink(r)||r.page)}</em></div></figcaption></figure>`}).join('')}</div></section>`
}
function popPhoto(k){videoOpen=false;box.classList.remove('videoDlg');
 if(route!=='photos'||!currentGroup.includes(k))currentGroup=picKeys;
 atPic=currentGroup.indexOf(k);
 const r=P[k],clip=clipLink(r);
 box.innerHTML=`<div class="row ctrl"><div class="row"><button data-dir="-1">上一张</button><span class="dim">${atPic+1} / ${currentGroup.length}</span><button data-dir="1">下一张</button></div><button id="shut">关闭</button></div>
 <div class="view">${img(k,r.caption)}</div>
 <div class="caption"><div class="row"><h2 id="poptitle">${clean(r.title)}</h2><span class="dim">${r.kind}　·　${r.width} × ${r.height}</span></div>
 <p>${clean(r.caption)}</p><div class="dim">${clean(r.credit)}</div>
 <div class="actions"><a href="${photoLink(r)}" data-rel="1">${r.label}</a>${outside(clip===r.page?'原视频':'图片出处',r.page)}${clip&&clip!==r.page?outside('原视频',clip):''}${r.extra&&r.extra!==r.route?`<a href="${jump(D.ix[r.extra],r.extra.split('#')[1])}" data-rel="1">人物笔记</a>`:''}</div></div>`;
 if(!box.open)box.showModal();$('#shut').focus({preventScroll:true});box.scrollTop=0
}
function photoMove(n){if(videoOpen){shiftVideo(n);return;}popPhoto(currentGroup[(atPic+n+currentGroup.length)%currentGroup.length])}
document.addEventListener('click',e=>{
 const v=e.target.closest('[data-img]');if(v){popPhoto(v.dataset.img);return}
 const b=e.target.closest('[data-dir]');if(b){photoMove(Number(b.dataset.dir));return}
 if(e.target.closest('#shut,[data-rel]')||e.target===box)box.close()
});
box.addEventListener('keydown',e=>{if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();photoMove(e.key==='ArrowLeft'?-1:1)}});


const V=D.videos;
const filmicon='<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="2" y="4" width="20" height="16" rx="2"/><path d="M10 8.5 16 12l-6 3.5Z"/></svg>';
const vThumb=(v,ix='')=>`<button class="vthumb${(!v.wide||v.width/v.height>1.91)?' portrait':''}" data-video="${v.id}" data-record="${ix}" aria-label="查看封面 · ${clean(v.title)}"><img loading="lazy" decoding="async" src="${imageUrl(v.img)}" alt="${clean(v.title)}" width="${v.width}" height="${v.height}"><span class="zoomIcon"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 10V4h6M14 4h6v6M20 14v6h-6M10 20H4v-6"/></svg></span></button>`;
function vSource(v,item){
 if(byReporter(v)||relatedClip(v,item))return watchLabel(v,item);
 if(item?.vlabel==='存档原片')return '存档原片';
 return v.platform==='YouTube'?'YouTube':'视频';
}
const vDate=v=>v.cards.map(i=>D.cards[i].publicationDate).filter(Boolean).sort().at(-1)||'';
let vGroup=[],vAt=0,videoOpen=false;
const vDest=(v,s='')=>{
 const matching=v.refs.find(ref=>ref[0]===s);
 const c=v.cards.map(i=>D.cards[i]).find(c=>D.ix[c.readRoute||c.route]);
 const point=matching||v.refs[0];
 if(s&&matching)return jump(s,matching[1]);
 return c?jump(D.ix[c.readRoute||c.route],(c.readRoute||c.route).split('#')[1]):(point?jump(point[0],point[1]):'')
};
const vTitle=v=>v.cards.length?D.cards[v.cards[0]].title:v.title;
function galleryTile(v,slug=''){
 const target=vDest(v,slug);
 return `<div class="pictable">${vThumb(v)}<div class="vsource">${clean(v.channel)}${!slug&&vDate(v)?' · '+clean(vDate(v).slice(0,4)):''}</div><h3><button data-video="${v.id}">${clean(slug?v.title:vTitle(v))}</button></h3><div class="vidlink">${outside(watchLabel(v),v.url)}${target?`<a href="${target}">${slug?'文中位置':'相关章节'}</a>`:''}</div></div>`
}
function videoPanel(a){
 const keys=D.sections[a.slug]||[];if(a.p==='watch-picks')return;
 if(!keys.length)return;
 const article=$('.prose'),panel=document.createElement('details');
 panel.className='vstrip';
 panel.innerHTML=`<summary>本节视频（${keys.length}）</summary><div class="vgrid"></div>`;
 panel.addEventListener('toggle',()=>{
  if(panel.open&&!panel.querySelector('.pictable'))panel.querySelector('.vgrid').innerHTML=keys.map(k=>galleryTile(V[k],a.slug)).join('')
 });
 article.prepend(panel);
}
function videoPage(){
 document.title='视频目录 · A&J Archive';
 const list=Object.values(V).sort((a,b)=>vDate(b).localeCompare(vDate(a))||vTitle(a).localeCompare(vTitle(b),'zh-CN'));
 const options=(k,title,items)=>`<label class="select"><select aria-label="${title}" id="${k}"><option value="">${title}</option>${items.map(([id,t])=>`<option value="${id}" ${params.get(k)===id?'selected':''}>${t}</option>`).join('')}</select></label>`;
 m.innerHTML=`<div class="wrap" id="videoList">${headline('视频目录','Video index')}${libraryTabs("videos")}<div class="filters">${searchbar()}${options('p','全部人物',[['amy','Amy Acker'],['james','James Carpinello']])}${options('source','全部来源',[['cards','访谈库'],['chapters','正文补充'],['other','其他平台']])}<button id="clear" class="quiet">重置</button></div>
 <div class="tabs">${['Root','Angel','Live with Lil','上海','The Lost Boys','Rock of Ages'].map(s=>`<button data-q="${s}">${s}</button>`).join('')}</div>
 <div class="vcount" aria-live="polite"></div><div class="vgrid"></div><div class="pager"></div></div>`;
 function showList(){
 const q=norm($('#q').value),p=$('#p').value,sel=$('#source').value;
 const matches=list.filter(v=>(!p||v.people.some(n=>n.toLowerCase()===p))&&(!sel||sel==='cards'&&v.cards.length||sel==='chapters'&&!v.cards.length||sel==='other'&&v.platform!=='YouTube')&&(!q||norm([v.id,v.platform,v.title,ALT.videos[v.id]?.title,v.channel,...v.cards.map(i=>{const c=D.cards[i];return [c.title,ALT.cards[i].title,ALT.cards[i].state,ALT.cards[i].workName,c.state,c.category,c.workName,c.person].join(' ')}),...v.refs.map(r=>A[r[0]].title+' '+ALTART[r[0]].title)].join(' ')).includes(q)));
 const maxPage=Math.max(1,Math.ceil(matches.length/18)),pg=Math.max(1,Math.min(maxPage,Number(params.get('page'))||1));
 const page=matches.slice((pg-1)*18,pg*18);
 $('.vcount').textContent=matches.length+' 个视频 · 点击封面查看原图和来源';
 $('.vgrid').innerHTML=page.length?page.map(v=>galleryTile(v)).join(''):'<p class="empty">没有匹配的视频，试试重置筛选。</p>';
 $('.pager').innerHTML=maxPage>1?`<button id="prev" ${pg===1?'disabled':''}>上一页</button><span>${pg} / ${maxPage}</span><button id="next" ${pg===maxPage?'disabled':''}>下一页</button>`:'';
 if(maxPage>1)for(const [id,n]of [['prev',-1],['next',1]])$('#'+id).onclick=()=>{remember('page',pg+n);showList();window.scrollTo(0,0)}
 }
 for(const k of ['q','p','source'])$('#'+k).oninput=()=>{remember(k,$('#'+k).value);remember('page','');showList()};
 $('#clear').onclick=()=>{for(const k of ['q','p','source'])$('#'+k).value='';params=new URLSearchParams();remember('q','');showList()};
 showList()
}
function videoPopup(id,rid){
 const v=V[id];if(!v)return;
 const from=(rid!==undefined&&rid!==''&&v.cards.includes(Number(rid)))?D.cards[Number(rid)]:null;
 vAt=vGroup.indexOf(id);videoOpen=true;box.classList.add('videoDlg');
 const places=new Map();
 for(const i of v.cards){
  const c=D.cards[i],ref=c.readRoute||c.route,slug=D.ix[ref],a=A[slug];if(!a)continue;
  places.set(jump(slug,ref.split('#')[1]),c.person+' · '+(names[a.p]?'第 '+a.n+' 节':a.title));
 }
 for(const [slug,line] of v.refs){
  if([...places.keys()].some(h=>h.startsWith('#read/'+slug+'?')))continue;
  const a=A[slug];if(!a)continue;
  places.set(jump(slug,line),names[a.p]?person(a.p).split(' ')[0]+' · 第 '+a.n+' 节':a.title)
 }
 const extra=[...new Set(v.cards.map(i=>D.cards[i]).filter(c=>c.page!==v.url&&!c.oldMoved).map(c=>c.page))];
 const card=from||D.cards[v.cards[0]],repost=byReporter(v);
 box.innerHTML=`<div class="row ctrl"><div class="row">${vGroup.length>1?`<button data-vdir="-1">上一张</button><span class="dim">${vAt+1} / ${vGroup.length}</span><button data-vdir="1">下一张</button>`:'视频封面'}</div><button id="shut">关闭</button></div>
 <div class="view"><img src="${imageUrl(v.img)}" alt="${clean(v.title)}"></div><div class="caption"><h2 class="videoTitle" id="poptitle">${clean(v.title)}</h2><div class="videoCredit">${clean(v.channel)} · ${v.width} × ${v.height}</div>
 ${repost?'<p class="sourceNote">选用原记者重发版。原刊与重发视频分别保留。</p>':''}
 <div class="actions"><a class="videoGo" target="_blank" rel="noopener noreferrer" href="${clean(v.url)}">${watchLabel(v,card)}</a>${[...places].map(([h,t])=>`<a href="${h}" data-rel="1">${clean(t)}</a>`).join('')}${extra.map(h=>outside(extraLabel(h),h)).join('')}</div></div>`;
 if(!box.open)box.showModal();$('#shut').focus({preventScroll:true});box.scrollTop=0;
}
function shiftVideo(delta){videoPopup(vGroup[(vAt+delta+vGroup.length)%vGroup.length])}
document.addEventListener('click',ev=>{
 const t=ev.target.closest('[data-video]');if(t){
  vGroup=[...new Set(Array.from(m.querySelectorAll('[data-video]'),x=>x.dataset.video))];videoPopup(t.dataset.video,t.dataset.record);return
 }
 const b=ev.target.closest('[data-vdir]');if(b)shiftVideo(Number(b.dataset.vdir))
});
box.addEventListener('close',()=>{videoOpen=false;box.classList.remove('videoDlg')});

function hero(){
 const k=active,fn=person(k).split(' ');
 return `<div class="visual">${img(k,person(k))}</div><div class="cover"><div class="role">${role[k]}</div><h1 class="${k=='james'?'wide':''}">${fn[0]} <i>${fn[1]}</i></h1>
 <div class="works">${works[k].map(w=>`<a href="#read/${w[1]}">《${w[0]}》</a>`).join('')}</div>
 <div class="actions"><a class="primary" href="#people/${k}">人物档案</a><a class="quiet" href="#library?p=${k}">相关访谈</a></div>
 <div class="picker" aria-label="切换人物">${['amy','james'].map(x=>`<button data-choice="${x}" class="${k===x?'on':''}" aria-pressed="${k===x}">${img(x)}${person(x)}</button>`).join('')}</div></div>`
}
function tile(f,small=false){
 const image=`<figure>${img(f[3],f[0])}</figure>`;
 return `<a class="${small?'tile':'lead'}" href="${fHref(f)}">${image}<div>${EN&&f[4]===f[0]?'':info(f[4],'')}<h3>${clean(f[0])}</h3>${small?'<span>'+f[5]+'</span>':'<p>'+clean(f[7])+'</p>'}</div></a>`
}
const cap=(zh,en,label,href)=>`<div class="cap"><h2>${zh} <span class="en">${en}</span></h2><a class="quiet" href="#${href}">${label}</a></div>`;
function people(k){
 active=k;topic=params.get('t')||'全部章节';
 const list=D.art.filter(a=>a.p===k),tags=['全部章节',...new Set(list.map(a=>a.topic))];
 m.innerHTML=`<div class="wrap">${headline(person(k),'人物档案　/　Profiles',k)}
 <div class="filters"><div class="tabs">${Object.keys(names).map(n=>`<a class="${k===n?'on':''}" href="#people/${n}">${person(n)}</a>`).join('')}</div><a class="quiet" href="#library?p=${k}">相关访谈</a></div>
 <p class="deck intro">${clean(detail(k))}</p><div class="index"><aside>${tags.map(t=>`<button class="${topic===t?'on':''}" data-topic="${clean(t)}">${clean(t)}</button>`).join('')}</aside>
 <div><div class="query">${$('.tools a').innerHTML}<input type="search" id="term" placeholder="查找章节或正文" aria-label="查找章节或正文" value="${clean(params.get('q'))}"></div><div id="hits"></div></div></div></div>`;
 const filter=()=>{
 const needle=keys($('#term').value);
 let hits=list.filter(a=>(topic==='全部章节'||a.topic===topic)&&(!needle.length||matches(needle,norm(a.title+' '+a.html.replace(/<[^>]*>/g,'')+' '+ALTART[a.slug].title+' '+ALTART[a.slug].html.replace(/<[^>]*>/g,'')))));
 $('#hits').innerHTML='<div class="dim" style="margin-top:12px">'+hits.length+' 节</div>'+hits.map(a=>`<a href="${jump(a.slug)}" class="chapter"><span class="dim">第 ${a.n} 节</span><h3>${clean(a.title)}</h3><span class="dim">${clean(a.topic)}</span></a>`).join('')+(!hits.length?'<p class="empty">这个主题下没有相关章节。试试更短的词，或选择全部章节。</p>':'');
 };
 $('#term').oninput=()=>{remember('q',$('#term').value);filter()};filter()
}
function remember(key,value){value?params.set(key,value):params.delete(key);try{history.replaceState(null,'','#'+route+(params.size?'?'+params:''))}catch{};if(document.getElementById('language'))syncPosition()}

const searchbar=()=>`<label class="query">${$('.tools a').innerHTML}<input id="q" type="search" aria-label="搜索资料" placeholder="作品、角色、节目或关键词" value="${clean(params.get('q'))}"></label>`;
function focusLine(id,highlight=true){
 const el=document.getElementById(id);
 if(!el)return;
 for(const details of document.querySelectorAll('.evidence'))if(details.contains(el))details.open=true;
 document.querySelectorAll('.hit').forEach(x=>x.classList.remove('hit'));
 if(highlight&&el.textContent.trim())el.classList.add('hit');
 const figEl=el.closest('details')||el; (figEl.previousElementSibling?.classList.contains('print')?figEl.previousElementSibling:el).scrollIntoView({block:'start'})
}
function read(slug){
 const a=A[slug];if(!a)return home();
 if(names[a.p])active=a.p;
 const f=feats.find(f=>f[1]===slug),k=a.p;
 let siblings=D.art.filter(x=>x.p===k),before=siblings[a.n-2],after=siblings[a.n],title=a.title;
 if(!names[k]){const grp=groups.find(g=>g[1].includes(k))?.[1]||[],i=grp.indexOf(k);before=A[grp[i-1]+'-1'];after=A[grp[i+1]+'-1']}
 document.title=title+' · A&J Archive';
 m.innerHTML=`<div class="wrap paper"><div class="readtitle"><div class="row"><a class="quiet" href="${names[k]?'#people/'+k:'#journal'}">${person(k)}${names[k]?'　/　第 '+a.n+' 节':''}</a><div class="tools"><button aria-label="减小字号" data-size="-1">A−</button><button aria-label="增大字号" data-size="1">A+</button></div></div><h1 class="big">${clean(title)}</h1></div>
 <div class="read"><article class="prose">${D.covers[slug]?shot(D.covers[slug]):''}${a.html}<div class="pager">${before?`<a class="quiet" href="${jump(before.slug)}">上一节</a>`:''}<a href="${names[k]?'#people/'+k:'#journal'}">返回目录</a>${after?`<a class="quiet" href="${jump(after.slug)}">下一节</a>`:''}</div></article><aside class="side"></aside></div></div>`;
 insertShots(a);videoPanel(a);const local=[...document.querySelectorAll('.prose h2,.prose h3,.prose h4')].filter(t=>t.parentNode.id);
 const subs=local.map(x=>`<a href="${jump(slug,x.parentNode.id)}">${clean(x.textContent)}</a>`).join('');
 const rel=siblings.filter(x=>x!==a&&x.topic===a.topic).slice(0,4).map(x=>`<a href="${jump(x.slug)}">${clean(x.title)}</a>`).join('');
 $('.side').innerHTML=`<details ${innerWidth>740?'open':''}><summary>${local.length?'本页目录':'相关章节'}</summary>${subs}${rel&&subs?'<h3>相关章节</h3>':''}${rel}<h3>继续阅读</h3><a href="#contents">全部目录</a><a href="#journal">精选专题</a><a href="#library${names[k]?'?p='+k:''}">访谈库</a></details>`;
 const pos=params.get('at');
 if(a.p==='audio')$('.prose').insertAdjacentHTML('afterbegin','<div class="tabs"><a href="#records">浏览全部 396 份资料</a></div>');
 if(a.p==='watch-picks')$('.prose').insertAdjacentHTML('afterbegin','<div class="tabs"><a href="#videos">视频目录</a></div>');
 if(pos&&/^L[0-9]+$/.test(pos)&&pos!==a.head&&pos!=='L1')requestAnimationFrame(()=>focusLine(pos))
}

const H=D.home, M=D.memo, namesByPage={amy:'Amy Acker',james:'James Carpinello'};
const to=k=>'#'+D.routes[k], line=u=>D.ix[u]?jump(D.ix[u],u.split('#')[1]):'',txt=x=>clean(x.replace(/^#+\s*/,''));
const label=(k)=>M[k][0], detail=(k)=>M[k][1];
const groups=[
 ['人物档案',['amy','james']],['精选与导读',['feature-work','james-update','lil-deep','watch-picks','topics','guide']],
 ['访谈与现场',['asr-shanghai','asr-denver-paris','asr-panels','asr-loopback','asr-short','asr-redson','asr-update']],
 ['社交平台',['amy-ig','amy-x','james-ig','james-x']],['原帖与来源',['amy-ig-links','amy-x-links','james-ig-links','james-x-links','audio']],
 ['按作品与时间查找',['interviews','interviews-poi','interviews-angel','interviews-other','timeline','james-interviews','james-timeline']],
 ['资料索引',['library','captions','search','home','documents']]
];
const linkBlock=k=>`<a class="listing" href="${to(k)}"><h3>${clean(label(k))}</h3><p>${clean(detail(k))}</p></a>`;
const groupRows=(n)=>`<section class="block">${cap(groups[n][0],'','全部目录','contents')}<div class="lists">${groups[n][1].map(linkBlock).join('')}</div></section>`;
const intro=k=>`<p class="deck intro">${clean(D.intros[k][2])}</p>`;
function directory(){
 document.title='全部目录 · A&J Archive';
 m.innerHTML=`<div class="wrap">${headline('全部目录','Contents')}${intro('documents')}${groups.map(([t,items])=>`<section class="block"><div class="cap"><h2>${t}</h2><span class="en">${items.length}</span></div><div class="lists">${items.map(linkBlock).join('')}</div></section>`).join('')}</div>`
}
function home(){
 const recent=D.cards.filter(x=>!x.extra&&x.publicationDate).sort((a,b)=>b.publicationDate.localeCompare(a.publicationDate)).slice(0,4);
 const entry=(n,url)=>`<a class="listing" href="${url}"><span class="en">${n===3?'Amy Acker':'James Carpinello'}</span><h3>${txt(H[n][1])}</h3><p>${clean(H[n][2])}</p></a>`;
 m.innerHTML=`<section class="hero">${hero()}</section><div class="wrap">
 <div class="foreword"><p>${clean(H[1][2])}</p><a class="quiet" href="#contents">全部目录 ↗</a></div>
 <section class="block featured">${cap('精选专题','Features','全部专题','journal')}<div class="press">${tile(feats[0])}<div class="stack">${[1,2,3].map(i=>tile(feats[i],true)).join('')}</div></div></section>
 <section class="block">${cap('近况','On record','时间线','time')}<div class="lists">${entry(3,line('/amy/#L6519'))}${entry(7,line('/james/#L2520'))}</div></section>
 ${viewing()}<section class="block">${cap('近期访谈','Interviews','浏览访谈库','library')}${recent.map(x=>card(x,false)).join('')}</section>
 <section class="block">${cap('从作品读起','By work','作品分类','library?p=amy')}<div class="lists thirds">${['poi','angel','other'].map((v,i)=>`<a class="listing" href="#library?p=amy&work=${v}"><h3>${txt(H[8][5+7*i])}</h3><p>${clean(H[8][6+7*i])}</p></a>`).join('')}</div></section></div>`
}
function journal(){
 const group=params.get('type')||'全部',all=group==='全部';
 document.title='专题 · A&J Archive';
 m.innerHTML=`<div class="wrap">${headline('专题','Features')}<div class="tabs">${['全部','人物','合作','作品','舞台','访谈','现场','社媒'].map(t=>`<a href="#journal?type=${encodeURIComponent(t)}" class="${group===t?'on':''}">${showCategory(t,'journal')}</a>`).join('')}<a href="#contents">全部目录 ↗</a></div>
 <section class="gallery">${feats.filter(f=>all||f[6]===group).map(f=>tile(f)).join('')}</section>
 ${all||group==='人物'||group==='访谈'?groupRows(1):''}${all||group==='现场'||group==='访谈'?groupRows(2):''}${all||group==='社媒'?groupRows(3)+groupRows(4):''}</div>`
}
const selectBox=(k,title,items)=>`<label class="select"><select aria-label="${title}" id="${k}"><option value="">${title}</option>${items.map(([id,t])=>`<option value="${clean(id)}" ${params.get(k)===id?'selected':''}>${clean(t)}</option>`).join('')}</select></label>`;
const pickWho=()=>selectBox('p','全部人物',[['amy','Amy Acker'],['james','James Carpinello']]);
const libraryTabs=(which)=>`<div class="tabs primaryTabs">${[['library','访谈记录'],['records','访谈与音频资料库'],['videos','视频目录'],['captions','字幕与说话人']].map(([k,t])=>`<a class="${which===k?'on':''}" href="#${k}">${k==='videos'?filmicon:''}${t}</a>`).join('')}</div>`;
const keys=s=>s.split(/\s+/).map(norm).filter(Boolean), matches=(q,t)=>q.every(a=>t.includes(a));
const metaText=x=>[x.title,ALT.cards[x.rid].title,ALT.cards[x.rid].state,ALT.cards[x.rid].workName,ALT.cards[x.rid].dateText,...Object.values(ALT.cards[x.rid].fields),ALT.videos[x.vk]?.title,x.person,x.workName,x.state,x.category,x.vk,x.page,x.key,x.dateText,...Object.values(x.fields),V[x.vk]?.channel,V[x.vk]?.title].join(' ');
function bindFilters(fn){
 const bind=[...m.querySelectorAll('.filters input,.filters select,#withVid')];
 bind.forEach(i=>i.oninput=()=>{remember(i.id==='withVid'?'video':i.id,i.type==='checkbox'?(i.checked?'1':''):i.value);remember('page','');fn()});
 $('#clear').onclick=()=>{params=new URLSearchParams();remember('q','');render()};
 fn()
}
function paginate(results,fn,size=12){
 const pages=Math.max(1,Math.ceil(results.length/size)),pg=Math.max(1,Math.min(pages,parseInt(params.get('page'),10)||1));
 $('#hits').innerHTML=results.length?results.slice((pg-1)*size,pg*size).map(x=>fn(x)).join(''):'<p class="empty">没有匹配的记录，试试更短的词或重置筛选。</p>';
 const pager=$('.pager');pager.innerHTML=pages>1?`<button id="prev" ${pg===1?'disabled':''}>上一页</button><span>${pg} / ${pages}</span><button id="next" ${pg===pages?'disabled':''}>下一页</button>`:'';
 if(pages>1)for(const [k,d]of [['prev',-1],['next',1]])$('#'+k).onclick=()=>{remember('page',pg+d);paginate(results,fn,size);$('#counts').scrollIntoView()}
}
const outputArea='<div id="counts" class="dim" aria-live="polite"></div><div id="hits"></div><div class="pager"></div>';
const shortcuts=()=>`<div class="tabs">${['Root','疑犯追踪','Angel','Live with Lil','大提琴','The Lost Boys','Outside'].map(t=>`<button data-q="${t}">${t}</button>`).join('')}</div>`;
const targetOf=x=>line(x.readRoute||x.route);
function card(x,time=false,rec=false){
 const v=V[x.vk],dest=targetOf(x),d=rec?x.recDate:time?(x.timelineDate||x.publicationDate):x.publicationDate;
 const tag=rec?'资料库日期':time&&x.interviewDate&&x.interviewDate===d?'采访或活动日':'发布日';
 const head=info(x.person+(x.extra?' · 相关资料':''),x.workName||({poi:'疑犯追踪',angel:'Angel'})[x.category]||'');
 const pic=v?vThumb(v,x.rid):D.byurl[x.page]?'<div class="miniature">'+fig(D.byurl[x.page])+'</div>':'';
 return `<article class="result ${v?'rVideo':''}"><div>${pic||`<div class="date">${clean(d||'日期待定')}</div><span class="dim">${d?tag:''}</span>`}</div><div>
 ${pic?info(x.person+(x.extra?' · 相关资料':''),d?tag+' '+d:'日期待定'):head}
 <h3><a href="#item/${x.rid}">${clean(x.title)}</a></h3><p>${clean(rec&&x.fields['资料库导读']||x.state)}</p>
 ${v?`<div class="vsource">${vSource(v,x)} · ${clean(v.channel)}</div>`:''}</div>
 <div class="links"><a href="#item/${x.rid}">查看详情</a>${dest?`<a href="${dest}">文中位置</a>`:''}${outside(v?(watchLabel(v,x)):'原始来源',v?.url||x.page)}</div></article>`
}
function library(time=false,rec=false){
 const day=time?'timelineDate':rec?'recDate':'publicationDate';
 const data=D.cards.filter(x=>rec?x.record:!x.extra);
 const years=[...new Set(data.map(c=>(c[day]||'').slice(0,4)).filter(x=>/^\d{4}$/.test(x)))].sort().reverse();
 const work=[['poi','疑犯追踪'],['angel','Angel'],['other','Amy · 其他作品与职业'],...[...new Set(D.cards.filter(x=>x.person==='James'&&x.workName).map(x=>x.workName))].map(n=>[n,'James · '+n])];
 const heading=time?'时间线':rec?'访谈与音频资料库':'访谈库';
 document.title=heading+' · A&J Archive';
 m.innerHTML=`<div class="wrap">${headline(heading,time?'Timeline':rec?'Recorded sources':'Interviews')}
 ${time?'':libraryTabs(route)}<div class="filters">${searchbar()}${pickWho()}${selectBox('year',rec||time?'全部年份':'发布年份',years.map(y=>[y,y]))}${selectBox('work','全部作品',work)}<button id="clear" class="quiet">重置</button></div>
 ${shortcuts()}<div id="blurb"></div><div class="vmenu"><label class="vopt"><input id="withVid" type="checkbox" ${params.get('video')==='1'?'checked':''}>只看有封面的记录</label><a class="quiet" href="${rec?'#read/audio-1':time?'#library':'#records'}">${rec?'音频来源索引':time?'浏览访谈库':'含补充资料的 396 份来源'}</a></div>${outputArea}</div>`;
 bindFilters(()=>{
 const who=$('#p').value,yr=$('#year').value,w=$('#work').value,q=keys($('#q').value);
 const results=data.filter(x=>(!$('#withVid').checked||!!x.vk)&&(!who||x.person.toLowerCase()===who)&&(!yr||x[day].startsWith(yr))&&(!w||(x.person==='James'?x.workName===w:x.category===w))&&(!q.length||matches(q,norm(metaText(x))))).sort((a,b)=>(b[day]||'').localeCompare(a[day]||''));
 const sub=rec?'library':time?(who==='james'?'james-timeline':'timeline'):who==='james'?'james-interviews':['angel','poi','other'].includes(w)?'interviews-'+w:who==='amy'?'interviews':'';
 $('#blurb').innerHTML=sub?intro(sub):'';
 $('#counts').textContent=results.length+(rec?' 份资料':' 条访谈记录')+'　·　'+results.filter(x=>x.vk).length+' 条有视频封面';
 paginate(results,x=>card(x,time,rec))
 })
}
function item(n){
 const x=D.cards[n];if(!x||!Number.isInteger(x.rid))return library();
 const v=V[x.vk],dest=targetOf(x),codes=[...new Set([...(x.fields['归属索引']||'').split('、').filter(Boolean),...(extraCaptionIds.get(x.rid)||[])])];
 document.title=x.title+' · A&J Archive';
 m.innerHTML=`<div class="wrap credits item"><div class="row"><a class="quiet" href="#${x.extra?'records':'library?p='+x.person.toLowerCase()}">← ${x.extra?'访谈与音频资料库':x.person+' 访谈'}</a><a href="#time?p=${x.person.toLowerCase()}">时间线</a></div>
 <h1 class="big">${clean(x.title)}</h1><div class="meta">${clean(x.dateText||x.fields['类型'])}</div>
 ${v?`<div class="still">${vThumb(v,x.rid)}<div class="dim">${vSource(v,x)} · ${clean(v.channel)}</div></div>`:''}
 <p class="leadCopy">${clean(x.state)}</p><div class="tabs linksOut">${dest?`<a class="quiet" href="${dest}">文中位置</a>`:''}
 ${v?outside(watchLabel(v,x),v.url):''}${!v||(!x.oldMoved&&v.url!==x.page)?outside(v?extraLabel(x.page):'原始来源',x.page):''}${x.more?outside('资料库来源',x.more):''}</div>
 <dl>${Object.entries(x.fields).filter(([k])=>k!=='归属索引').map(([k,t])=>`<dt>${k}</dt><dd>${clean(t)}</dd>`).join('')}</dl>
 ${codes.length?`<h2>字幕与说话人</h2><div class="tabs">${codes.map((c,i)=>`<a href="#captions?id=${encodeURIComponent(c)}">查看时间码${codes.length>1?' · 版本 '+(i+1):''}</a>`).join('')}</div>`:''}
 ${!dest?'<p class="dim">这条记录没有另设专文，详见上方原始来源。</p>':''}</div>`
}


let lineIndex;
function getPairedIndex(slug){
 const template=document.createElement('template');template.innerHTML=ALTART[slug].html;
 const idx=new Map();
 for(const e of template.content.querySelectorAll('[id]')){
  if(e.querySelector('tr[id]'))continue;
  let text=e.textContent;
  if(e.querySelector('li[id]'))text=e.querySelector('li')?.textContent||text;
  idx.set(e.id,norm(text))
 }
 return idx
}
function makeIndex(){
 if(lineIndex)return lineIndex;
 lineIndex=[];
 for(const a of D.art){
  const template=document.createElement('template');
  template.innerHTML=a.html;
  const texts=[],paired=getPairedIndex(a.slug);
  for(const el of template.content.querySelectorAll('[id]')){
   if(el.querySelector('tr[id]'))continue;
   const pieces=[...el.childNodes].filter(n=>!n.id).map(n=>n.textContent);
   let text=pieces.join(' ').replace(/\s+/g,' ').trim();
   if(el.querySelector('li[id]'))text=el.querySelector('li')?.textContent||text;
   if(!text)continue;
   texts.push([el.id,text,norm(text)+' '+(paired.get(el.id)||'')])
  }
  const who=a.p.startsWith('james')?'james':a.p==='audio'||a.p==='topics'?'': 'amy';
  const title=norm([a.title,a.topic,ALTART[a.slug].title,ALTART[a.slug].topic,person(who)].join(' '));
  lineIndex.push({a,who,texts,title,all:title+texts.map(t=>t[2]).join(' ')})
 }
 return lineIndex
}
function find(){
 document.title='站内搜索 · A&J Archive';
 m.innerHTML=`<div class="wrap">${headline('站内搜索','Search')}${intro('search')}
 <div class="filters">${searchbar()}${pickWho()}${selectBox('scope','全部内容',[['text','正文和专题'],['profiles','人物主线'],['cards','访谈和资料'],['index','来源索引']])}<button id="clear" class="quiet">重置</button></div>
 ${shortcuts()}${outputArea}</div>`;
 function paint(){
 const query=$('#q').value.trim(),q=keys(query),p=$('#p').value,scope=$('#scope').value;
 if(!q.length){$('#counts').textContent='';$('#hits').innerHTML=`<div class="lists">${['amy','james','watch-picks','feature-work','lil-deep','james-update'].map(linkBlock).join('')}</div>`;$('.pager').innerHTML='';return}
 const result=[],isIdx=k=>k.endsWith('-links')||k==='audio'||k==='topics';
 if(scope!=='cards')for(const r of makeIndex()){
  const a=r.a;
  if((p&&r.who&&p!==r.who)||(scope==='profiles'&&!names[a.p])||(scope==='index'&&!isIdx(a.p))||(scope==='text'&&isIdx(a.p))||!matches(q,r.all))continue;
  let best=null,rank=-1;
  for(const row of r.texts){
   const score=q.filter(t=>row[2].includes(t)).length;
   if(score>rank){best=row;rank=score}
   if(score===q.length)break
  }
  const text=best?.[1]||'',idx=Math.max(0,...query.split(/\s+/).map(q=>text.toLowerCase().indexOf(q.toLowerCase())).filter(z=>z>=0).slice(0,1)),start=Math.max(0,idx-42);
  const excerpt=(start?'…':'')+text.slice(start,start+155)+(text.length>start+155?'…':'');
  result.push({score:(matches(q,r.title)?20:0)+rank-(isIdx(a.p)?2:0),href:jump(a.slug,rank>0?best[0]:''),label:names[a.p]?person(a.p)+' · 第 '+a.n+' 节':isIdx(a.p)?'来源索引':'专题',title:a.title,excerpt});
 }
 const count=result.length;
 if(!scope||scope==='cards')for(const x of D.cards){
  if(p&&x.person.toLowerCase()!==p||!matches(q,norm(metaText(x))))continue;
  result.push({score:matches(q,norm(x.title+' '+ALT.cards[x.rid].title))?15:q.length-0.5,href:'#item/'+x.rid,label:x.person+' · '+(x.extra?'相关资料':'访谈')+'　'+(x.publicationDate||''),title:x.title,excerpt:x.state});
 }
 if(!scope)for(const [k,v]of Object.entries(M)){
  if(!D.intros[k]&&k!=='home'||p&&k.startsWith(p==='james'?'amy':'james'))continue;
  if(matches(q,norm([...v,...(D.intros[k]||[]),...(ALT.memo[k]||[]),...(ALT.intros[k]||[])].join(' '))))result.push({href:to(k),title:v[0],label:'栏目',excerpt:v[1],score:0})
 }
 result.sort((a,b)=>b.score-a.score);
 $('#counts').textContent=result.length+' 个结果　·　'+count+' 个正文与索引页面';
 paginate(result,r=>`<a class="match" href="${r.href}"><span class="dim">${clean(r.label)}</span><h3>${clean(r.title)}</h3><p>${clean(r.excerpt)}</p></a>`)
 }
 bindFilters(paint);if(!params.has('q'))$('#q').focus({preventScroll:true})
}
const statuses={human:'人工确认 · Amy',likely:'较有依据',possible:'仅可能',mixed:'混合片段',pending:'待核'};
function timecode(t){
 const n=Math.floor(t),hh=Math.floor(n/3600),pad=m=>String(m).padStart(2,'0');
 return (hh?hh+':':'')+pad(Math.floor(n%3600/60))+':'+pad(n%60)
}
function capEntry(c){
 const x=D.cards[c.rid],target=x&&targetOf(x)||line(c.route),url=c.url||x?.page,s=($('#state')?.value||'');
 const slots=c.slots.filter(t=>!s||s===t[0]);const spanCount=slots.reduce((n,t)=>n+t[1].length,0);
 const clock=([a,b])=>{
  const span=timecode(a)+'–'+timecode(b);
  if(url&&/^https?:\/\/(?:(?:www\.|m\.)?youtube\.com\/watch|youtu\.be\/)/.test(url)){
   const u=new URL(url);u.searchParams.set('t',Math.floor(a)+'s');return outside(span,u.href)
  }
  return span
 };
 return `<article class="cueBlock"><div class="dim">${c.kind==='caption'?'字幕':'语音转写'}　·　${spanCount} 个时间段${c.version?' · '+clean(c.version):''}</div><h3>${clean(c.name)}</h3>
 <div class="tabs">${url?outside('原始来源',url):''}${target?`<a href="${target}">文中位置</a>`:''}${x?`<a href="#item/${x.rid}">查看卡片</a>`:''}</div>
 ${slots.length?`<details ${params.has('id')||s?'open':''}><summary>时间码与归属</summary><div class="cueTime">${slots.map(([stat,spans,id])=>`<div><span class="dim">${statuses[stat]}</span><span>${spans.map(clock).join('　')}${['CTX0168','CTX0169'].includes(id)?' · 说话人未确认':''}</span></div>`).join('')}</div></details>`:'<span class="dim">未列出可定位的发言片段。</span>'}</article>`
}
function captions(){
 document.title='字幕与说话人 · A&J Archive';
 m.innerHTML=`<div class="wrap">${headline('字幕与说话人','Captions') }${libraryTabs(route)}${intro('captions')}
 <div class="filters">${searchbar()}${pickWho()}${selectBox('state','全部状态',Object.entries(statuses))}<button id="clear" class="quiet">重置</button></div>
 <p class="dim intro">人物筛选按关联资料归类。只有“人工确认”标明已核实的说话人。其余时间段供回听定位，多人谈话中可能夹有其他人的回答。</p>${outputArea}</div>`;
 bindFilters(()=>{
 const p=$('#p').value,s=$('#state').value,q=keys($('#q').value),id=params.get('id');
 const results=D.cap.filter(c=>(!id||c.id===id)&&(!p||c.person.toLowerCase()===p)&&(!s||c.slots.some(t=>t[0]===s))&&(!q.length||matches(q,norm([c.name,altCaptionIndex.get(c.id)?.name,ALT.cards[c.rid]?.workName,ALT.cards[c.rid]?.title,D.cards[c.rid]?.title,c.url,c.id,c.slots.map(t=>t[2]).join(' '),D.cards[c.rid]?.workName].join(' ')))));
 $('#counts').innerHTML=results.length+' 份来源'+(id?'　<a class="quiet" href="#captions">返回全部来源</a>':'');
 paginate(results,capEntry,12)
 })
}
function notes(){
 document.title='来源说明 · A&J Archive';
 m.innerHTML=`<div class="wrap credits"><h1 class="big">来源与待核事项</h1><p>可从这里查看访谈出处，以及仍需对照原声的片段。</p><h2>现场访谈</h2><p>上海场的现场口译和英文原答分别保留。两段 MTV 群访中，02:42–03:31 和 00:55–01:41 的说话人仍待确认。</p><div class="tabs"><a href="#read/amy-74">MTV 采访</a><a href="#read/asr-shanghai-1">上海场</a><a href="#captions?state=pending">待核片段</a></div>
 <h2>James 的舞台访谈</h2><p>Playbill 节目的部分录制日期由节目内的倒计时推算，多人交谈中的说话人仍有待核实。</p><div class="tabs"><a href="#read/james-update-1">舞台与幕后</a><a href="#captions?p=james">发言时间码</a><a href="#library?p=james&q=Playbill">Playbill 访谈</a></div>
 <h2>相关资料</h2>${D.cards.filter(x=>x.route.startsWith('/progress/')).map(x=>card(x)).join('')}</div>`
}


function credits(){
 document.title='关于本站 · A&J Archive';
 m.innerHTML=`<div class="wrap credits"><div class="en">A&J Archive</div><h1 class="big">关于本站</h1>
 <p>${clean(H[1][2])}</p><p>${clean(H[13][0])}。内容涉及作品剧情。部分资料依据公开字幕与自动转录整理，录制日与刊发日分别注明。</p>
 <div class="tabs"><a href="#contents">全部目录</a><a href="#notes">来源与待核事项</a><a href="#captions">字幕与说话人</a></div>
 <h2>查找资料</h2><p>按 Ctrl / ⌘ + K 搜索正文、专题和卡片。访谈库按人物收录 493 条记录，其中 390 条也收入音频与访谈资料库。资料库另有 6 条相关来源，含短片、致谢和合作方访问。</p>
 <h2>图片与视频</h2><p><a href="#photos">影像目录</a>和<a href="#videos">视频目录</a>保留图片出处、上传频道和对应章节。首页两张人物照的来源见下方。点击图片或封面即可查看署名及原始出处。</p>
 <div class="lists">${Object.entries(D.refs).map(([k,v])=>`<div>${img(k,person(k))}${outside(person(k),v)}</div>`).join('')}</div>
 <h2>版式参考</h2><p>${outside('Spurgeon · StyleShout','https://styleshout.com/free-templates/spurgeon/')}　${outside('The Borough Journal','https://freecsstemplates.com/templates/borough/')}　${outside('Quiet Pages','https://github.com/xocothemes/quietpages')}</p></div>`
}
function render(){
 let hash=location.hash.slice(1);
 const initial=document.documentElement.dataset.page||'home';
 if(!hash){
  hash=D.routes[initial]||'home';
  const q=new URLSearchParams(location.search).get('q');
  if(q&&['search','captions','interviews','james-interviews','interviews-poi','interviews-other','interviews-angel','library','timeline','james-timeline'].includes(initial))hash+=(hash.includes('?')?'&':'?')+new URLSearchParams({q}).toString();
 }
 if(/^L\d+$/.test(hash))hash=line('/'+initial+'/#'+hash).slice(1)||D.routes[initial]||'home';
 if(hash.startsWith('caption--'))hash='captions?id='+encodeURIComponent(hash.slice(9));
 if(hash.startsWith('/'))hash=line(hash).slice(1)||D.routes[hash.replaceAll('/','')]||'home';
 const [path,s='']=hash.split('?');route=path;params=new URLSearchParams(s);
 if(params.has('parallel')){parallel=params.get('parallel')==='1';try{sessionStorage.setItem(comparisonFlag,parallel?'yes':'no')}catch{}}
 if(params.get('profile')==='james')active='james';
 const [key,v]=path.split('/');window.scrollTo(0,0);document.title='Amy Acker & James Carpinello · A&J Archive';
 const selected=['videos','records','item','captions'].includes(key)?'library':key==='read'?(names[A[v]?.p]?'people':'journal'):key;
 document.querySelectorAll('nav a').forEach(a=>a.classList.toggle('on',a.hash==='#'+selected));
 if(box.open)box.close();
 if(key==='videos')videoPage();else if(key==='photos')photos();else if(key==='people')people(Object.hasOwn(names,v)?v:active);
 else if(key==='read'&&Object.hasOwn(A,v))read(v);else if(key==='journal')journal();else if(key==='contents')directory();
 else if(['library','records','time'].includes(key))library(key==='time',key==='records');else if(key==='find')find();
 else if(key==='item')item(v);else if(key==='credits')credits();else if(key==='captions')captions();else if(key==='notes')notes();else home();
 enhancePage(key,v);const h=m.querySelector('h1');if(h&&key!=='home')document.title=h.textContent+' · A&J Archive';if(!location.hash&&document.querySelector('meta[property="og:title"]'))document.title=document.querySelector('meta[property="og:title"]').content
}

document.addEventListener('click',e=>{
 const b=e.target.closest('button'),a=e.target.closest('a');
 if(b?.dataset.choice){active=b.dataset.choice;$('.hero').innerHTML=hero();syncPosition()}
 if(b?.dataset.q){$('#q').value=b.dataset.q;$('#q').dispatchEvent(new Event('input'))}
 if(b?.dataset.topic){remember('t',b.dataset.topic);people(active);window.scrollTo(0,0)}
 if(b?.dataset.size){size=Math.min(1.55,Math.max(1,size+Number(b.dataset.size)*.1));document.documentElement.style.setProperty('--fs',size+'rem')}
 if(a&&a.id!=='language'&&a.hash&&a.href===location.href&&!a.target){e.preventDefault();if(params.get('at'))focusLine(params.get('at'));else window.scrollTo(0,0)}
});
try{document.documentElement.classList.toggle('night',localStorage.getItem('aj-theme')==='night')}catch{}
$('#theme').onclick=()=>{const night=document.documentElement.classList.toggle('night');try{localStorage.setItem('aj-theme',night?'night':'light')}catch{}};
document.addEventListener('keydown',e=>{if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==='k'){e.preventDefault();if(box.open)box.close();if(route==='find')$('#q').focus();else location.hash='find'}});
if('scrollRestoration' in history)history.scrollRestoration='manual';

const langToggle=document.getElementById('language');
langToggle.addEventListener('pointerenter',syncPosition);
langToggle.addEventListener('focus',syncPosition);
langToggle.addEventListener('click',syncPosition);
for(const link of document.querySelectorAll('header a[data-route]'))link.setAttribute('href',link.dataset.route);
addEventListener('hashchange',render);render()


})();
}