"""Conservative, traceable import of the owner's ODT inventory. No invented titles."""
from pathlib import Path
import json, re, hashlib, unicodedata, collections
ROOT=Path(__file__).resolve().parents[1]
sources=json.loads((ROOT/'data/sources.json').read_text())

def norm(s):
 return re.sub(r'[^a-z0-9]+',' ',unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower()).strip()
def clean(s): return re.sub(r'\s+',' ',s).strip()
def source(name): return next(s for s in sources if s['name']==name)
def ref(s,n,raw,header=''):
 return {'sourceId':s['id'],'file':s['name'],'line':n,'text':raw,'context':header}
def dates(s):
 # Range endpoints are historical spans, not silently turned into edition dates.
 t=re.sub(r'\b(?:18|19|20)\d{2}\s*[-\u2013/]\s*(?:18|19|20)\d{2}\b','',s)
 return [int(x) for x in re.findall(r'(?<!\d)\b((?:18|19|20)\d{2})\b(?!\s*ex\b)',t,re.I)]
def ed(s):
 a=bool(re.search(r'\b(?:EO|E0)\b',s,re.I)); b=bool(re.search(r'\bR[e\u00e9]\b',s,re.I))
 if a and b: return 'EO / r\u00e9\u00e9dition'
 if re.search(r'\bTT\b|tirage de t',s,re.I):return 'Tirage de t\u00eate'
 if re.search(r'\bTL\b',s):return 'Tirage limit\u00e9'
 if a:return 'EO (selon inventaire)'
 if b:return 'R\u00e9\u00e9dition'
 return ''
def heading(raw):
 if len(raw)-len(raw.lstrip())>6:return None
 m=re.match(r'^[\s*\u00b0(]*(\d{4})\s*[.?\s]\s*(.+)',raw)
 if not m:return None
 y=int(m[1]); rest=m[2]
 parts=re.split(r'\s{3,}',rest.strip())
 author=''
 if len(parts)>1:
  author=clean(parts[-1]); title=clean(' '.join(parts[:-1]))
 else:
  title=clean(rest)
  # The only short-space heading in the early inventory.
  if re.search(r'Rabougri\s+RABIER$',title): title='Rabougri';author='RABIER'
 return y,title,author
records=[]

