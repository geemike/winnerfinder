"""Build all offline pages from the store data. No network or scraping."""
from pathlib import Path
import json,re,os,tempfile,subprocess
root=Path(__file__).resolve().parent
template=(root/'template.html').read_text()
slot='id="payload" type="application/json">null</script>'
if template.count(slot)!=1: raise ValueError('Invalid template')
def page(payload):
    data=json.dumps(payload,separators=(',',':'),ensure_ascii=False).replace('<',r'\u003c')
    return template.replace(slot,slot.replace('>null<','>'+data+'<'))
stores=[]; datasets={}; pages={}
for path in sorted(root.glob('stores/*/data/store.json')):
    domain=path.parents[1].name
    if not re.fullmatch(r'[a-z0-9-]+(?:\.[a-z0-9-]+)+',domain): raise ValueError(domain)
    data=json.loads(path.read_text())
    store,=data['scan']['stores']
    if store['domain']!=domain or data['phase'] not in [1,2,3,4]: raise ValueError(domain)
    # Run the dashboard's own eligibility rules against this snapshot.
    counter=template[template.index('var ADDON='):template.index('const proven=')]+"""
    return eligible.length;}console.log(boot(JSON.parse(require('fs').readFileSync(0,'utf8'))))"""
    eligible=int(subprocess.check_output(['node','-e',counter],input=path.read_bytes()))
    if not 0<=eligible<=len(store['products']):raise ValueError(domain)
    stores.append(dict(domain=domain,name=store['name'],scannedAt=store['scannedAt'],file=path.relative_to(root).as_posix(),phase=data['phase'],products=eligible))
    datasets[domain]=data
    pages[path.parents[1]/'index.html']=page(data)
if not stores: raise ValueError('No stores')
manifest=dict(current=max(stores,key=lambda s:s['scannedAt'])['domain'],stores=stores)
pages[root/'stores.json']=json.dumps(manifest,ensure_ascii=False,indent=2)
pages[root/'WinnerFinder.html']=page(dict(manifest=manifest,datasets=datasets))
for path,html in pages.items():
    if path.exists() and path.read_text()==html: continue
    with tempfile.NamedTemporaryFile('w',dir=path.parent,delete=False) as f: f.write(html)
    os.replace(f.name,path)
print('Built',len(stores),'stores')
