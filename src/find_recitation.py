"""Nomzod qiroatni topadi. Natija tekshirilmagan: egasi eshitib tasdiqlamaguncha videoga qo'shilmaydi."""
import numpy as np
import json, subprocess, urllib.request, urllib.parse, difflib, pathlib
from faster_whisper import WhisperModel
from verify import norm, load
ITEMS=['hadeethnabawi']
n=load('state.json')['next']
h=load(f'data/hadiths/{n:03d}.json'); want=norm(' '.join(s['ar'] for s in h['segments'])).split()
out=pathlib.Path('cand'); out.mkdir(exist_ok=True); report=[]
model=WhisperModel('medium',device='cpu',compute_type='int8')
for k,item in enumerate(ITEMS,1):
    info={'item':f'https://archive.org/details/{item}'}; report.append(info)
    try:
        meta=json.load(urllib.request.urlopen(f'https://archive.org/metadata/{item}',timeout=60))
        md=meta.get('metadata',{}); info.update(license=md.get('licenseurl'),creator=md.get('creator'))
        names=sorted(f['name'] for f in meta['files'] if f['name'].lower().endswith('.mp3') and ('بدء الوحي' in f['name'] or 'bad_al-wahy' in f['name'].lower()))
        if not names: info['error']='fayl topilmadi'; continue
        url=f'https://archive.org/download/{item}/'+urllib.parse.quote(names[0]); info['url']=url
        wav=f'/tmp/{k}.wav'
        subprocess.run(['ffmpeg','-v','error','-y','-t','420','-i',url,'-ac','1','-ar','16000',wav],check=True,timeout=900)
        pcm=np.frombuffer(open(wav,'rb').read()[44:],np.int16).astype(np.float32)/32768
        segs,_=model.transcribe(pcm,language='ar',word_timestamps=True,beam_size=5)
        words=[(w,x.start,x.end) for s in segs for x in s.words for w in norm(x.word).split()]
        def find(key,lo,hi):
            k=' '.join(key)
            sc=[(difflib.SequenceMatcher(None,k,' '.join(w for w,_,_ in words[i:i+len(key)])).ratio(),i) for i in range(lo,hi)]
            r,i=max(sc,key=lambda x:(x[0],-x[1])) if sc else (0,None)
            return i if r>=0.7 else None
        start=find(want[:4],0,len(words))
        if start is None: info['error']='matn topilmadi'; continue
        last=find(want[-3:],start+len(want)//2,min(len(words),start+len(want)+30))
        if last is None: info['error']='matn oxiri topilmadi'; continue
        span=words[start:last+3]; got=[w for w,_,_ in span]
        sm=difflib.SequenceMatcher(None,want,got)
        t0=max(0,span[0][1]-.15); t1=span[-1][2]+.35
        cuts=[]; lo=start+1
        for seg in h['segments'][1:]:
            i=find(norm(seg['ar']).split()[:3],lo,last+1)
            cuts.append(round(words[i][1]-t0-.05,2) if i is not None else None)
            if i is not None: lo=i+1
        info.update(match=round(sm.ratio(),3),heard=' '.join(got),start=round(t0,2),end=round(t1,2),cuts=cuts,clip=f'{k}.mp3')
        subprocess.run(['ffmpeg','-v','error','-y','-i',wav,'-ss',str(t0),'-to',str(t1),'-q:a','3',str(out/f'{k}.mp3')],check=True)
        # asl sifatda qirqilgan nusxa
        subprocess.run(['ffmpeg','-v','error','-y','-ss',str(t0),'-t',str(t1-t0),'-i',url,'-ac','1','-q:a','2',str(out/f'{k}.mp3')],check=True,timeout=900)
    except Exception as e: info['error']=type(e).__name__+': '+str(e)[:200]
    finally: (out/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=1),encoding='utf-8')
print(json.dumps(report,ensure_ascii=False,indent=1))