def make(s,n,text,series='',authors='',universe='',sy=None,title=None,typ=None,status='collection',header='',language='Fran\u00e7ais',yr=None):
 raw=clean(text); issues=[]
 ds=dates(raw)
 y=yr if yr is not None else (ds[-1] if ds else None)
 multi=bool(re.search(r's\u00e9rie compl|\b\d+\s*(albums|tomes|volumi)\b|\btomes\b|\bint\u00e9grales\b',raw,re.I))
 if re.match(r'^\+?\s*\d+(?:\s*[,;/]\s*\d+)+',raw): multi=True
 if re.search(r'\bTome\s*\d+\s*[,;]\s*\d',raw,re.I):multi=True
 if re.search(r'\bint\u00e9grale\s*\d+\s*[,;]\s*\d',raw,re.I):multi=True
 t=typ or ('lot' if multi else 'integrale' if re.search(r'int[e\u00e9]grale',raw,re.I) else 'album')
 if t=='lot':issues.append('Notice collective : ne pas assimiler \u00e0 un album ni additionner aux d\u00e9tails sans v\u00e9rification.')
 if not y and t!='repere':issues.append('Ann\u00e9e de publication de cet exemplaire non renseign\u00e9e ou ambigu\u00eb.')
 if len(set(ds))>1:issues.append('Plusieurs ann\u00e9es dans la note : ann\u00e9e extraite \u00e0 confirmer.')
 if sy and y and y<sy:issues.append('Ann\u00e9e de l\u2019exemplaire ant\u00e9rieure au rep\u00e8re de s\u00e9rie : v\u00e9rifier la source.')
 if re.search(r'\b(?:EO|R\u00e9)\s+(?:19\d|20\d)\b',raw,re.I):issues.append('Ann\u00e9e incompl\u00e8te dans l\u2019inventaire.')
 if not authors and t not in ('revue','document','repere'):issues.append('Auteur non renseign\u00e9.')
 if re.search(r'\.{3}|\u2026',raw):issues.append('Libell\u00e9 abr\u00e9g\u00e9 dans le document original.')
 volume=''
 vm=re.search(r'\b(?:Tome|Tompe|Tomme|Tolme|Vol\.?|Int\u00e9grale)\s*([0-9]+[a-z]?)\b',raw,re.I)
 if vm:volume=vm[1]
 if title is None:
  tit=raw
  tit=re.sub(r'^\+\s*','',tit)
  tit=re.sub(r'^(?:18|19|20)\d{2}\s+','',tit)
  tit=re.sub(r'\b(?:EO|E0|R\u00e9)\b.*$','',tit,flags=re.I).strip()
  tit=re.sub(r'\s+(?:18|19|20)\d{2}\s*$', '',tit).strip()
  tit=re.sub(r'\+{2,}','',tit).strip(' ,;')
  if not tit or re.match(r'^(?:\d{4}|Ed\.?\s|Horay\b|TOPP?FER\b|TOPFFER\b|Futuropolis\b|Rombaldi\b)',tit,re.I):tit=series or raw
  elif re.match(r'^(?:Tome|Tompe|Tomme|Tolme|Vol|Int[e\u00e9]grale|S\u00e9rie|R[0-9]|HS\b|\d+\s*[,/])',tit,re.I):tit=f'{series} \u2014 {tit}' if series else tit
  title=tit
 if not title:title=raw or series
 if re.match(r'^S\u00e9rie compl',raw,re.I):title=series+' \u2014 S\u00e9rie compl\u00e8te'
 if status=='reference':t='repere';y=None;issues=['Rep\u00e8re documentaire : possession d\u2019un exemplaire non d\u00e9duite.']
 author_list=[clean(a) for a in re.split(r'\s*/\s*',authors) if clean(a)]
 r={'id':'ap-'+hashlib.sha1(f'{s["id"]}|{n}|{text}'.encode()).hexdigest()[:12],
    'title':title,'series':series or title,'authors':author_list,'publicationYear':y,'seriesYear':sy,
    'volume':volume,'publisher':'','language':language,'type':t,'edition':ed(raw),
    'status':status,'condition':'\u00c0 examiner','location':'','isbn':'','notes':'','inventoryNote':raw,
    'sourceRefs':[ref(s,n,text,header)],'issues':issues,'verified':False,'favorite':False,
    'cover':'','coverSource':'','coverCredit':'','coverMatch':'','bedethequeUrl':'',
    'valuationLow':None,'valuationHigh':None,'valuationSource':'','valuationReference':'','valuationDate':'','valuationVerified':False,
    'salePrice':None,'saleDate':'','purchasePrice':None,'purchaseDate':'',
    'universe':universe,'createdAt':'2026-12-24T12:00:00Z','updatedAt':'2026-12-24T12:00:00Z','duplicateIds':[]}
 records.append(r);return r

# Three main sections: header dates are retained separately from edition dates.
for filename,u in [('1833  HISTOIRE BD.odt','BD am\u00e9ricaine'),('1929.odt','Franco-belge'),('DE     1833      a\u0300.odt','Les origines')]:
 s=source(filename);block=None
 def flush(block):
  if not block:return
  y,ser,a,n,raw,children=block
  if not children:make(s,n,raw,ser,a,u,y,title=ser,status='reference',header=raw);return
  previous=None
  for l in children:
   txt=clean(l['text'])
   if re.match(r'^(?:Cf\b|Voir\b|\(1934)',txt,re.I):
    if previous:
     previous['sourceRefs'].append(ref(s,l['n'],l['text'],raw));previous['inventoryNote']+=' | '+txt
    continue
   if txt.isupper() and not re.search(r'\d|\bEO\b',txt):
    if previous:previous['inventoryNote']+=' | '+txt
    continue
   previous=make(s,l['n'],l['text'],ser,a,u,y,header=raw)
 for l in s['lines'][1:]:
  h=heading(l['text'])
  if h:
   flush(block);block=(*h,l['n'],l['text'],[])
  elif block:block[-1].append(l)
 flush(block)

