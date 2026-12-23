import os,json,subprocess,sys,hashlib,asyncio,re,base64
from pathlib import Path
import edge_tts
os.chdir(Path(__file__).resolve().parent)
cache=Path('.audio')
def read(p):return Path(p).read_text('utf-8-sig')
def units():
    out=[]
    for p in sorted(Path('units').glob('*.txt')):
        for b in read(p).strip().split('\n\n'):
            fields,*rows=b.strip().splitlines()
            assert len(rows)==4,(p,fields[:20],len(rows))
            name,q,what,why,use,answer,q1,a1,q2,a2=fields.split('|')
            labels=[];steps=[];code=[];keys=[]
            for row in rows:
                label,line,s=row.split('~')
                labels.append(label)
                chunks=line.split(';;')
                key=chunks[-1].split('=')[0].strip()
                assert key.isidentifier(),(p,row)
                keys.append(key)
                steps.append(dict(start=len(code),end=len(code)+len(chunks)-1,text=s))
                code.extend(chunks)
            code.append('print('+keys[-1]+')')
            steps[-1]['end']+=1
            lines=[what,why,*[s['text'] for s in steps],use,q+'？'+answer,q1+'？'+a1,q2+'？'+a2]
            def norm(x):
                for a,b in [('Token','托肯'),('P95','九十五分位'),('P99','九十九分位'),('API','A P I'),('LLM','L L M'),('SSE','S S E'),('MCP','M C P'),('RAG','R A G'),('HNSW','H N S W'),('GPU','G P U'),('JSON','杰森'),('SQL','S Q L'),('ReAct','Re Act'),('KV','K V'),('BM25','B M 二十五'),('LoRA','洛拉')]:x=x.replace(a,b)
                return re.sub('[。？！；]','，',x.strip('。？！；，'))+'。'
            speech=''.join(map(norm,lines));key=hashlib.sha256(speech.encode()).hexdigest()[:16]
            out.append(dict(tag=name,title=q+'？',nodes=labels,keys=keys,key=key,lines=lines,say=speech,walk=dict(name=name+' · Python 推演',steps=steps,code=code),scenes=[dict(cue=t,body=v+'。',speech=(t+'？' if i>=4 else '')+v+'。') for i,(t,v) in enumerate([(name+' · 从问题入手',what),('背后的机制',why),(name+' · 代码推演','。'.join(lines[2:6])),('落地与验证',use),(q,answer),(q1,a1),(q2,a2)])]))
    return out
def check(d):
    ns={};values=[]
    for s,k in zip(d['walk']['steps'],d['keys']):
        block=d['walk']['code'][s['start']:s['end']+1]
        if block[-1].startswith('print('):block=block[:-1]
        exec('\n'.join(block),ns)
        s['value']=str(ns[k]);values.append(s['value'])
    return values
def mp(d):return cache/('unit-'+d['key']+'.mp3')
def ok(d):return mp(d).exists() and mp(d).with_suffix('.json').exists()
sem=asyncio.Semaphore(4)
async def voice(d):
    if ok(d):return
    async with sem:
        p=mp(d);tmp=p.with_suffix('.part');timing=[]
        try:
            with tmp.open('wb') as f:
                async for v in edge_tts.Communicate(d['say'],'zh-CN-XiaoxiaoNeural',rate='-4%',connect_timeout=25,receive_timeout=65).stream():
                    if v['type']=='audio':f.write(v['data'])
                    elif v['type']=='SentenceBoundary':timing.append([v['offset']/1e7,v['duration']/1e7,v['text']])
            assert tmp.stat().st_size>20000
            tmp.replace(p)
            p.with_suffix('.json').write_text(json.dumps(timing,ensure_ascii=False),encoding='utf8')
            print(d['tag'],len(timing),p.stat().st_size//6000,flush=True)
        except Exception as e:print(d['tag'],type(e).__name__,str(e)[:50],flush=True)
async def watch():
    for _ in range(750):
        try:ds=units()
        except Exception as e:print(repr(e),flush=True);await asyncio.sleep(6);continue
        await asyncio.gather(*(voice(d) for d in ds))
        if len(ds)==68 and all(map(ok,ds)):return
        await asyncio.sleep(5)
if __name__=='__main__':
    if 'watch' in sys.argv:asyncio.run(watch())
    else:
        ds=units()
        for i,d in enumerate(ds,32):
            try:v=check(d)
            except Exception:print(i,d['tag']);raise
            if ok(d) and len(json.loads(read(mp(d).with_suffix('.json'))))!=10:print('timing',i)
        print(len(ds),'lessons',sum(map(ok,ds)),'voiced')

