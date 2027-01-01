"""Apply the same search semantics to both bundled readers."""

# Keep an unsearchable separator between fields, languages, paragraphs and cells.
# Spaces bound English words. Han text stays searchable by substring.
_SEARCH = r"""
const searchBreak='\x1f';
function fold(s,aliases=true){
 let text=String(s??'').normalize('NFKC').toLowerCase()
  .replace(/\b(?:p\.o\.i|poi|personofinterest)\b/g,'person of interest')
  .replace(/\bs\.h\.i\.e\.l\.d\b/g,'shield')
  .replace(/\bthegifted\b/g,'the gifted').replace(/\bagentsofshield\b/g,'agents of shield')
  .replace(/\bmuchadoaboutnothing\b/g,'much ado about nothing')
 if(aliases)text=text.replaceAll('疑犯追踪',' person of interest ').replaceAll('天赋异禀',' the gifted ')
  .replaceAll('神盾局特工',' agents of shield ').replaceAll('无事生非',' much ado about nothing ')
  .replaceAll('大提琴',' cello ').replaceAll('上海',' shanghai ')
 return text.replace(/\p{Script=Han}+/gu,' $& ').replaceAll(searchBreak,' '+searchBreak+' ')
  .replace(/[^\p{L}\p{M}\p{N}\x1f]+/gu,' ').trim()
}
function norm(s){
 const canonical=fold(s);
 // Keep the original Han text searchable without joining fields or aliases.
 if(!/疑犯追踪|天赋异禀|神盾局特工|无事生非|大提琴|上海/.test(s))return ' '+canonical+' ';
 return ' '+canonical+' '+searchBreak+' '+fold(s,false)+' '
}
function sectionOwner(key){
 const target=D.routes[key]||'';
 const person=new URLSearchParams(target.split('?')[1]||'').get('p');
 if(person)return person;
 if(/^(amy|james)(-|$)/.test(key))return key.split('-')[0];
 if(target.startsWith('read/')&&!['topics','audio'].includes(key))return 'amy';
 return ''
}
function rowOwner(el){
 // A shared table links to the corresponding card. The topic lists link
 // to individual chapters. Do not inherit links from nested list items.
 const link=el.querySelector('a[href^="#item/"],a[href^="/item/"],a[href^="/en/item/"]');
 const id=link?.getAttribute('href').match(/item\/(\d+)/)?.[1];
 if(id!=null&&D.cards[id])return D.cards[id].person.toLowerCase();
 for(const a of el.querySelectorAll('a[href]')){
  if(a.closest('[id]')!==el)continue;
  const match=a.getAttribute('href').match(/^(?:#(?:read|people)\/|\/(?:en\/)?)(amy|james)(?:-|\/|$)/);
  if(match)return match[1]
 }
 return ''
}
const matches=(q,t)=>q.every(word=>t.includes(word));

// Only known multi-word titles are phrases. Independent words still use AND.
const phrases=new Set();
function addTitle(s){
 const title=fold(s);
 if(title.includes(' '))phrases.add(title)
}
for(const s of ['The Lost Boys','Live with Lil','Rock of Ages','Person of Interest',
 'The Gifted','Agents of S.H.I.E.L.D.','Much Ado About Nothing','The Unbreakable Boy'])addTitle(s);
for(const entry of [...PACK.zh.art,...PACK.zh.cards]){
 if(entry.workName)addTitle(entry.workName);
 for(const found of entry.title.matchAll(/《([^《》]+)》/g))addTitle(found[1])
}
const longestTitle=Math.max(...Array.from(phrases,s=>s.split(' ').length));
function keys(s){
 const words=s.trim().split(/\s+/).map(word=>fold(word)).filter(Boolean),terms=[];
 for(let i=0;i<words.length;){
  let end=Math.min(words.length,i+longestTitle);
  while(end>i+1&&!phrases.has(words.slice(i,end).join(' ')))end--;
  const word=words.slice(i,end).join(' ');
  terms.push((/^\p{Script=Han}/u.test(word)?'':' ')+word+(/\p{Script=Han}$/u.test(word)?'':' '));
  i=end
 }
 return terms
}

const chapterCache=new WeakMap();
function chapterText(a){
 if(!chapterCache.has(a)){
  const parts=[];
  for(const entry of [a,ALTART[a.slug]]){
   const template=document.createElement('template');
   template.innerHTML=entry.html;
   parts.push(entry.title);
   for(const el of template.content.querySelectorAll('h2,h3,h4,p,li,td,th,summary'))parts.push(el.textContent)
  }
  chapterCache.set(a,norm(parts.join(searchBreak)))
 }
 return chapterCache.get(a)
}
""".strip()

