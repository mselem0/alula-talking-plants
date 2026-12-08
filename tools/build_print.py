#!/usr/bin/env python3
"""Build pre-rendered multilingual print artwork and QR assets."""
import io, json, re
from pathlib import Path
from html import escape
import segno

ROOT = Path(__file__).resolve().parent.parent
BASE = "https://mselem0.github.io/alula-talking-plants/"
DARK, LIGHT = "#14332D", "#F8F4EF"
LANGS = ("ar", "en", "fr", "zh")
COPY = {
 "ar": dict(project="حكايات الواحة", nursery="مشتل العلا", plant="نبتة", tagline="لكل نبتة في العلا حكاية… امسح واستمع", cta="امسحني واستمع لحكايتي", caption="وجّه كاميرا هاتفك نحو الرمز", entrance="المدخل العام", entranceCta="امسح الرمز وابدأ الجولة", download="تحميل الرمز SVG"),
 "en": dict(project="Oasis Stories", nursery="AlUla Nursery", plant="Plant", tagline="Every plant in AlUla has a story… scan and listen", cta="Scan to hear my story", caption="Point your phone camera at the code", entrance="Main entrance", entranceCta="Scan to begin your tour", download="Download QR SVG"),
 "fr": dict(project="Histoires de l’oasis", nursery="Pépinière d’AlUla", plant="Plante", tagline="Chaque plante d’AlUla a une histoire… scannez et écoutez", cta="Scannez pour écouter mon histoire", caption="Pointez l’appareil photo de votre téléphone vers le code", entrance="Entrée principale", entranceCta="Scannez pour commencer la visite", download="Télécharger le QR SVG"),
 "zh": dict(project="绿洲故事", nursery="欧拉苗圃", plant="植物", tagline="欧拉的每株植物都有一个故事……扫码聆听", cta="扫码聆听我的故事", caption="请将手机摄像头对准二维码", entrance="主入口", entranceCta="扫码开始参观", download="下载二维码 SVG"),
}
FOOT = '<div class="foot"><img src="img/rcu-logo-gold.svg" alt="الهيئة الملكية لمحافظة العلا"></div>'
BAND = '<div class="band" aria-hidden="true"></div>'
ENTRANCE_CHARS = ("date-palm", "rosemary", "henna", "tomato")

def url(pid=None, lang=None):
    if pid:
        return f"{BASE}plant.html?p={pid}" + (f"&lang={lang}" if lang else "")
    return BASE + "?scan=1" + (f"&lang={lang}" if lang else "")

def qr_svg(target, label, downloadable=False):
    qr = segno.make(target, error="q", micro=False)
    if downloadable:
        buf = io.BytesIO(); qr.save(buf, kind="svg", dark=DARK, light=LIGHT, border=4, scale=12, xmldecl=True, svgns=True, nl=True)
        return buf.getvalue().decode()
    buf = io.BytesIO(); qr.save(buf, kind="svg", dark=DARK, light=LIGHT, border=4, scale=1, xmldecl=False, svgns=True, nl=False, omitsize=True, svgclass="qr")
    return buf.getvalue().decode().replace("<svg ", f'<svg role="img" aria-label="{escape(label)}" ', 1)

def load_data():
    src = (ROOT / "data/plants.js").read_text(encoding="utf-8")
    match = re.search(r"window\.PLANTS_BY_LANG\s*=\s*(\{.*?\n\});", src, re.S)
    return json.loads(match.group(1))

def plant_art(p, lang, arabic):
    source_lang = "ar" if lang == "auto" else lang
    cp = COPY[source_lang]; pid, name = p["id"], escape(p["name"])
    target = url(pid, lang if lang != "auto" else None)
    qr = qr_svg(target, f"QR code for {p['name']}")
    sci = f'<div class="sci">{escape(arabic.get("sci", ""))}</div>' if arabic.get("sci") else ""
    sheet = f'''<article class="sheet" aria-label="{escape(cp['plant'])} {name} sign">{BAND}
<div class="top"><div class="proj">{cp['project']}</div><div class="tag">{cp['tagline']}</div></div>
<div class="body"><div class="char"><img src="img/{pid}.webp?v=20261208" alt="{escape(cp['plant'])} {name}"></div>
<div class="txt"><h1>{name}</h1>{sci}<div class="cta">{cp['cta']}</div></div></div>
<div class="mid"><div class="qrwrap">{qr}<p class="qrcap">{cp['caption']}</p></div></div>{FOOT}{BAND}</article>'''
    sticker = f'''<div class="stk" aria-label="{escape(cp['plant'])} {name} sticker"><div class="sband" aria-hidden="true"></div>
<div class="smid"><div class="sqr">{qr}</div><div class="sname">{name}</div></div>
<div class="sproj">{cp['project']} · {cp['nursery']}</div><div class="sband" aria-hidden="true"></div></div>'''
    return {"id": pid, "name": p["name"], "sheet": sheet, "sticker": sticker}

