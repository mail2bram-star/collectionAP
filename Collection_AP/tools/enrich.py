import json, unicodedata, re
from pathlib import Path
R=Path(__file__).resolve().parents[1]
d=json.loads((R/'data/catalogue.json').read_text())
def norm(s):return re.sub(r'[^a-z0-9]+',' ',unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower()).strip()
items={
 'tibet':('https://cdn001.tintin.com/public/tintin/img/static/tintin-au-tibet/tintin-au-tibet-cover-fr.jpg','https://www.tintin.com/fr/albums/tintin-au-tibet','Herg\u00e9 / Tintinimaginatio - Casterman'),
 'bijoux':('https://cdn001.tintin.com/public/tintin/img/static/les-bijoux-de-la-castafiore/les-bijoux-de-la-castafiore-fr.jpg','https://www.tintin.com/fr/albums/les-bijoux-de-la-castafiore','Herg\u00e9 / Tintinimaginatio - Casterman'),
 '714':('https://cdn001.tintin.com/public/tintin/img/static/vol-714-pour-sydney/vol-714-pour-sydney-fr.jpg','https://www.tintin.com/fr/albums/vol-714-pour-sydney','Herg\u00e9 / Tintinimaginatio - Casterman'),
 'picaros':('https://cdn001.tintin.com/public/tintin/img/static/tintin-et-les-picaros/tintin-et-les-picaros-fr.jpg','https://www.tintin.com/fr/albums/tintin-et-les-picaros','Herg\u00e9 / Tintinimaginatio - Casterman'),
 'corto':('https://www.bedetheque.com/media/Couvertures/Couv_18135.jpg','https://www.bedetheque.com/BD-Corto-Maltese-Tome-1-La-ballade-de-la-mer-salee-18135.html','Hugo Pratt / Casterman - vignette B\u00e9d\u00e9th\u00e8que'),
 'blacksad':('https://bdi.dlpdomain.com/album/9782205049657/couv/M650x866/blacksad-tome-1-quelque-part-entre-les-ombres.jpg','https://www.dargaud.com/bd/blacksad/blacksad/blacksad-tome-1-quelque-part-entre-les-ombres-bda5014920','Juan Diaz Canales, Juanjo Guarnido / Dargaud'),
 'philemon':('https://bdi.dlpdomain.com/album/9782205055054/couv/M650x868/philemon-tome-2-philemon-et-le-naufrage-du.jpg','https://www.dargaud.com/bd/philemon/philemon/philemon-tome-2-le-naufrage-du-bda5020140','Fred / Dargaud'),
 'chaminou':('https://bdi.dlpdomain.com/album/9782873930622-couv-M700x1200.jpg','https://www.dupuis.com/chaminou-et-le-khrompire-1964/bd/chaminou-et-le-khrompire-1964-chaminou-et-le-khrompire/60917','Raymond Macherot / Dupuis - Niffle')}
for r in d['records']:
 t=norm(r['title']);s=norm(r['series']);key=None
 if t=='tintin au tibet':key='tibet'
 elif 'bijoux de la castafiore' in t:key='bijoux'
 elif 'vol 714' in t:key='714'
 elif 'tinti et les pacaros' in t:key='picaros'
 elif t=='la ballade de la mer salee' and r['publicationYear']==1975:key='corto'
 elif s=='blacksad' and r['type']=='lot':key='blacksad'
 elif s=='philemon':key='philemon'
 elif 'chaminou' in s and r['publicationYear']==1965:key='chaminou'
 if key:
  url,page,credit=items[key];r.update(cover=url,coverSource=page,coverCredit=credit,coverMatch='illustration',displayRank={'corto':1,'tibet':2,'blacksad':3,'philemon':4,'chaminou':5,'bijoux':6,'714':7,'picaros':8}[key])
 if 'KNERR' in r['inventoryNote'] and r['series'].startswith('The Katzenjammer'):r['authors']=['KNERR']
# Full author-directory entries are additional search aliases, not corrections.
for r in d['records']:
 aliases=[]
 for a in r['authors']:
  na=norm(a);tail=na.split()[-1] if na else ''
  for full in d['authorDirectory']:
   surname=norm(full.split('(')[0])
   if na==surname or (tail and tail==surname):aliases.append(full)
 r['authorAliases']=list(dict.fromkeys(aliases))
d['importReport']['coverIllustrations']=sum(bool(r['cover']) for r in d['records'])
(R/'data/catalogue.json').write_text(json.dumps(d,ensure_ascii=False,indent=2))
(R/'data/cover-sources.json').write_text(json.dumps(items,ensure_ascii=False,indent=2))
print('Illustrations:',d['importReport']['coverIllustrations'])
