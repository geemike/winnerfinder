"""Initialize an offline project or validate and rebuild all completed stages."""
import argparse,json,shutil,subprocess,tempfile
from pathlib import Path
from collections import Counter
import math,re
here=Path(__file__).resolve().parent
assets=here.parent/'assets'
def require(ok,msg):
    if not ok: raise ValueError(msg)
def check(path):
    data=json.loads(path.read_text())
    phase=data['phase']
    store,=data['scan']['stores']
    domain=store['domain']
    require(re.fullmatch(r'[a-z0-9-]+(?:\.[a-z0-9-]+)+',domain) and phase in (1,2,3,4),'domain or phase')
    products=store['products']
    handles={x['h'] for x in products}
    require(len(handles)==len(products)>0 and all(x['t'] and x['u'] and x['a'] is not None for x in products),'catalog')
    report=json.loads(subprocess.check_output(['node',str(here/'score.cjs'),str(path)]))
    shown=set(report['proven'])|{x['handle'] for x in report['emerging']}
    require(all(data['broad'].get(h) for h in shown),'missing displayed category')
    if phase>=3:
        groups=data['groups'];tr=data['trends']
        require(groups['domain']==domain==tr['domain'] and tr['market'] and len(tr['years'])==2,'scope')
        active=handles-set(report['excluded'])
        require(Counter(h for g in groups['groups'] if not g.get('addon') for h in g['handles'] if h in active)==Counter(active),'group coverage or duplicate')
        terms=[g['term'] for g in groups['groups'] if not g.get('mixed') and not g.get('addon')]
        require(len(set(terms))==len(terms) and set(tr['terms'])<=set(terms),'trend key mismatch')
        for key,item in tr['terms'].items():
            v=item['s']
            require(v is None or len(v)==24 and all(math.isfinite(x) and x>=0 for x in v) and max(v)>0,key)
    if phase==4:
        ids=[x['key'] for x in report['picks'] if x['source']!='Untapped']
        require(len(ids)==len(shown) and set(ids)==shown,'deduplication')
    return domain,report

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('action',choices=['init','check','build'])
    parser.add_argument('path',type=Path)
    args=parser.parse_args(); p=args.path.resolve()
    if args.action=='init':
        p.mkdir(exist_ok=True,parents=True)
        for f in ('template.html','rebuild.py'):
            if not (p/f).exists(): shutil.copyfile(assets/f,p/f)
        for d in ['stores','exports']:(p/d).mkdir(exist_ok=True)
    elif args.action=='check':
        print(json.dumps(check(p)[1],ensure_ascii=False,indent=2))
    else:
        files=sorted(p.glob('stores/*/data/store.json'))
        require(files,'no stores')
        for file in files:
            d,r=check(file)
            require(d==file.parents[1].name,'wrong store directory')
            print(d,r['eligible'],len(r['picks']))
        for name in ('template.html','rebuild.py'):
            require((p/name).read_bytes()==(assets/name).read_bytes(),'review project version before using '+name)
        subprocess.run(['python3',str(p/'rebuild.py')],check=True)
        def payload(f):return json.loads(f.read_text().split('id="payload" type="application/json">')[1].split('</script>')[0])
        all_data=payload(p/'WinnerFinder.html')
        require(all_data['manifest']==json.loads((p/'stores.json').read_text()),'manifest')
        for f in files:
            require(payload(f.parents[1]/'index.html')==json.loads(f.read_text())==all_data['datasets'][f.parents[1].name],'payload mismatch')
