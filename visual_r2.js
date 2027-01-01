
// Preserve one set of header links, including their original routing attributes.
(()=>{
 const toggle=document.getElementById('menu-toggle'),nav=document.getElementById('site-nav');
 if(!toggle||!nav)return;
 const bar=toggle.closest('header'),tools=bar.querySelector('.tools'),mobile=matchMedia('(max-width: 920px)');
 const open=()=>toggle.getAttribute('aria-expanded')==='true';
 function setOpen(value){
  toggle.setAttribute('aria-expanded',String(value));
  toggle.setAttribute('aria-label',value?ui('关闭菜单','Close menu'):ui('打开菜单','Open menu'));
 }
 function layout(){
  const focus=document.activeElement;
  setOpen(false);
  // Keep the visual order and Tab order identical at both sizes.
  if(mobile.matches)toggle.before(tools);
  else nav.after(tools);
  if(mobile.matches&&nav.contains(focus))toggle.focus({preventScroll:true});
  else if(!mobile.matches&&focus===toggle)nav.querySelector('a.on,a')?.focus({preventScroll:true});
  else if(tools.contains(focus))focus.focus({preventScroll:true})
 }
 toggle.addEventListener('click',()=>setOpen(!open()));
 toggle.addEventListener('keydown',e=>{
  if(e.key==='ArrowDown'||e.key==='ArrowUp'){
   e.preventDefault();setOpen(true);
   (e.key==='ArrowUp'?nav.lastElementChild:nav.firstElementChild).focus()
  }
 });
 document.addEventListener('keydown',e=>{
  if(!open())return;
  if(e.key==='Escape'){
   e.preventDefault();setOpen(false);toggle.focus({preventScroll:true})
  }else if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==='k')setOpen(false)
 });
 function outside(e){
  if(open()&&!nav.contains(e.target)&&!toggle.contains(e.target))setOpen(false)
 }
 document.addEventListener('pointerdown',outside);
 document.addEventListener('focusin',outside);
 document.addEventListener('click',e=>{
  outside(e);
  if(open()&&nav.contains(e.target)&&e.target.closest('a')){
   setOpen(false);
   if(e.defaultPrevented){
    m.tabIndex=-1;m.focus({preventScroll:true})
   }
  }
  // The reader replaces the whole chapter list on topic changes.
  if(e.target.closest('button[data-topic]')){
   const current=m.querySelector('.index button.on');
   current?.focus({preventScroll:true});
   current?.scrollIntoView({block:'nearest'})
  }
 });
 addEventListener('popstate',()=>setOpen(false));
 addEventListener('hashchange',()=>setOpen(false));
 mobile.addEventListener('change',layout);
 toggle.hidden=false;
 bar.classList.add('menu-ready');
 layout();

 // A native fragment works without scripts. In the reader, keep the URL and 
 // history intact because fragments also carry legacy archive routes.
 const back=document.querySelector('.archive-footer .to-top');
 if(back){
  const button=document.createElement('button');
  button.type='button';button.className=back.className;
  button.append(...back.childNodes);
  button.addEventListener('click',()=>{
   setOpen(false);window.scrollTo(0,0);bar.querySelector('.brand').focus({preventScroll:true})
  });
  back.replaceWith(button)
 }
 const state=new MutationObserver(()=>{
  for(const a of nav.querySelectorAll('a')){
   if(a.classList.contains('on'))a.setAttribute('aria-current','true');
   else a.removeAttribute('aria-current')
  }
  const topics=m.querySelector('.index aside');
  if(!topics)return;
  topics.setAttribute('aria-label',ui('按主题筛选章节','Filter sections by topic'));
  for(const b of topics.querySelectorAll('button[data-topic]'))b.setAttribute('aria-pressed',String(b.classList.contains('on')))
 });
 state.observe(nav,{subtree:true,attributes:true,attributeFilter:['class']});
 state.observe(m,{childList:true});
})();
