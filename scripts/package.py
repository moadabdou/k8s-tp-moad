#!/usr/bin/python3
from pathlib import Path
import zipfile
R=Path(__file__).resolve().parents[1];out=R/'TP8_El_Abdellaoui_Moad.zip'
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
 for p in sorted(R.rglob('*')):
  rel=p.relative_to(R)
  if not p.is_file() or any(x in {'.git','.state','__pycache__','.pytest_cache'} for x in rel.parts) or p==out or p.suffix in {'.aux','.log','.out','.toc','.pyc'}:continue
  z.write(p,'tp8/'+str(rel))
with zipfile.ZipFile(out) as z:assert z.testzip() is None
print(out)
