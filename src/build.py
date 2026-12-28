import json, sys, pathlib
import numpy as np
from verify import load, check, sha, ROOT
from tts import speak, speak_joined, decode, SR
from render import render
def main():
    test='--test' in sys.argv; preview='--preview' in sys.argv
    cfg=load('config.json'); st=load('state.json'); n=st['next']
    if st['pending'] and not (test or preview): return print('Tasdiq kutilayotgan video bor, yangi video yasalmaydi')
    h,a=check(n,cfg,test,preview)
    out=ROOT/'out'; out.mkdir(exist_ok=True)
    audio=[np.zeros(int(SR*.15),np.float32)]; events=[]; t=.15
    def add(x,kind,texts,gap=.35):
        nonlocal t
        audio.extend([x,np.zeros(int(SR*gap),np.float32)]); d=len(x)/SR+gap
        events.append((0 if not events else t,t+d,kind,texts)); t+=d
    def say(i,s): return speak(s,cfg,out/f'{n:03d}-{i}.mp3',test)
    def joined(i,texts):
        if test: return [say(f'{i}{k}',s) for k,s in enumerate(texts)]
        return speak_joined(texts,cfg,out/f'{n:03d}-{i}.mp3')
    hook,topic,intro=joined('bosh',[h['hook'],'Bugungi mavzu: '+h['topic']+'.',h['intro_uz']])
    add(hook,'hook',[('big',h['hook'])],0); add(topic,'book',[('big',h['topic'].upper())],0); add(intro,'book',[('body',h['intro_uz'])],.25)
    segs=h['segments']; kinds=['rosette','dunes','rosette']
    if test or preview: recit=[np.zeros(int(SR*len(s['ar'])/17),np.float32) for s in segs]  # o'qish uchun jimlik
    else:
        full=decode(ROOT/a['file']); edges=[0]+[int(c*SR) for c in a['cuts']]+[len(full)]
        recit=[full[edges[i]:edges[i+1]] for i in range(len(segs))]
    cand=ROOT/f'audio/arabic/{n:03d}-nomzod.mp3'
    if preview and cand.exists():
        c=[r for r in load(f'data/qiroat_nomzod_{n:03d}.json') if 'clip' in r][0]['cuts']
        full=decode(cand); full*=min(4,0.11/max(1e-4,float(np.sqrt((full**2).mean())))); edges=[0]+[int(v*SR) for v in c]+[len(full)]
        recit=[full[edges[i]:edges[i+1]] for i in range(len(segs))]
    for i,(s,x) in enumerate(zip(segs,recit)):
        add(x,kinds[i%3],[('ar',s['ar'])],.35 if i==len(segs)-1 else 0)
    uz=joined('tarjima',[s['uz'] for s in segs])
    for i,(s_,x) in enumerate(zip(segs,uz)):
        add(x,kinds[i%3],[('ar',s_['ar']),('uz',s_['uz'])],.3 if i==len(segs)-1 else 0)
    src=f'Sahih al-Buxoriy, {n}-hadis'
    summ,q,sx=joined('yakun',[h['summary'],h['question'],src+'.'])
    add(summ,'paths',[('body',h['summary'])],0); add(q,'end',[('body',h['question'])],0)
    add(sx,'end',[('body',h['question']),('source',src+'\nRoviy: '+h['narrator_uz'].split(' roziyallohu')[0]),('brand','Sahih Hadislar')],2.2)
    if t<20: audio.append(np.zeros(int(SR*(20-t)),np.float32)); e=events[-1]; events[-1]=(e[0],20,e[2],e[3]); t=20
    video=out/f"buxoriy-{n:03d}{'-test' if test else '-qoralama' if preview else ''}.mp4"
    render(h,events,np.concatenate(audio),t,video,test,'SINOV - OVOZSIZ' if test else ('' if (ROOT/'.github/clean').exists() else 'TEKSHIRUV UCHUN - QIROAT TASDIQLANMAGAN') if preview else '')
    if preview: return print('Qoralama tayyor:',video,round(t,1),'s')
    if test: return print('SINOV tayyor:',video,round(t,1),'s')
    caption=f"Sahih al-Buxoriy, {n}-hadis.\nRoviy: {h['narrator_uz']}.\nQiroat: {a['reciter']}. O'zbekcha ovoz: sun'iy intellekt.\n\n{h['hashtags']}"
    st['pending']={'number':n,'sha256':sha(video),'caption':caption,'tag':f'hadis-{n:03d}-{sha(video)[:8]}','file':video.name}
    (ROOT/'state.json').write_text(json.dumps(st,ensure_ascii=False,indent=1),encoding='utf-8')
main()
