"""Faqat publish.yml dan, egasi tasdiqlagandan keyin ishlaydi. Qayta urinish yo'q."""
import json, os, sys, time, urllib.request, urllib.parse, pathlib
from verify import load, sha, ROOT
API='https://graph.instagram.com/v25.0'
def call(method,path,**params):
    params['access_token']=os.environ['IG_ACCESS_TOKEN']; q=urllib.parse.urlencode(params)
    req=urllib.request.Request(f'{API}/{path}?{q}' if method=='GET' else f'{API}/{path}',data=q.encode() if method=='POST' else None,method=method)
    with urllib.request.urlopen(req,timeout=60) as r: return json.load(r)
def save(st): (ROOT/'state.json').write_text(json.dumps(st,ensure_ascii=False,indent=1),encoding='utf-8')
def prepare():
    st=load('state.json'); p=st['pending']
    if not p or p['number']!=int(os.environ['NUMBER']) or not p['sha256'].startswith(os.environ['CODE']) or len(os.environ['CODE'])<8:
        raise SystemExit('Raqam yoki tasdiq kodi mos emas')
    if p.get('publishing'): raise SystemExit('Oldingi urinish noaniq: avval Instagramni qo\'lda tekshiring')
    today=time.strftime('%Y-%m-%d',time.gmtime())
    if any(x['date']==today for x in st['published']): raise SystemExit('Bugun video joylangan')
    if sha(ROOT/'out'/p['file'])!=p['sha256']: raise SystemExit('Video siz ko\'rgan fayl emas')
    p['publishing']=True; save(st)
def publish():
    st=load('state.json'); p=st['pending']; uid=os.environ['IG_USER_ID']
    url=f"https://github.com/{os.environ['GITHUB_REPOSITORY']}/releases/download/{p['tag']}/{p['file']}"
    c=call('POST',f'{uid}/media',media_type='REELS',video_url=url,caption=p['caption'],is_ai_generated='true')['id']
    for _ in range(60):
        s=call('GET',c,fields='status_code')['status_code']
        if s=='FINISHED': break
        if s in ('ERROR','EXPIRED'): raise SystemExit('Instagram videoni qabul qilmadi: '+s)
        time.sleep(10)
    else: raise SystemExit('Instagram javobi kechikdi')
    mid=call('POST',f'{uid}/media_publish',creation_id=c)['id']
    st['published'].append({'number':p['number'],'media_id':mid,'date':time.strftime('%Y-%m-%d',time.gmtime())})
    st['next']=p['number']+1; st['pending']=None; save(st)
    link=call('GET',mid,fields='permalink')['permalink']
    print('Havola:',link)
    if os.environ.get('GITHUB_STEP_SUMMARY'): pathlib.Path(os.environ['GITHUB_STEP_SUMMARY']).write_text('Joylandi: '+link)
{'prepare':prepare,'publish':publish}[sys.argv[1]]()
