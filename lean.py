"""Produce the reader's small boot payload and keep the complete bilingual catalog on demand."""
import json,re,shutil
from pathlib import Path
def enc(obj):return json.dumps(obj,ensure_ascii=False,separators=(',',':'))
BLURBS={
231:('Amy 在 Shari Shaw 的节目里回忆《秘密部队》换角后收到的 David Mamet 来信，以及她如何重回试镜现场，拿到《双面女间谍》的角色。','Amy tells Shari Shaw about the letter David Mamet sent after her role on The Unit was recast and how she returned to auditioning and landed a part on Alias.'),
233:('Amy 接拍《Happy Town》时，以为《玩偶特工》不会续订。她在 The Good Die Young 里谈起续订消息如何改变了自己在第二季的戏份。','Amy explains why she signed on for Happy Town when Dollhouse looked unlikely to return and how the surprise renewal affected her role in season two.'),
284:('Amy 在 The Grimmcast 回忆起让她搬到洛杉矶的那份工作。她在 MTV 试播集《Hell House》里饰演一名坐轮椅的角色。','On The Grimmcast, Amy remembers the job that brought her to Los Angeles, playing a character who uses a wheelchair in the MTV pilot Hell House.'),
443:('在 Cinequest 电影节，Kevin Fortuna 和 Michael Clayton 谈《The Dunning Man》。导演 Clayton 解读了 James 饰演的 Connor 为何一边收租，一边想改变自己。','At Cinequest, Kevin Fortuna and Michael Clayton discuss The Dunning Man. Clayton explains why collecting rent gets in the way of Connor’s efforts to change.'),
444:('Tom Kemp 回忆和 James 拍《The Dunning Man》的第一场戏。两人在闷热的旧楼里穿过三个房间，一口气演完约六页剧本。','Tom Kemp recalls his first scene with James Carpinello in The Dunning Man. A handheld camera followed them through three rooms as they played six pages in one take.')}
def edit_cards(p):
 for lang in ['zh','en']:
  for rid,pair in BLURBS.items():
   c=p[lang]['cards'][rid]
   assert c['rid']==rid and c['route'].startswith('/'+('amy' if rid<400 else 'james')+'/')
   c['state']=pair[lang=='en']
   if rid in (443,444):
    c['fields']['资料库导读' if lang=='zh' else 'Catalog overview']=(
       ('导演谈选角和 Connor 的收租困境。','The director discusses casting and the pressures of collecting rent.'),
       ('Tom Kemp 谈手持长镜头里叔侄两人的表演节奏。','Kemp explains how a long handheld take shaped the rhythm between uncle and nephew.')
    )[rid-443][lang=='en']
   c['fields']['整理依据' if lang=='zh' else 'Source note']='据整段访谈的自动转写整理。' if lang=='zh' else 'Based on an automated transcript of the full interview.'
def make_scripts(p,root,dest,asset):
 for name in ('favicon.svg','favicon.ico','favicon-96x96.png'):shutil.copyfile(name,dest/name)
 # Pack line positions without repeating the path and chapter slug 13,000 times.
 core=json.loads(next((root/'assets').glob('index.*.js')).read_text().split('=',1)[1].strip().rstrip(';'))
 for key in ('memo', 'intros', 'home', 'recMeta'):
  core['en'][key]=p['en'][key]
 ix=core['shared'].pop('ix'); groups={}
 for loc,slug in ix.items():
  path,n=loc.rsplit('#L',1);groups.setdefault((path,slug),[]).append(int(n))
 assert {path+'#L'+str(n):slug for (path,slug),nums in groups.items() for n in nums}==ix
 lines=[[path,slug,nums] for (path,slug),nums in groups.items()]
 index=asset('index','const ARCHIVE_PACK='+enc(core)+';\nARCHIVE_PACK.shared.ix={};\nfor(const [path,slug,nums] of '+enc(lines)+')for(const n of nums)ARCHIVE_PACK.shared.ix[path+"#L"+n]=slug;','js')
 full={};lite={}
 for lang in ['zh','en']:
  data=p[lang]; cards=data['cards']
  latest=sorted([c for c in cards if not c.get('extra') and c.get('publicationDate')],key=lambda c:c['publicationDate'],reverse=True)[:4]
  keys='rid person title workName publicationDate extra page route readRoute vlabel oldMoved vk'.split()
  stub=[c if c in latest else {k:c[k] for k in keys if k in c} for c in cards]
  full[lang]=asset('data','Object.assign(ARCHIVE_PACK.'+lang+','+enc({k:data[k] for k in ('cards','videos','cap')})+');','js')
  small='Object.assign(ARCHIVE_PACK.'+lang+','+enc(dict(cards=stub,videos=data['videos'],cap=[]))+');'
  if lang=='en':
   small+='ARCHIVE_PACK.zh.cards='+enc([dict(title=c['title'],workName=c.get('workName','')) for c in p['zh']['cards']])+';'
  lite[lang]=asset('start',small,'js')
 return index,full,lite