def entrance_art(lang):
    source_lang = "ar" if lang == "auto" else lang
    cp = COPY[source_lang]; qr = qr_svg(url(lang=lang if lang != "auto" else None), cp["entrance"] + " QR code")
    chars = "".join(f'<div class="char"><img src="img/{cid}.webp?v=20261208" alt=""></div>' for cid in ENTRANCE_CHARS)
    sheet = f'''<article class="sheet ent" aria-label="{cp['entrance']} sign">{BAND}
<div class="top"><div class="proj">{cp['project']}</div><div class="tag">{cp['tagline']}</div></div>
<div class="chars" aria-hidden="true">{chars}</div><div class="entcta">{cp['entranceCta']}</div>
<div class="mid" style="padding-top:0"><div class="qrwrap">{qr}<p class="qrcap">{cp['caption']}</p></div></div>{FOOT}{BAND}</article>'''
    sticker = f'''<div class="stk" aria-label="{cp['entrance']} sticker"><div class="sband" aria-hidden="true"></div>
<div class="smid"><div class="sqr">{qr}</div><div class="sname sm">{cp['entranceCta']}</div></div>
<div class="sproj">{cp['project']} · {cp['nursery']}</div><div class="sband" aria-hidden="true"></div></div>'''
    return {"id":"entrance", "name":cp["entrance"], "sheet":sheet, "sticker":sticker}

def list_item(pid, name, thumb=None):
    thumb = thumb or f'<img src="img/{pid}.webp?v=20261208" alt="" width="30" height="42" loading="lazy">'
    return f'''<li><label class="pick"><input type="checkbox" value="{pid}" checked>{thumb}<span class="nm">{name}</span></label>
<a class="dl" data-download="{pid}" href="qr/{pid}.svg" download="alula-qr-{pid}-auto.svg" aria-label="تحميل رمز {name} بصيغة SVG"><svg class="icon" viewBox="0 0 24 24" aria-hidden="true"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><path d="m7 10 5 5 5-5"/><path d="M12 15V3"/></svg>تحميل الرمز SVG</a></li>'''

def main():
    data = load_data(); plants_ar = sorted(data["ar"]["plants"], key=lambda p:p["n"])
    by_id = {l:{p["id"]:p for p in data[l]["plants"]} for l in LANGS}
    qrroot = ROOT / "qr"; qrroot.mkdir(exist_ok=True)
    # The original neutral URLs and paths remain byte-for-byte stable.
    targets = {"entrance":url()} | {p["id"]:url(p["id"]) for p in plants_ar}
    for pid,target in targets.items():
        (qrroot / f"{pid}.svg").write_text(qr_svg(target, pid, True), encoding="utf-8")
    for lang in LANGS:
        dest = qrroot / lang; dest.mkdir(exist_ok=True)
        localized = {"entrance":url(lang=lang)} | {p["id"]:url(p["id"],lang) for p in plants_ar}
        for pid,target in localized.items(): (dest / f"{pid}.svg").write_text(qr_svg(target,pid,True),encoding="utf-8")
    bundle = {lang:{"copy":COPY[lang],"items":[entrance_art(lang)]+[plant_art(by_id[lang][p["id"]],lang,p) for p in plants_ar]} for lang in LANGS}
    bundle["auto"] = {"copy":COPY["ar"],"items":[entrance_art("auto")]+[plant_art(p,"auto",p) for p in plants_ar]}
    (ROOT / "data/print-data.js").write_text("window.PRINT_DATA=" + json.dumps(bundle,ensure_ascii=False,separators=(",",":")) + ";\n",encoding="utf-8")
    ent_thumb = '<span class="ent"><svg class="icon" viewBox="0 0 24 24" aria-hidden="true"><path d="M7 20h10"/><path d="M10 20c5.5-2.5.8-6.4 3-10"/><path d="M9.5 9.4c1.1.8 1.8 2.2 2.3 3.7-2 .4-3.5.4-4.8-.3-1.2-.6-2.3-1.9-3-4.2 2.8-.5 4.4 0 5.5.8z"/><path d="M14.1 6a7 7 0 0 0-1.1 4c1.9-.1 3.3-.6 4.3-1.4 1-1 1.6-2.3 1.7-4.6-2.7.1-4 1-4.9 2z"/></svg></span>'
    rows = [list_item("entrance","لافتة المدخل العام",ent_thumb)] + [list_item(p["id"],escape(p["name"])) for p in plants_ar]
    tpl = (ROOT / "tools/print_template.html").read_text(encoding="utf-8")
    (ROOT / "print.html").write_text(tpl.replace("{{LIST_ITEMS}}","\n".join(rows)),encoding="utf-8")
    redirect = '''<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex">
<meta http-equiv="refresh" content="0;url=print.html?only=rosemary&amp;fmt=a5">
<title>لافتة الروزماري - حكايات الواحة</title>
<link rel="canonical" href="print.html?only=rosemary&amp;fmt=a5">
<script>location.replace('print.html?only=rosemary&fmt=a5');</script>
</head>
<body><p><a href="print.html?only=rosemary&amp;fmt=a5">افتح مركز الطباعة للافتة الروزماري</a></p></body>
</html>
'''
    (ROOT / "sign-rosemary.html").write_text(redirect,encoding="utf-8")
    print(f"built print.html and data/print-data.js; generated {len(targets)} neutral and {len(LANGS)*len(targets)} localized QR SVGs")

if __name__ == "__main__": main()