# Pratt: bibliographic creation dates and edition dates are distinct.
s=source('HUGO  PRATT.odt');context='';sy=None;prev=None;author='PRATT';corto=False
for l in s['lines'][1:]:
 raw=l['text'];text=clean(raw)
 if text=='PELLEJERO / DIAZ CANALES':author=text;corto=True;context='Corto Maltese';continue
 m=re.match(r'^(\d{4})\s*[.?]\s*(.*)',text) if len(raw)-len(raw.lstrip())<6 else None
 if m:
  sy=int(m[1]);rest=m[2];name=re.split(r'\b(?:EO|R\u00e9|TT|TL)\b',rest)[0].strip()
  if name=='Corto Maltese':context=name;corto=True;prev=None;continue
  corto=(author!='PRATT');context='Corto Maltese' if corto else name
  ds=dates(rest);y=ds[-1] if ds else (sy if author!='PRATT' else None)
  prev=make(s,l['n'],rest,context,author,'Univers Pratt',sy,title=name,header=text,yr=y)
  prev['sourceRefs'][0]['text']=raw
 elif re.match(r'^(?:Voir|\d+\s+ex|n\s*[\u00b0o]|Okapi)',text,re.I) or text=='A suivre EO 1990':
  if prev:prev['inventoryNote']+=' | '+text;prev['sourceRefs'].append(ref(s,l['n'],raw,context))
 elif re.match(r'^\d{4}(\s|/)',text) and not corto:
  if prev:
   prev['inventoryNote']+=' | '+text;prev['sourceRefs'].append(ref(s,l['n'],raw,context));prev['issues'].append('Plusieurs \u00e9ditions regroup\u00e9es dans cette notice.');prev['type']='lot';prev['publicationYear']=None
 elif text:
  prev=make(s,l['n'],raw,'Corto Maltese' if corto else context,author,'Univers Pratt',sy,header=context)

s=source('HUGO  PRATT  en italien.odt');prev=None
for l in s['lines'][1:]:
 m=re.match(r'^(\d{4})\.\s*(.*)',clean(l['text']))
 if m:
  title=re.sub(r'\s+EO\b.*','',m[2]);prev=make(s,l['n'],l['text'],title,'PRATT','Univers Pratt',title=title,language='Italien',yr=int(m[1]))
 elif prev:prev['inventoryNote']+=' | '+clean(l['text']);prev['sourceRefs'].append(ref(s,l['n'],l['text']));prev['type']='lot';prev['issues'].append('Plusieurs volumes regroup\u00e9s dans cette notice.')

s=source('ie\u0300me se\u0301rie  couleur.odt')
for l in s['lines'][1:]:
 m=re.match(r'\s*(\d+)\.(.*)',l['text'])
 if not m:continue
 title=re.split(r'\b(?:EO|R\u00e9)\b',m[2])[0].strip()
 r=make(s,l['n'],l['text'],'Corto Maltese','PRATT','Univers Pratt',title=clean(title),header='3e s\u00e9rie couleur (selon la documentation)');r['volume']=m[1];r['notes']='S\u00e9rie cartonn\u00e9e couleur. Les num\u00e9ros n\u00b0 de la source ne sont pas assimil\u00e9s \u00e0 des identifiants B\u00e9d\u00e9th\u00e8que.'

s=source('ANNEXE.odt');section='Recueils'
for l in s['lines'][1:]:
 text=clean(l['text'])
 if text.startswith('.'):section=text[1:].title();continue
 nextsect='.DIVERS' in text;text=text.replace('.DIVERS','').strip()
 r=make(s,l['n'],text,'Annexe Pratt','', 'Univers Pratt',typ='revue' if section=='Magazines' else 'document',header=section)
 r['notes']='Document autour de Pratt. Le sujet ne constitue pas une attribution d\u2019auteur.'
 if nextsect:section='Divers'

