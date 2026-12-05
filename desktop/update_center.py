"""Only discover releases; never download or execute installers automatically."""
import re
import json
API = 'https://api.github.com/repos/PauloHenrique76/LOBO-Browser/releases?per_page=30'
PORTAL = 'https://github.com/PauloHenrique76/LOBO-Browser/releases'
PATTERN = re.compile(r'v([0-9]{1,4})\.([0-9]{1,4})(?:\.([0-9]{1,4}))?(-alpha)?')
def version_key(tag):
    match = PATTERN.fullmatch(tag) if isinstance(tag,str) else None
    if not match: return None
    a,b,c,alpha = match.groups()
    return (int(a),int(b),int(c or '0'),0 if alpha else 1)
def newer_release(payload, current):
    if len(payload)>1048576: raise ValueError('Resposta excessiva')
    data=json.loads(payload)
    if not isinstance(data,list): raise ValueError('Resposta invalida')
    baseline=version_key('v'+current)
    if baseline is None: raise ValueError('Versao local invalida')
    candidates=[]
    for row in data:
        if not isinstance(row,dict) or row.get('draft') is not False: continue
        tag=row.get('tag_name'); key=version_key(tag)
        if key and key>baseline: candidates.append((key,tag))
    return max(candidates)[1] if candidates else None
