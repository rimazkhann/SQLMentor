from pathlib import Path
import requests
assets={
'codemirror.js':'https://cdn.jsdelivr.net/npm/codemirror@5.65.16/lib/codemirror.js',
'codemirror.css':'https://cdn.jsdelivr.net/npm/codemirror@5.65.16/lib/codemirror.css',
'sql.js':'https://cdn.jsdelivr.net/npm/codemirror@5.65.16/mode/sql/sql.js',
'show-hint.js':'https://cdn.jsdelivr.net/npm/codemirror@5.65.16/addon/hint/show-hint.js',
'show-hint.css':'https://cdn.jsdelivr.net/npm/codemirror@5.65.16/addon/hint/show-hint.css',
'sql-hint.js':'https://cdn.jsdelivr.net/npm/codemirror@5.65.16/addon/hint/sql-hint.js',
'chart.js':'https://cdn.jsdelivr.net/npm/chart.js@4.5.1/dist/chart.umd.min.js',
'cytoscape.js':'https://cdn.jsdelivr.net/npm/cytoscape@3.33.1/dist/cytoscape.min.js',
'lucide.js':'https://cdn.jsdelivr.net/npm/lucide@0.468.0/dist/umd/lucide.min.js',
 'tailwind.js':'https://cdn.jsdelivr.net/npm/@tailwindcss/browser@4.1.18/dist/index.global.js',
'codemirror.LICENSE':'https://cdn.jsdelivr.net/npm/codemirror@5.65.16/LICENSE',
'chart.LICENSE':'https://cdn.jsdelivr.net/npm/chart.js@4.5.1/LICENSE.md',
'cytoscape.LICENSE':'https://cdn.jsdelivr.net/npm/cytoscape@3.33.1/LICENSE',
'lucide.LICENSE':'https://cdn.jsdelivr.net/npm/lucide@0.468.0/LICENSE',
'tailwind.LICENSE':'https://cdn.jsdelivr.net/npm/@tailwindcss/browser@4.1.18/LICENSE'
}
p=Path('application/static/vendor');p.mkdir(exist_ok=True)
for name,url in assets.items():
 try:
  r=requests.get(url,timeout=30);r.raise_for_status();(p/name).write_bytes(r.content);print(name,len(r.content))
 except Exception as e: print(name,str(e))
reports = Path(__file__).resolve().parents[1] / 'instance' / 'reports'
reports.mkdir(parents=True, exist_ok=True)
(reports / 'frontend_assets.json').write_text(__import__('json').dumps(assets,indent=2))
