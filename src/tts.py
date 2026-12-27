import json, os, urllib.request, subprocess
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