# Bibliography and periodicals are separate from albums.
s=next(s for s in sources if s['name'].startswith('Compl'))
for l in s['lines'][1:]:
 r=make(s,l['n'],l['text'],'Bibliographie et essais','','Documentation',typ='document')
 # Exact lexical mentions are searchable, without attributing authorship.
 r['notes']='Auteurs et sujets \u00e0 distinguer lors de la validation bibliographique.'
for filename,series in [('dBD.odt','dBD'),('LES  CAHIERS  DE   LA    BD.odt','Les Cahiers de la BD')]:
 s=source(filename)
 for l in s['lines'][1:]:
  r=make(s,l['n'],l['text'],series,'','Documentation',title=series+' \u2014 '+clean(l['text']),typ='revue')
  r['notes']='Le nom figurant sur cette notice d\u00e9signe le sujet du num\u00e9ro, pas n\u00e9cessairement son auteur.'

# Fragility warning cannot be confidently assigned to a specific edition.
s=source('ALBUM    FRAGILE.odt')
r=make(s,1,' | '.join(clean(x['text']) for x in s['lines']),'Album fragile','','Univers Pratt',title='Album fragile \u2014 exemplaire \u00e0 identifier',typ='repere',status='reference')
r['notes']='Avertissement de conservation non rattach\u00e9 automatiquement \u00e0 une \u00e9dition. Contient les trois r\u00e9cits cit\u00e9s dans le document.'

# Potential duplicates are flagged, never automatically merged.
groups=collections.defaultdict(list)
for r in records:
 key=(norm(r['title']),r['publicationYear'],norm(r['language']))
 if r['type']!='repere' and len(key[0])>10:groups[key].append(r)
for group in groups.values():
 if len(group)>1:
  for r in group:r['duplicateIds']=[x['id'] for x in group if x is not r];r['issues'].append('Doublon possible : les notices ont \u00e9t\u00e9 conserv\u00e9es s\u00e9par\u00e9ment.')

# User-stated favourites, with search-normalized comparison only.
fav=['canardo','jesuite joe','chlorophylle','corto maltese','blacksad','chaminou','nimbus','philemon']
for r in records:r['favorite']=any(f in norm(r['series']) for f in fav)
# A concrete discrepancy is signalled without modifying the owner's inventory.
for r in records:
 if norm(r['title'])=='tintin au tibet':
  r['issues'].append('La source note 1961 EO. Tintin.com indique une premi\u00e8re publication en 1960 : identifier l\u2019\u00e9dition exacte avant cotation.')
  r['verificationUrl']='https://www.tintin.com/fr/albums/tintin-au-tibet'

authors=[clean(l['text']) for l in source('AUTEURS.odt')['lines'][1:]]
for s in sources:
 s['kind']='inventaire' if any(r['sourceRefs'][0]['sourceId']==s['id'] for r in records) else 'reference'
 s['recordCount']=sum(r['sourceRefs'][0]['sourceId']==s['id'] for r in records)
stat=collections.Counter(r['type'] for r in records)
seed={'format':'collection-ap','version':1,'importDate':'2026-12-24','records':records,'sources':sources,'authorDirectory':authors,'activity':[],
 'importReport':{'sources':len(sources),'records':len(records),'types':dict(stat),'uncertain':sum(bool(r['issues']) for r in records),'duplicates':sum(bool(r['duplicateIds']) for r in records)},
 'settings':{'name':'Collection AP'},'revision':0}
(ROOT/'data/catalogue.json').write_text(json.dumps(seed,ensure_ascii=False,indent=2))
print(json.dumps(seed['importReport'],indent=2,ensure_ascii=False))
for r in records[:15]:print(r['title'],r['authors'],r['publicationYear'],r['seriesYear'],r['type'])
