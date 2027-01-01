"""Prepare only changed entries for Cloudflare Pages, keeping the full build manifest."""
from batch import *
prev=json.loads(Path('deployed.json').read_text())['manifest']
now=json.loads(Path('batches/manifest.json').read_text())
out=Path('delta');out.mkdir(exist_ok=True)
delta={k:h for k,h in now.items() if prev.get(k)!=h}
(out/'manifest.json').write_text(json.dumps(delta))
i=0
def emit(rows):
 global i
 if not rows:return
 blob=base64.b64encode(gzip.compress(json.dumps(rows,separators=(',',':'),ensure_ascii=False).encode(),7,mtime=0))
 if len(blob)>615000 and len(rows)>1:
  emit(rows[:len(rows)//2]);emit(rows[len(rows)//2:]);return
 (out/(str(i)+'.b64')).write_bytes(blob)
 i+=1
g=[];size=0
for k,h in delta.items():
 if k in ('/favicon.ico','/favicon-96x96.png'):
  name='icon.json' if k.endswith('.ico') else 'png.json'
  (out/name).write_bytes((Path('batches')/name).read_bytes()); continue
 f=Path('site'+k);data=f.read_bytes()
 if size+len(data)>1850000 or len(g)>=180:
  emit(g);g=[];size=0
 g.append([h,mimetypes.guess_type(f.name)[0],data.decode()])
 size+=len(data)
emit(g)
print('Changed',len(delta),'batches',i,'size',sum(x.stat().st_size for x in out.glob('*.b64')))
