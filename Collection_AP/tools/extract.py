from pathlib import Path
from zipfile import ZipFile
from lxml import etree
import json
import sys
ROOT=Path(__file__).resolve().parents[1]
BASE=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'sources-originales'
(ROOT/'import-texts').mkdir(exist_ok=True)
NS={'text':'urn:oasis:names:tc:opendocument:xmlns:text:1.0','office':'urn:oasis:names:tc:opendocument:xmlns:office:1.0'}
T='{'+NS['text']+'}'
def content(el):
    out=el.text or ''
    for c in el:
        if c.tag==T+'tab': out+='\t'
        elif c.tag==T+'s': out+=' '*int(c.get(T+'c','1'))
        elif c.tag==T+'line-break': out+='\n'
        else: out+=content(c)
        out+=c.tail or ''
    return out
sources=[]
for i,p in enumerate(sorted(BASE.glob('*.odt'))):
    with ZipFile(p) as z: root=etree.fromstring(z.read('content.xml'))
    lines=[]
    for el in root.xpath('//office:body//text:p | //office:body//text:h',namespaces=NS):
        for s in content(el).split('\n'):
            if s.strip(): lines.append(s.rstrip())
    sources.append({'id':f'source-{i+1:02d}','name':p.name,'lines':[{'n':j+1,'text':s} for j,s in enumerate(lines)]})
    (ROOT/'import-texts'/(p.stem+'.txt')).write_text('\n'.join(f'{j+1:04d} {s}' for j,s in enumerate(lines)))
(ROOT/'data/sources.json').write_text(json.dumps(sources,ensure_ascii=False,indent=2))
for s in sources:
 print(s['name'], len(s['lines']))
 print('\n'.join(repr(x['text']) for x in s['lines'][:5]))
