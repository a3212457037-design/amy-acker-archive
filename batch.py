from pathlib import Path
import hashlib,blake3,base64,gzip,json,mimetypes,os
def make(files,out):
 out=Path(out);out.mkdir(exist_ok=True)
 manifest={};group=[];pos=0
 def emit():
  nonlocal pos,group
  (out/f'{pos}.b64').write_bytes(base64.b64encode(gzip.compress(json.dumps(group,ensure_ascii=False,separators=(',',':')).encode(),6,mtime=0)))
  group=[];pos+=1
 for path,f in files:
  raw=f.read_bytes();meta=mimetypes.guess_type(f.name)[0]
  h=blake3.blake3(base64.b64encode(raw)+f.suffix[1:].encode()).hexdigest()[:32]
  manifest[path]=h
  group.append([h,meta,raw.decode()])
  if len(group)>=150 or sum(len(x[2]) for x in group)>620000:emit()
 if group:emit()
 (out/'manifest.json').write_text(json.dumps(manifest,separators=(',',':')))
 print(len(files),pos,sum(f.stat().st_size for f in out.glob('*.b64')))
if __name__=='__main__':make([('/assets/layout-v1.css',Path('extra.css'))],'first')
