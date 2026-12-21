"""Run a resumable Google Trends plan in a dedicated analysis directory."""
import datetime as dt,statistics as st,time,sys,json,subprocess,urllib.parse
from pathlib import Path
from dashboard import require
def read(f):return json.loads(Path(f).read_text())
def save(f,v):
    p=Path(f);tmp=p.with_suffix('.part');tmp.write_text(json.dumps(v,indent=1));tmp.replace(p)
def get(endpoint,**params):
    url='https://trends.google.com/trends/api/'+endpoint+'?'+urllib.parse.urlencode(dict(hl='en-US',tz=300,**params),quote_via=urllib.parse.quote)
    for attempt in range(10):
        if Path('PAUSE').exists():raise SystemExit('Paused')
        res=subprocess.check_output(['curl','-q','-sS','-b','cookies','-c','cookies','--max-time','40','-w','%{http_code}',url])
        status=res[-3:]
        if status==b'429' and attempt<9:
            time.sleep(45+attempt*15);continue
        require(status==b'200',str(status))
        time.sleep(5);return json.loads(res[res.index(b'{'):-3])
def fetch(terms,geo,years):
    enc=lambda v:json.dumps(v,separators=(',',':'))
    period=f'{years[0]}-01-01 {years[1]}-12-31'
    req={'comparisonItem':[dict(keyword=s,geo=geo,time=period) for s in terms],'category':0,'property':''}
    meta=get('explore',req=enc(req))
    w=next(x for x in meta['widgets'] if x['id']=='TIMESERIES')
    a=w['request']
    require(a['resolution']=='WEEK' and a['time']==period and all(i['geo']['country']==geo for i in a['comparisonItem']),'scope')
    require([i['complexKeywordsRestriction']['keyword'][0]['value'] for i in a['comparisonItem']]==terms,'term order')
    return get('widgetdata/multiline',req=enc(a),token=w['token'])['default']['timelineData']
def run(plan,loader=fetch):
    years=plan['years'];geo=plan['geo'];series={};done=set();dates=None;factors=[]
    require(len(years)==2 and years[0]+1==years[1] and len(geo)==2,'scope')
    result=dict(domain=plan['domain'],market=plan['market'],years=years,cur=years[1]+1,last=str(dt.date.today()),terms={})
    for i,terms in enumerate(plan['batches']):
        require(1<=len(terms)<=5 and len(set(terms))==len(terms),'batch size or duplicates')
        ident=[plan['domain'],geo,years,terms];path=Path(f'weekly-{i:03}.json')
        if path.exists():
            cached=read(path);require(cached['scope']==ident,'incompatible cache, use fresh directory')
            rows=cached['rows']
        else:
            rows=loader(terms,geo,years)
            save(path,dict(scope=ident,rows=rows))
        ds=[dt.datetime.fromtimestamp(int(row['time']),dt.timezone.utc).date() for row in rows]
        require(len(ds)>=104 and all((b-a).days==7 for a,b in zip(ds,ds[1:])) and all(len(row['value'])==len(terms) for row in rows),'incomplete weeks')
        require(not dates or ds==dates,'unaligned dates');dates=ds
        cols=list(zip(*(r['value'] for r in rows)));factor=1
        if i:
            old=series.get(terms[0]);v=cols[0]
            require(old and len(set(v))>=4 and st.mean(v)>=3 and sum(x>0 and y>0 for x,y in zip(v,old))>=70 and st.correlation(v,old)>=.65,'weak anchor, regroup batch '+str(i))
            factor=sum(old)/sum(v)
        factors.append(factor)
        for term,c in list(zip(terms,cols))[int(i>0):]:
            done.add(term)
            if len(set(c))>=5 and sum(x>0 for x in c)>=30:series[term]=[x*factor for x in c]
        monthly={k:[st.mean(x for d,x in zip(ds,v) if d.year==y and d.month==m) for y in years for m in range(1,13)] for k,v in series.items()}
        peak=max((max(v) for v in monthly.values()),default=1)
        result['terms']={k:dict(s=[round(x*100/peak,6) for x in monthly[k]] if k in monthly else None) for k in sorted(done)}
        save('trends.json',result);save('checkpoint.json',dict(scope=ident,factors=factors,checked=sorted(done),retry=sorted(done-set(series))))
        print('checked',len(done),'measured',len(series),flush=True)
if __name__=='__main__':run(read(sys.argv[1]))
