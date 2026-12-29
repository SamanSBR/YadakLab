"""Resume Yadak Market product extraction from a local SQLite queue."""
import argparse, hashlib, io, json, re, sqlite3, time
from pathlib import Path
from urllib.parse import unquote, urlsplit
from urllib.robotparser import RobotFileParser
from html import escape
from lxml import html
from PIL import Image
from urllib.request import build_opener, HTTPRedirectHandler
from contextlib import closing

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None

ROOT = Path(__file__).resolve().parent
HOST = "https://www.yadakmarket.com"
AGENT = "YadakLab/1.0"
def dump(x):
    return json.dumps(x,ensure_ascii=False,indent=2)

def db_open():
    db = sqlite3.connect(ROOT/"catalog.sqlite")
    db.executescript("""
    CREATE TABLE IF NOT EXISTS queue (
        id INTEGER PRIMARY KEY, url TEXT UNIQUE, hint TEXT, sitemap_images TEXT,
        error TEXT);
    CREATE TABLE IF NOT EXISTS products (
        id INTEGER PRIMARY KEY REFERENCES queue(id), title TEXT, specs TEXT,
        source_description TEXT, summary TEXT, image_url TEXT, image_file TEXT,
        width INTEGER, height INTEGER, review TEXT);
    """)
    return db

def parse(data):
    p = html.fromstring(data.decode("utf-8-sig"))
    title = p.xpath("normalize-space(//h1)")
    specs = {}
    for tr in p.xpath('//table[contains(@class,"shop_attributes")]//tr'):
        key, val = (tr.xpath("normalize-space("+x+")") for x in ("th","td"))
        if key and val:
            specs[key] = val
    desc = p.xpath('string(//*[@id="tab-description"])').strip()
    urls = (p.xpath('//img/@data-large_image') or p.xpath('//meta[@property="og:image"]/@content'))
    if not title or not urls or "placeholder" in urls[0].lower():
        raise ValueError("Missing title or main product photo")
    summary = "، ".join(f"{k} {v}" for k,v in specs.items() if k in
        ("نام قطعه","نام خودرو","برند تولید کننده","کشور سازنده","ظرفیت","کارخانه تولید کننده"))
    return title, specs, desc, summary, urls[0]

def save(db, idx, product, raw, review=""):
    title, specs, desc, summary, url = product
    with Image.open(io.BytesIO(raw)) as im:
        w,h = im.size
        ext = {"JPEG":"jpg","PNG":"png","WEBP":"webp","AVIF":"avif"}[im.format]
        if min(w,h)<80 or w*h>30000000:
            raise ValueError("Unexpected dimensions")
        im.load()
    folder=ROOT/"images"
    folder.mkdir(exist_ok=True)
    name = "images/"+hashlib.sha256(raw).hexdigest()[:24]+"."+ext
    target=ROOT/name
    if not target.exists():
        tmp=target.with_suffix(".part")
        tmp.write_bytes(raw)
        tmp.replace(target)
    with db:
        db.execute("INSERT OR REPLACE INTO products VALUES(?,?,?,?,?,?,?,?,?,?)",
                   (idx,title,dump(specs),desc,summary,url,name,w,h,review))
        db.execute("UPDATE queue SET error=NULL WHERE id=?",(idx,))

