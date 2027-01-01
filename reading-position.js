// Resolve a language switch to a visible text line, not the surrounding index.
function readingLine(){
 const prose=document.querySelector('main .prose');
 if(!prose)return null;
 const top=document.querySelector('header').getBoundingClientRect().bottom+4;
 const hit=prose.querySelector('.hit[id]');
 const visible=(el,lo,hi)=>{
  const r=el.getBoundingClientRect();
  return r.height>0&&r.bottom>lo&&r.top<hi
 };
 function nearest(nodes,lo,hi,aim){
  let best=null,distance=Infinity;
  for(const n of nodes){
   if(!/^L\d+$/.test(n.id))continue;
   const r=n.getBoundingClientRect();
   if(!r.height||r.bottom<=lo||r.top>=hi)continue;
   if(n===hit)return n;
   const gap=Math.max(0,r.top-aim,aim-r.bottom);
   if(gap<distance){best=n;distance=gap}
  }
  return best
 }
 // Rows outside an overflow box can have coordinates inside the viewport.
 // Clip to both scrollports and exclude the sticky column headings.
 for(const box of prose.querySelectorAll('.scroll')){
  const rect=box.getBoundingClientRect();
  if(rect.bottom<=top||rect.top>=innerHeight||(!box.scrollTop&&scrollY<=125))continue;
  const head=box.querySelector('thead')?.getBoundingClientRect();
  const lo=Math.max(top,rect.top,head?.bottom||0),hi=Math.min(innerHeight,rect.bottom);
  if(hi<=lo)continue;
  const row=nearest(box.querySelectorAll('tr[id]'),lo,hi,lo+(hi-lo)*0.45);
  if(row&&(box.scrollTop||rect.top<innerHeight/2||row===hit))return row
 }
 if(hit&&!hit.closest('.scroll')&&!hit.querySelector('li[id]')&&visible(hit,top,innerHeight))return hit;
 if(scrollY<=125)return null;
 for(const el of prose.querySelectorAll('div[id]')){
  if(!/^L\d+$/.test(el.id)||!visible(el,top,innerHeight)||el.matches('.scroll'))continue;
  const entries=el.querySelectorAll('li[id]');
  if(entries.length){
   const item=nearest(entries,top,innerHeight,innerHeight*0.25);
   if(item)return item
  }
  return el
 }
 return null
}
