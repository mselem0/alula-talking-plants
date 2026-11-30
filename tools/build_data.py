#!/usr/bin/env python3
"""Build localized plant records and transcript timings for the static site."""
import json, re, subprocess, unicodedata
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
PROJECT = ROOT.parent
NOISE, MIN_DUR, LEAD = "-35dB", 0.25, 0.06
LANGS = ("ar", "en", "fr", "zh")
NAMES = {
"welcome": ["الترحيب", "Welcome", "Accueil", "欢迎"],
"date-palm": ["النخلة – البرني", "Date Palm – Barni", "Palmier dattier – Barni", "椰枣树（巴尔尼）"],
"fig": ["التين المحلي", "Local Fig", "Figuier local", "本地无花果"],
"mango": ["المانجو", "Mango", "Manguier", "芒果"],
"navel-orange": ["البرتقال أبو سُرّة", "Navel Orange", "Orange navel", "脐橙"],
"citron": ["الأترج", "Citron", "Cédrat", "香橼"],
"sweet-lemon": ["الليمون الحلو", "Sweet Lemon", "Citron doux", "甜柠檬"],
"saffron": ["الزعفران", "Saffron", "Safran", "藏红花"],
"tomato": ["الطماطم", "Tomato", "Tomate", "番茄"],
"hot-pepper": ["الفلفل الحار", "Hot Pepper", "Piment", "辣椒"],
"rosemary": ["إكليل الجبل (الروزماري)", "Rosemary", "Romarin", "迷迭香"],
"moringa": ["البان (المورينجا العربية)", "Peregrina – Arabian Moringa", "Peregrina – Moringa d'Arabie", "佩雷格里纳 / 阿拉伯辣木"],
"grapevine": ["العنب", "Grapevine", "Vigne", "葡萄藤"],
"seedlings": ["شتلات الخضار", "Vegetable Seedlings", "Plants de légumes", "蔬菜幼苗"],
"henna": ["الحنّاء", "Henna", "Henné", "海娜"],
"hibiscus": ["الكركديه", "Hibiscus – Roselle", "Hibiscus – Roselle", "洛神花 / 玫瑰茄"]}
ORDER = list(NAMES)
def split_phrases(text):
    # Keep each delimiter with its phrase, including doubled ellipses and ASCII punctuation.
    parts = re.findall(r"[^.!?,;:،؟؛。！？，；：]+[.!?,;:،؟؛。！？，；：]*", text)
    return [p.strip() for p in parts if re.search(r"\w", p)]
def weight(p): return len([c for c in p if c.isalpha() and unicodedata.category(c) != "Mn"]) or 1
def duration(f):
    r=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(f)],capture_output=True,text=True,check=True)
    return float(r.stdout.strip())
def silences(f,dur):
    r=subprocess.run(["ffmpeg","-nostats","-i",str(f),"-af",f"silencedetect=noise={NOISE}:d={MIN_DUR}","-f","null","-"],capture_output=True,text=True)
    starts=[float(x) for x in re.findall(r"silence_start: ([\d.]+)",r.stderr)]
    ends=[float(x) for x in re.findall(r"silence_end: ([\d.]+)",r.stderr)]
    return [(s, ends[i] if i<len(ends) else dur) for i,s in enumerate(starts) if s>=0.15 and (ends[i] if i<len(ends) else dur)<dur-0.05]
def align(phrases,sil,dur):
    k=len(phrases)
    if k<=1:return [0.0]
    w=[weight(p) for p in phrases]; total=sum(w); exp=[]; c=0
    for x in w[:-1]: c+=x; exp.append(dur*c/total)
    resume=[max(0.0,e-LEAD) for _,e in sil]
    # Dynamic programming assigns silence resumes to the closest expected text
    # boundary while allowing boundaries to fall back to their proportional time.
    # This avoids greedy choices consuming a silence needed by a later boundary.
    n=len(resume); inf=float("inf")
    penalty=max(0.2,dur*0.04)
    dp=[[0.0]*(n+1) for _ in range(k)]
    action=[["unmatched"]*(n+1) for _ in range(k)]
    for i in range(1,k):
        dp[i][0]=dp[i-1][0]+penalty
    for j in range(1,n+1):
        for i in range(1,k):
            choices=[(dp[i][j-1],"skip"), (dp[i-1][j]+penalty,"unmatched"),
                     (dp[i-1][j-1]+abs(exp[i-1]-resume[j-1]),"match")]
            dp[i][j],action[i][j]=min(choices,key=lambda x:x[0])
    matched={}; i=k-1; j=n
    while i>0:
        move=action[i][j]
        if move=="match": matched[i-1]=resume[j-1]; i-=1; j-=1
        elif move=="unmatched": i-=1
        else: j-=1
    raw=[0.0]+[matched.get(i,t) for i,t in enumerate(exp)]
    # Enforce a feasible positive gap and leave room after the final phrase start.
    step=min(0.15, max(1e-6, dur/(2*k)))
    out=[0.0]
    for index,value in enumerate(raw[1:], start=1):
        upper=max(out[-1]+step, dur-step*(k-1-index)-min(1e-6,dur/(4*k)))
        out.append(min(upper,max(value,out[-1]+step)))
    return out
def load_scripts(lang):
    rows=json.loads((ROOT/"tools"/("scripts.json" if lang=="ar" else f"{lang}_scripts.json")).read_text(encoding="utf-8"))
    out={e["id"]:e["script"] for e in rows}
    return out
def main():
    meta=json.loads((ROOT/"tools/plants_meta.json").read_text(encoding="utf-8")); all_data={}
    for lang in LANGS:
        scripts=load_scripts(lang); items=[]
        missing=set(ORDER)-set(scripts)
        if missing: raise SystemExit(f"{lang}: missing scripts {sorted(missing)}")
        for n,pid in enumerate(ORDER):
            audio=ROOT/"audio"/lang/f"{pid}.mp3"
            if not audio.is_file(): raise SystemExit(f"missing audio: {audio}")
            dur=duration(audio); phrases=split_phrases(scripts[pid]); starts=align(phrases,silences(audio,dur),dur)
            rec={"id":pid,"n":n,"name":NAMES[pid][LANGS.index(lang)],"audio":f"audio/{lang}/{pid}.mp3","duration":round(dur,2),"script":scripts[pid],"phrases":[{"t":t,"s":round(s,2)} for t,s in zip(phrases,starts)]}
            m=meta.get(pid,{})
            if m.get("sci"): rec["sci"]=m["sci"]
            if m.get("image"): rec["image"]=m["image"]
            video=ROOT/"video"/lang/f"{pid}.mp4"
            if video.is_file(): rec["video"]=f"video/{lang}/{pid}.mp4"
            mobile_video=ROOT/"video"/lang/f"{pid}-mobile.mp4"
            if mobile_video.is_file(): rec["videoMobile"]=f"video/{lang}/{pid}-mobile.mp4"
            items.append(rec)
        all_data[lang]={"welcome":items[0],"plants":items[1:]}
        print(f"{lang}: {len(items)} entries, {sum(bool(i.get('video')) for i in items)} videos")
    js="/* Generated by tools/build_data.py. */\nwindow.PLANTS_BY_LANG = "+json.dumps(all_data,ensure_ascii=False,indent=1)+";\n"
    (ROOT/"data/plants.js").write_text(js,encoding="utf-8")
if __name__=="__main__":main()