def export(db):
    db.row_factory = sqlite3.Row
    rows = [dict(r) for r in db.execute("SELECT products.*,url FROM products JOIN queue USING(id) ORDER BY id")]
    for r in rows:
        r["specs"] = json.loads(r["specs"])
    (ROOT/"products.json").write_text(dump(rows),encoding="utf-8")
    cards=[]
    for r in rows:
        info="".join(f"<dt>{escape(k)}</dt><dd>{escape(v)}</dd>" for k,v in r["specs"].items())
        note = ("<aside>"+escape(r["review"])+"</aside>") if r["review"] else ""
        img=escape(r["image_file"])
        cards.append(f"""<article><a href="{img}"><img loading="lazy" src="{img}" alt="{escape(r['title'])}"></a>
        <section><h2>{escape(r['title'])}</h2><small>{escape(r['summary'])}</small>{note}<details><summary>مشخصات کامل و توضیحات موجود</summary>
        <dl>{info}</dl><p>{escape(r['source_description'])}</p></details>
        <a href="{escape(r['url'])}">صفحهٔ محصول در یدک مارکت ↗</a></section></article>""")
    (ROOT/"index.html").write_text("""<!doctype html><html lang="fa" dir="rtl"><meta charset="utf-8">
    <meta name="viewport" content="width=device-width,initial-scale=1"><title>قطعات یدک مارکت</title>
    <style>body{max-width:1040px;margin:3% auto;background:#f2f5f6;color:#132c3b;font:16px/1.85 Tahoma,sans-serif;padding:15px}h1{font-size:25px}main{display:grid;gap:18px;grid-template-columns:repeat(auto-fit,minmax(min(100%,330px),1fr));align-items:start}
    article{background:white;border:1px solid #dbe2e7;border-radius:18px;overflow:hidden}section{padding:0 22px 20px}img{display:block;width:100%;height:245px;object-fit:contain;margin:10px 0}
    h2{font-size:17px}aside{font-size:14px;background:#fff1d8;padding:8px;color:#764407}summary,a{color:#006b67;cursor:pointer}details{margin:12px 0}dl{display:grid;grid-template-columns:40% 60%;font-size:14px}dd{margin:0}dt{color:#586e77}dt,dd{border-bottom:1px solid #eee;padding:5px}p{white-space:pre-line}a{font-size:14px}input{box-sizing:border-box;width:100%;font:inherit;padding:9px;border:1px solid #abc;border-radius:10px;margin-bottom:20px}</style>
    <a href="links.html">جست‌وجو در فهرست لینک‌ها</a><h1>قطعات یدک مارکت · """+str(len(rows))+""" محصول</h1>
    <input type="search" placeholder="جست‌وجوی قطعه، برند یا خودرو" aria-label="جست‌وجو">
    <main>"""+"".join(cards)+"""</main><script>document.querySelector('input').oninput=e=>{
    for(let a of document.querySelectorAll('article')) a.hidden=!a.textContent.toLowerCase().includes(e.target.value.trim().toLowerCase())}</script></html>""",encoding="utf-8")
    db.row_factory = None

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--limit",type=int,default=10,help="number of additional pages to try")
    ap.add_argument("--match",default="",help="substring in decoded URL")
    ap.add_argument("--retry-errors",action="store_true")
    ap.add_argument("--export-only",action="store_true")
    args=ap.parse_args()
    db=db_open()
    if args.export_only:
        export(db)
        return
    if args.limit<1:
        ap.error("limit must be positive")
    items=db.execute("""SELECT id,url FROM queue WHERE id NOT IN (SELECT id FROM products)
        AND (error IS NULL OR ?) AND instr(lower(hint),lower(?))>0
        ORDER BY error IS NOT NULL,id LIMIT ?""",(args.retry_errors,args.match,args.limit)).fetchall()
    if not items:
        print("No matching pending products")
        return
    with closing(build_opener(NoRedirect)) as client:
        client.addheaders=[("User-Agent", AGENT)]
        robot=RobotFileParser()
        with client.open(HOST+"/robots.txt", timeout=35) as res:
            robot.parse(res.read().decode("utf-8-sig").splitlines())
        def get(u, prefix, size):
            parts=urlsplit(u)
            if not u.startswith(HOST+prefix) or parts.query or parts.fragment or '..' in unquote(parts.path).split('/') or not robot.can_fetch(AGENT,u):
                raise ValueError("Skipped unexpected or restricted URL")
            time.sleep(max(2,robot.crawl_delay(AGENT) or 0))
            with client.open(u, timeout=35) as response:
                data = response.read(size+1)
                if len(data)>size:
                    raise ValueError("Oversize response")
                return data
        failures=0
        try:
            for n,(idx,url) in enumerate(items,1):
                try:
                    product=parse(get(url,"/p/",6000000))
                    photo=get(product[4],"/wp-content/uploads/",20000000)
                    save(db,idx,product,photo)
                    print(n,idx,product[0],flush=True)
                    failures=0
                    if n%100==0:
                        export(db)
                except Exception as exc:
                    with db:
                        db.execute("UPDATE queue SET error=? WHERE id=?",(str(exc)[:500],idx))
                    print("Failed",idx,str(exc)[:120],flush=True)
                    failures+=1
                    if failures>=3 or getattr(exc,"code",0) in (401,403,429,503):
                        print("Stopped after server refusal or repeated failures.")
                        break
        finally:
            export(db)
            db.close()

if __name__=="__main__":
    main()
