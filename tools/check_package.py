import re
from pathlib import Path
import zipfile
from formatter import TOKENS,parse_all

out=Path(__file__).resolve().parent.parent
mod=out/'kogi_shogunate'
locpath=mod/'localisation/kgi_l_english.yml'
assert locpath.read_bytes().startswith(b'\xef\xbb\xbfl_english:')
keys=re.findall(r'^ ([A-Za-z_0-9.]+):\d+ "[^"\n]*"$',locpath.read_text('utf-8-sig'),re.M)
assert len(keys)==len(set(keys))==len(locpath.read_text('utf-8-sig').splitlines())-1
texts={}
for f in mod.rglob('*.txt'):
    if f.name=='導入と遊び方.txt':continue
    contents=f.read_text()
    parse_all(TOKENS.findall(contents))
    texts[f]=contents
definitions=re.findall(r'(?m)^    id = (kogi\.\d+)$',(mod/'events/kgi_court.txt').read_text())
assert len(definitions)==len(set(definitions))
references=set(re.findall(r'\bid\s*=\s*(kogi\.\d+)\b','\n'.join(texts.values())))
assert references==set(definitions),references-set(definitions)
for s in texts.values():
    for key in re.findall(r'\b(?:name|title|desc|tooltip|custom_tooltip|alert_tooltip)\s*=\s*(kogi\.[A-Za-z0-9_.]+|kgi_[A-Za-z0-9_]+)\b',s):
        assert key in keys,key
for name in re.findall(r'^    (kgi_\w+) = \{', (mod/'decisions/kgi_court.txt').read_text(),re.M):
    assert {name+'_title',name+'_desc'}<=set(keys),name
assert not any(bad in s for s in texts.values() for bad in ['kcheck.','COURT PASS','COURT TEST'])
print(f'{len(texts)} script files, {len(definitions)} events, {len(keys)} localization keys verified')
version=re.search(r'(?m)^version="([0-9.]+)"$',(mod/'descriptor.mod').read_text())[1]
archive=out/f'Kogi-Shogunate-{version}.zip'
files=[out/'kogi_shogunate.mod']+sorted(p for p in mod.rglob('*') if p.is_file() and not p.name.startswith('.'))
with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    for f in files:z.write(f,f.relative_to(out).as_posix())
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    assert all(z.read(f.relative_to(out).as_posix())==f.read_bytes() for f in files)
print(f'{len(files)} files verified in {archive.name}')
