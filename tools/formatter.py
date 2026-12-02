"""Format generated EU4 blocks. Leave vanilla compatibility files in their original layout."""
import re
from pathlib import Path

TOKENS = re.compile(r'#[^\n]*|"(?:[^"\\]|\\.)*"|[{}=]|[^\s#{}=]+')
def parse_all(tokens):
    at=0
    def block(nested=False):
        nonlocal at
        entries=[]
        while at<len(tokens):
            key=tokens[at]
            at+=1
            if key=='}':
                assert nested
                return entries
            if key.startswith('#') or at==len(tokens) or tokens[at]!='=':
                entries.append((key,None))
                continue
            at+=1
            value=tokens[at]
            at+=1
            entries.append((key,block(True) if value=='{' else value))
        assert not nested
        return entries
    return block()

def render(entries,depth=0):
    lines=[]
    pad='    '*depth
    for key,value in entries:
        if isinstance(value,list):
            scalars=all(v is None or isinstance(v,str) for k,v in value)
            compact=' '.join(k if v is None else k+' = '+v for k,v in value) if scalars else ''
            if not value:
                lines.append(pad+key+' = {}')
            elif scalars and len(compact)+len(key)+len(pad)<96 and not any(k.startswith('#') for k,v in value):
                lines.append(pad+key+' = { '+compact+' }')
            else:
                lines.append(pad+key+' = {')
                lines+=render(value,depth+1)
                lines.append(pad+'}')
            if depth==0: lines.append('')
        elif value is None: lines.append(pad+key)
        else: lines.append(pad+key+' = '+value)
    return lines

def format_generated(mod):
    for f in mod.rglob('*.txt'):
        if not f.name.startswith('kgi_'): continue
        src=f.read_text()
        original=TOKENS.findall(src)
        result='\n'.join(render(parse_all(original))).strip()+'\n'
        assert TOKENS.findall(result)==original, f
        f.write_text(result)
