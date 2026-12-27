"""Tekshiruv: bittasi o'tmasa, video yasalmaydi (fail closed)."""
import hashlib, json, re, urllib.request, pathlib
ROOT=pathlib.Path(__file__).resolve().parent.parent
def load(p): return json.loads((ROOT/p).read_text(encoding='utf-8'))
def norm(s):
    s=re.sub(r'[\u0610-\u061a\u064b-\u065f\u0670\u06d6-\u06ed\u0640]','',s)
    s=s.translate(str.maketrans('أإآىة','اااﻱه')).replace('ﻱ','ي')
    return ' '.join(re.sub(r'[^\u0621-\u064a ]',' ',s).split())
def reference_text(n,cfg):
    url=cfg['reference_url'].format(n=n)
    with urllib.request.urlopen(url,timeout=30) as r: d=json.load(r)
    h=d['hadiths'][0]
    if int(h['hadithnumber'])!=n: raise SystemExit('Manbada raqam mos emas')
    return h['text']
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def check(n,cfg,test=False,preview=False):
    h=load(f'data/hadiths/{n:03d}.json')
    if h['number']!=n or h['book']!='Sahih al-Bukhari': raise SystemExit('Kitob yoki raqam xato')
    if test: return h,None
    ref=norm(reference_text(n,cfg)); matn=norm(' '.join(s['ar'] for s in h['segments']))
    if matn not in ref: raise SystemExit('Arabcha matn ikkinchi manbaga mos kelmadi')
    if norm(h['narrator_ar']) not in ref: raise SystemExit('Roviy manba matnida topilmadi')
    if preview: return h,None
    r=h['review']
    if not (r['approved'] and r['reviewer']): raise SystemExit('Matn va tarjimani inson hali tasdiqlamagan')
    a=load('data/audio_manifest.json').get(str(n))
    if not a or not all(a.get(k) for k in ('file','sha256','reciter','source_url','permission','verified_by')):
        raise SystemExit('Tekshirilgan qiroat yo\'q: audio_manifest.json ni to\'ldiring')
    f=ROOT/a['file']
    if sha(f)!=a['sha256']: raise SystemExit('Audio fayl tekshirilganidan keyin o\'zgargan')
    if len(a['cuts'])!=len(h['segments'])-1: raise SystemExit('cuts soni segmentlarga mos emas')
    return h,a
