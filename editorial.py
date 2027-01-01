"""UI copy for the website, separate from the frozen archival text."""
import re,html,json
from pathlib import Path
from datetime import datetime
BUILD_DATE='2027-01-01'
def edit(p):
 source=re.search(r'20\d\d[.]\d\d[.]\d\d',p['zh']['home']['1'][5])[0].replace('.','-')
 dates=[datetime.fromisoformat(i) for i in (source,BUILD_DATE)]
 old={};payload=''
 for lang in ('zh','en'):
  data=p[lang];en=lang=='en';meta=data['memo'];intro=data['intros']
  def listing(k,t,d):
   if meta[k][0]!=t:old[meta[k][0]]=t
   old[meta[k][1]]=d
   meta[k]=[t,d]
  if en:
   listing('documents','Archive index','Browse profiles, interviews, features and sources. The profiles include 185 sections on Amy Acker and 109 on James Carpinello.')
   listing('search','Search the Archive','Search profiles, features, interviews and source indexes in English or Chinese. Separate keywords with spaces.')
   listing('home',meta['home'][0],'Explore 440 interviews and related entries for Amy Acker and 53 for James Carpinello, with bilingual profiles, convention panels and behind-the-scenes stories.')
   notes={'amy':'185 sections on Amy’s life and work, from her first stage roles to Fred, Illyria and Root.','james':'109 sections on James’s stage and screen work, interviews and producing career.','audio':'Browse recordings by date, with running times and links to the original interviews.'}
  else:
   listing('documents','档案目录','按人物、作品、访谈和来源查找资料。人物档案收录 Amy Acker 185 节、James Carpinello 109 节。')
   listing('search','搜索全档案','检索中英文人物章节、专题、访谈和来源索引。多个关键词请用空格分隔。')
   notes={'amy':'共 185 节。从早期舞台到 Fred、Illyria 和 Root，读 Amy 谈表演与创作。','james':'共 109 节。沿着舞台、影视和幕后制作，读 James 的职业经历与访谈。','audio':'按录制日期查找音频和访谈，附时长、版本说明及原始来源。'}
  for k in ('documents','search'):
   intro[k][1:]=meta[k]
  data['indexNotes']=notes
  data['editionDates']=[[d.strftime('%Y-%m-%d'),(d.strftime('%b ')+str(d.day)+', '+str(d.year)) if en else d.strftime('%Y.%m.%d')] for d in dates]
  updates={k:data[k] for k in ['memo','intros','indexNotes','editionDates']}
  payload+='Object.assign(ARCHIVE_PACK.'+lang+','+json.dumps(updates,ensure_ascii=False,separators=(',',':'))+');\n'
 def rewrite(src):
  for before,after in old.items():
   src=src.replace(html.escape(before),html.escape(after)).replace(before,after)
  return src
 return rewrite,payload
def editorial_reader(r):
 def change(a,b):
  nonlocal r
  assert r.count(a)==2,(a,r.count(a))
  r=r.replace(a,b)
 change("['library','captions','search','home','documents']","['library','captions']")
 change('clean(detail(k))}</p></a>',"clean(D.indexNotes[k]||detail(k))}</p></a>")
 change('function home(){',"""function archiveDates(){
 const [edition,site]=D.editionDates;
 const stamp=(label,d)=>'<span>'+label+' <time datetime="'+d[0]+'">'+d[1]+'</time></span>';
 return '<div class="archive-dates">'+stamp(ui('资料整理至','Archive through'),edition)+stamp(ui('网站更新','Site updated'),site)+'</div>'
}
function home(){""")
 change('<p>${clean(H[1][2])}</p><a class="quiet"', '<div><p>${clean(H[1][2])}</p>${archiveDates()}</div><a class="quiet"')
 return r
