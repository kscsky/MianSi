import os,sys,asyncio,re,json,hashlib,subprocess
from pathlib import Path
import build,edge_tts
os.chdir(build.root)
def demos():
    out=[]
    for src in sorted(Path('examples').glob('*.txt')):
        for demo in src.read_text('utf-8-sig').strip().split('\n\n'):
            name,*rows=demo.splitlines()
            code=[];steps=[];run=[];first=0
            for line in rows:
                a,*rest=line.split(' ## ')
                code.append(a);run.append(a)
                if rest:
                    expr,description=rest
                    steps.append(dict(start=first,end=len(code)-1,text=description))
                    first=len(code)
                    run.append('snapshots.append(str('+expr+'))')
            assert len(steps)==4 and first==len(code),name
            simple='\n'.join(code)
            exe='import json\nsnapshots=[]\n'+'\n'.join(run)+'\nprint(json.dumps(snapshots))'
            env=dict(os.environ,PYTHONIOENCODING='utf-8')
            res=subprocess.check_output([sys.executable,'-c',exe],env=env,encoding='utf-8',timeout=10).splitlines()
            vals=json.loads(res[-1])
            for s,v in zip(steps,vals):s['value']=v
            text=''.join(s['text']+'。' for s in steps)
            key=hashlib.sha256(text.encode()).hexdigest()[:12]
            out.append(dict(name=name,code=code,steps=steps,speech=text,key=key))
    return out
def audio(d):return build.cache/('walk-'+d['key']+'.mp3')
async def gen(d):
    p=audio(d)
    if p.exists() and p.with_suffix('.json').exists():return
    async with build.sem:
        times=[]
        try:
            tmp=p.with_suffix('.part')
            with tmp.open('wb') as f:
                async for chunk in edge_tts.Communicate(d['speech'],build.voice,rate='-4%',connect_timeout=25,receive_timeout=45).stream():
                    if chunk['type']=='audio':f.write(chunk['data'])
                    elif chunk['type']=='SentenceBoundary':times.append([chunk['offset']/1e7,chunk['text']])
            assert tmp.stat().st_size>10000
            tmp.replace(p)
            p.with_suffix('.json').write_text(json.dumps(times,ensure_ascii=False),encoding='utf8')
            print(d['name'],len(times),flush=True)
        except Exception as e:print(type(e).__name__,flush=True)
async def watch():
    build.sem=asyncio.Semaphore(3)
    for i in range(150):
        demoset=demos()
        if 'test' in sys.argv:
            print([(d['name'],max(len(l) for l in d['code']),[x['value'] for x in d['steps']]) for d in demoset]);return
        if len(demoset)!=31:raise ValueError('expected 31 demos')
        await asyncio.gather(*(gen(d) for d in demoset))
        if len(demoset)==31 and all(audio(d).exists() for d in demoset):return
        await asyncio.sleep(8)
if __name__=='__main__':asyncio.run(watch())
