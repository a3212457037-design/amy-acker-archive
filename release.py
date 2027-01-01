from zipfile import ZipFile, ZIP_DEFLATED
from pathlib import Path
import json,hashlib
name='Amy-Archive-R3-20270101.zip'
with ZipFile(name,'w',compression=ZIP_DEFLATED,compresslevel=6) as z:
 for x in ['orig','site','snap','HOWTO.md','README.md','requirements.txt','batches/manifest.json','deployed.json','favicon.svg','favicon.ico','pack.cjs','test_worker.cjs']:
  p=Path(x)
  for f in (p.rglob('*') if p.is_dir() else [p]):
   if f.is_file():z.write(f)
 for pattern in ['*.js','*.css','*.py','final-*.log']:
  for f in Path('.').glob(pattern):
   if f.name not in ['fetch.py']:z.write(f)
with ZipFile(name) as z:assert z.testzip()==None
print(hashlib.sha256(Path(name).read_bytes()).hexdigest())
