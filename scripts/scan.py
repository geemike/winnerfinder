"""Read a public Shopify catalogue in ranked order into a fresh work directory."""
import argparse,datetime,ipaddress,json,re,socket,subprocess
from pathlib import Path
from urllib.parse import urlsplit
from dashboard import require
q="""query($c:String,$geo:CountryCode!) @inContext(country:$geo){
localization{country{isoCode}} shop{name}
products(first:250,sortKey:BEST_SELLING,after:$c){
pageInfo{hasNextPage endCursor}
nodes{handle title createdAt publishedAt tags productType vendor featuredImage{url} priceRange{minVariantPrice{amount currencyCode}}}}}"""
def fetch(url,body=None):
    u=urlsplit(url);host=u.hostname
    require(u.scheme=='https' and u.netloc==host and re.fullmatch(r'[a-z0-9-]+(?:\.[a-z0-9-]+)+',host),'public HTTPS domain required')
    ips=[x[4][0] for x in socket.getaddrinfo(host,443,socket.AF_INET)]
    require(ips and not host.replace('.','').isdigit() and all(ipaddress.ip_address(x).is_global or ipaddress.ip_address(x) in ipaddress.ip_network('198.18.0.0/15') for x in ips),'public addresses only')
    cmd=['curl','-q','-fsS','--max-time','45','--max-filesize','16000000','--resolve',host+':443:'+ips[0]]
    if body:cmd+=['-H','Content-Type: application/json','--data-binary','@-']
    return subprocess.check_output(cmd+[url],input=body)
def scan(domain,geo,out,version,source=fetch):
    require(re.fullmatch(r'[a-z0-9-]+(?:\.[a-z0-9-]+)+',domain) and re.fullmatch('[A-Z]{2}',geo),'domain and ISO country')
    out.mkdir(parents=True,exist_ok=False)
    items=[];cursor=None;seen=set();handles=set()
    while True:
        body=json.dumps(dict(query=q,variables=dict(c=cursor,geo=geo))).encode()
        raw=source(f'https://{domain}/api/{version}/graphql.json',body)
        (out/f'page-{len(seen)+1:04}.json').write_bytes(raw)
        obj=json.loads(raw)
        require(not obj.get('errors'),str(obj.get('errors'))[:320])
        data=obj['data']; require(data['localization']['country']['isoCode']==geo,'market fallback')
        page=data['products'];info=page['pageInfo']
        for x in page['nodes']:
            price=x['priceRange']['minVariantPrice'];h=x['handle']
            require(h and h not in handles,'duplicate handle')
            handles.add(h)
            items.append(dict(h=h,t=x['title'],c=x['createdAt'],p=x['publishedAt'],g=x['tags'],y=x['productType'],v=x['vendor'],i=(x['featuredImage'] or {}).get('url'),a=price['amount'],u=price['currencyCode']))
        if info['hasNextPage'] is False:break
        cursor=info['endCursor'];require(cursor and cursor not in seen and page['nodes'],'pagination stalled');seen.add(cursor)
    require(items,'empty scan')
    store=dict(domain=domain,name=data['shop']['name'],scannedAt=datetime.datetime.now(datetime.timezone.utc).isoformat(),products=items)
    payload=dict(phase=1,geo=geo,scan=dict(stores=[store],thumbs={}),broad={},excluded=[],imported=[],groups=None,trends=None)
    (out/'draft.json').write_text(json.dumps(payload,ensure_ascii=False))
    print(domain,geo,len(items),len(seen)+1)
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('domain');a.add_argument('geo');a.add_argument('out',type=Path)
    a.add_argument('--version',choices=['2026-10','2025-07'],default='2026-10')
    args=a.parse_args();scan(**vars(args))
