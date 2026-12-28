from pathlib import Path
import json
R=Path(__file__).resolve().parents[1]
seed=json.loads((R/'data/catalogue.json').read_text())
css=(R/'app.css').read_text();js=(R/'app.js').read_text()
data=json.dumps(seed,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
html='''<!doctype html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="storage-mode" content="local"><meta name="referrer" content="no-referrer"><meta name="theme-color" content="#264d3e"><meta name="description" content="Collection AP : catalogue personnel de bandes dessin&eacute;es, albums, int&eacute;grales et documentation."><title>Collection AP - La biblioth&egrave;que</title><style>'''+css+'''</style></head>
<body><noscript>Ce catalogue utilise JavaScript. Activez-le dans votre navigateur pour rechercher et modifier les fiches.</noscript>
<aside id="sidebar" class="sidebar" aria-label="Menu de la collection"></aside><button class="mobile-overlay" data-action="menu" aria-label="Fermer le menu"></button>
<main class="main"><header class="topbar"><div class="stack"><button class="iconbtn mobilemenu" data-action="menu" aria-label="Ouvrir le menu"><svg class="icon" viewBox="0 0 24 24"><path d="M3 6h18M3 12h18M3 18h18"/></svg></button><div class="breadcrumb" id="crumb">Collection AP</div></div><div class="topright"><span class="private"><svg class="icon" viewBox="0 0 24 24"><path d="M12 3 3 7v6c0 5 9 9 9 9s9-4 9-9V7z"/></svg><span id="storage-label">Espace personnel</span></span><button class="btn primary" data-action="add"><svg class="icon" viewBox="0 0 24 24"><path d="M12 4v16M4 12h16"/></svg>Ajouter un album</button><span class="avatar" aria-label="Collection AP">AP</span></div></header><div class="content"><div id="boot" class="notice">Ouverture de la collection&hellip;</div><div id="page"></div></div></main>
<dialog id="modal" aria-labelledby="dialog-title"></dialog><div class="toast hidden" id="toast" role="status" aria-live="polite"></div>
<script type="application/json" id="seed-data">'''+data+'''</script><script>'''+js+'''</script></body></html>'''
(R/'index.html').write_text(html,encoding='utf-8')
print('Built index.html',len(html.encode()),'bytes')
