import base64,io,json,sys,datetime
from pathlib import Path
from PIL import Image
from scan import fetch
path=Path(sys.argv[1]);data=json.loads(path.read_text());report=json.loads(Path(sys.argv[2]).read_text())
scan=data['scan'];store=scan['stores'][0];thumbs=scan['thumbs']
parse=lambda x:datetime.datetime.fromisoformat(x.replace('Z','+00:00'))
todo=report['proven']+[x['handle'] for x in report['emerging']]
products={p['h']:p for p in store['products']}
for h,p in products.items():
    dates=[parse(x) for x in (p['c'],p['p']) if x]
    if dates and (parse(store['scannedAt'])-min(dates)).days<=90:todo.append(h)
def save():
    tmp=path.with_suffix('.tmp');tmp.write_text(json.dumps(data,ensure_ascii=False));tmp.replace(path)
for i,h in enumerate(list(dict.fromkeys(todo))[:900]):
    if h in thumbs:continue
    url=products[h]['i']
    if not url or not url.startswith('https://cdn.shopify.com/'):continue
    try:
        im=Image.open(io.BytesIO(fetch(url+('&' if '?' in url else '?')+'width=96&height=96&format=jpg')))
        im.thumbnail((96,96));im=im.convert('RGBA')
        bg=Image.new('RGB',im.size,'white');bg.paste(im,mask=im.getchannel('A'))
        f=io.BytesIO();bg.save(f,'JPEG',quality=85)
        thumbs[h]='data:image/jpeg;base64,'+base64.b64encode(f.getvalue()).decode()
    except Exception as e:print(h,type(e).__name__)
    if i%25==0:save()
save();print('stored',len(thumbs))
