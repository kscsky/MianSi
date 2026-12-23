from pathlib import Path
import os,base64,subprocess,json,re,sys
import build,walk
from concurrent.futures import ThreadPoolExecutor
def dur(p):
 x=subprocess.run([os.getenv('AGENT_STUDY_FFMPEG','ffmpeg'),'-hide_banner','-i',str(p)],capture_output=True).stderr.decode(errors='ignore')
 h,m,s=map(float,re.search(r'Duration: (\d+):(\d+):([\d.]+)',x).groups())
 return h*3600+m*60+s
def assemble():
 lessons=build.load();demo=walk.demos()
 assert len(lessons)==len(demo)==31
 files=[];scenes=[];folder=Path("python");folder.mkdir(exist_ok=True)
 for i,(c,d) in enumerate(zip(lessons,demo)):
    p=walk.audio(d)
    timing=json.loads(p.with_suffix('.json').read_text('utf8'))
    assert len(timing)==4,(d['name'],timing)
    for step,(at,words) in zip(d['steps'],timing):
        step['at']=at
    (folder/f"A{i+1:02}.py").write_text("# "+d['name']+"\n"+"\n".join(d['code'])+"\n",encoding="utf8")
    c['walk']=d
    c['scenes'].insert(2,dict(cue=d['name'],body=d['speech'],speech=d['speech']))
    for j,s in enumerate(c['scenes']):
        scenes.append(s);files.append(p if j==2 else build.path(s))
 assert all(p.exists() for p in files)
 with ThreadPoolExecutor(5) as pool:
    for s,p,dur_s in zip(scenes,files,pool.map(dur,files)):
        s.update(duration=dur_s,audio='data:audio/mpeg;base64,'+base64.b64encode(p.read_bytes()).decode())
 html=Path('template.html').read_text('utf-8-sig').replace('/*DATA*/',json.dumps(lessons,ensure_ascii=False).replace('</','<\\/'))
 Path('.build/next.html').write_text(html,encoding='utf8')
 Path('.build/next.html').replace('index.html')
 print(len(lessons),len(scenes),sum(s['duration'] for s in scenes))
if __name__=='__main__':assemble()

