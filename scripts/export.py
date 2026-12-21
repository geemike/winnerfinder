"""Create dated, single-store exports without publishing other stores."""
from dashboard import check,require
from pathlib import Path
import json,sys,csv,zipfile,datetime
path=Path(sys.argv[1]).resolve()
domain,report=check(path)
data=json.loads(path.read_text())
require(data['phase']==4 and path.parts[-4:]==('stores',domain,'data','store.json'),'expected Phase 4 store file')
page=path.parents[1]/'index.html'
require(json.loads(page.read_text().split('id="payload" type="application/json">')[1].split('</script>')[0])==data,'rebuild first')
d=path.parents[3]/'exports'/domain/datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
d.mkdir(parents=True,exist_ok=False)
catalog={p['h']:p for p in data['scan']['stores'][0]['products']}
eligible=[h for h in catalog if h not in set(report['excluded'])]
rank={h:i for i,h in enumerate(eligible,1)}
scores={x['handle']:x['score'] for x in report['emerging']}
labels={h:g['term'] for g in data['groups']['groups'] for h in g['handles']}
tr={g['term']:g for g in report['trends']}
csvpath=d/'recommendations.csv'
with csvpath.open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f)
    w.writerow(['Priority','Source','Name','Products','URL','Currency','Min price','Rank','Emerging score','Term','Q4 lift (%)','Trend status'])
    for x in report['picks']:
        key=x['key'];single=x['source']!='Untapped'
        p=catalog[key] if single else {};term=labels[key] if single else key
        status='Measured' if term in tr else 'Insufficient data' if term in data['trends']['terms'] else 'Not checked'
        url='https://'+domain+'/products/'+key if single else ''
        values=[x['priority'],x['source'],p.get('t',term),x['products'],url,p.get('u'),p.get('a'),rank.get(key) if single else None,scores.get(key) if single else None,term,tr.get(term,{}).get('lift'),status]
        w.writerow(["'"+v if isinstance(v,str) and v.lstrip().startswith(('=','+','-','@')) else v for v in values])
rep=d/'report.json';rep.write_text(json.dumps(report,ensure_ascii=False,indent=2))
files=[rep,csvpath,path,page]
target=d/(domain+'.zip')
with zipfile.ZipFile(target,'x',compression=zipfile.ZIP_DEFLATED) as z:
    for f in files:z.write(f,f.name)
with zipfile.ZipFile(target) as z:
    require(z.testzip()==None and all(z.read(f.name)==f.read_bytes() for f in files),'archive mismatch')
print(csvpath,target)
