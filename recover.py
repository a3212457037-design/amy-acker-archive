"""Rebuild the current deployed archive overlay from a matching static release."""
import subprocess,sys,json,re,os
from pathlib import Path
base=Path('orig')
scripts=re.findall('src="(/assets/[^"]+js)"',(base/'index.html').read_text())
assert scripts and all((base/k[1:]).is_file() for k in scripts)
Path('home').write_text((base/'index.html').read_text())
subprocess.run(['node','pack.cjs'],check=True)
subprocess.run([sys.executable,'assignment_x.py'],check=True)
subprocess.run([sys.executable,'copy_polish_r8.py'],check=True)
subprocess.run([sys.executable,'edition_r10.py'],check=True)
for cmd in [['build.py'],['test.py','snap'],['build.py'],['paginate.py'],['gen.py'],['audit.py'],['test.py','run'],['test.py','mobile'],['regression.py'],['retry.py'],['graph.py'],['search_tests.py'],['round2.py'],['finalcheck.py'],['r4_tests.py'],['r5_tests.py'],['r6_tests.py'],['interview_test.py'],['r10_tests.py']]:
 subprocess.run([sys.executable,*cmd],check=True)

subprocess.run(['node','test_worker.cjs'],check=True)
