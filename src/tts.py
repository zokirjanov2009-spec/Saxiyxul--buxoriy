import base64, json, os, urllib.request, subprocess
import numpy as np
SR=48000
def decode(path,tempo=1.0):
    raw=subprocess.run(['ffmpeg','-v','error','-i',str(path),'-af',f'atempo={tempo}','-f','s16le','-ac','1','-ar',str(SR),'-'],capture_output=True,check=True).stdout
    return np.frombuffer(raw,np.int16).astype(np.float32)/32768
def speak(text,cfg,path,test=False):
    if test:
        d=max(1.5,len(text)/15); return np.zeros(int(SR*d),np.float32)
    req=urllib.request.Request(
        f"https://api.elevenlabs.io/v1/text-to-speech/{os.environ.get('ELEVENLABS_VOICE_ID') or cfg['voice_id']}?output_format=mp3_44100_128",
        data=json.dumps({'text':text,'model_id':cfg['model_id'],'seed':cfg['seed'],'language_code':'uz'}).encode(),
        headers={'xi-api-key':os.environ['ELEVENLABS_API_KEY'],'Content-Type':'application/json'})
    with urllib.request.urlopen(req,timeout=120) as r: path.write_bytes(r.read())
    return decode(path,cfg['tempo'])

def trim(x,pad=0.08):
    loud=np.flatnonzero(np.abs(x)>0.008)
    if not len(loud): return x,0
    a=max(0,loud[0]-int(SR*pad)); return x[a:loud[-1]+int(SR*pad)],a
def speak_joined(texts,cfg,path):
    """Bir nechta jumlani yaxlit o'qitadi (ohang uzilmaydi) va vaqt belgilari bo'yicha bo'ladi."""
    spoken=[t.replace('o\u2018','o\u02bb').replace('g\u2018','g\u02bb') for t in texts]
    full=' '.join(spoken)
    req=urllib.request.Request(
        f"https://api.elevenlabs.io/v1/text-to-speech/{os.environ.get('ELEVENLABS_VOICE_ID') or cfg['voice_id']}/with-timestamps?output_format=mp3_44100_128",
        data=json.dumps({'text':full,'model_id':cfg['model_id'],'seed':cfg['seed'],'language_code':'uz'}).encode(),
        headers={'xi-api-key':os.environ['ELEVENLABS_API_KEY'],'Content-Type':'application/json'})
    with urllib.request.urlopen(req,timeout=180) as r: d=json.load(r)
    path.write_bytes(base64.b64decode(d['audio_base64']))
    al=d['alignment']
    if ''.join(al['characters'])!=full: raise SystemExit('Vaqt belgilari matnga mos emas')
    x,off=trim(decode(path,cfg['tempo'])); edges=[0]; pos=0
    for t in spoken[:-1]:
        pos+=len(t)+1
        mid=(al['character_end_times_seconds'][pos-2]+al['character_start_times_seconds'][pos])/2
        edges.append(min(len(x),max(edges[-1],int(mid/cfg['tempo']*SR)-off)))
    edges.append(len(x))
    return [x[edges[i]:edges[i+1]] for i in range(len(spoken))]