_VIDEO = """(!q.length||q.every(word=>searchVideo(v).includes(word)))"""
_VIDEO_TEXT = """
 const videoCache=new Map();
 function searchVideo(v){
  if(!videoCache.has(v.id)){
   const fields=[v.id,v.platform,v.title,ALT.videos[v.id]?.title,v.channel];
   for(const i of v.cards){
    const c=D.cards[i],other=ALT.cards[i];
    fields.push(c.title,other.title,other.state,other.workName,c.state,c.category,c.workName,c.person)
   }
   for(const [slug] of v.refs)fields.push(A[slug].title,ALTART[slug].title);
   videoCache.set(v.id,norm(fields.join(searchBreak)))
  }
  return videoCache.get(v.id)
 }
"""

def patch_search(r):
    def swap(old, new):
        nonlocal r
        if r.count(old) != 2:
            raise ValueError(f'Expected both search readers to contain {old[:80]!r}')
        r = r.replace(old, new)

    def block(start, end, new):
        stop = r.index(end, r.index(start))
        swap(r[r.index(start):stop], new)

    block('function norm(s){', '\n\nconst altCaptionIndex', _SEARCH)
    swap(r"const keys=s=>s.split(/\s+/).map(norm).filter(Boolean), matches=(q,t)=>q.every(a=>t.includes(a));", '')
    swap(r"norm(a.title+' '+a.html.replace(/<[^>]*>/g,'')+' '+ALTART[a.slug].title+' '+ALTART[a.slug].html.replace(/<[^>]*>/g,''))", 'chapterText(a)')
    swap("const q=norm($('#q').value)", "const q=keys($('#q').value)")
    swap(' function showList(){', _VIDEO_TEXT+' function showList(){')
    block('(!q||norm([v.id,', ');\n const maxPage=', _VIDEO)
    for field in ('V[x.vk]?.title', 'D.cards[c.rid]?.workName', 'person(who)', '...(ALT.intros[k]||[])'):
        swap(field+"].join(' ')", field+"].join(searchBreak)")
    swap("x.title+' '+ALT.cards[x.rid].title", "x.title+searchBreak+ALT.cards[x.rid].title")
    swap("all:title+texts.map(t=>t[2]).join(' ')", "all:title+searchBreak+texts.map(t=>t[2]).join(searchBreak)")
    swap("let text=e.textContent;", "let text=e.matches('tr')?[...e.cells].map(c=>c.textContent).join(searchBreak):e.textContent;")
    swap("texts.push([el.id,text,norm(text)+' '+(paired.get(el.id)||'')])",
         """const field=el.matches('tr')?[...el.cells].map(c=>c.textContent).join(searchBreak):text;
   texts.push([el.id,text,norm(field)+searchBreak+(paired.get(el.id)||'')])""")
    swap("if(names[a.p])active=a.p;", "active=sectionOwner(a.p)||active;")
    swap("const who=a.p.startsWith('james')?'james':a.p==='audio'||a.p==='topics'?'': 'amy';", "const who=sectionOwner(a.p);")
    swap("norm(field)+searchBreak+(paired.get(el.id)||'')])", "norm(field)+searchBreak+(paired.get(el.id)||''),['topics','audio'].includes(a.p)?rowOwner(el):''])")
    swap("for(const row of r.texts){", """for(const row of r.texts){
   if(p&&!r.who&&(row[3]!==p||!matches(q,row[2])))continue;""")
    swap("const text=best?.[1]||''", "if(p&&!r.who&&!best)continue;\n  const text=best?.[1]||''")
    swap("p&&k.startsWith(p==='james'?'amy':'james')", "p&&sectionOwner(k)&&sectionOwner(k)!==p")
    return r
