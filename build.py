from pathlib import Path
import asyncio, hashlib, json, base64, sys, os, re, subprocess, time
import edge_tts
root=Path(__file__).resolve().parent
os.chdir(root)
cache=Path('.audio');cache.mkdir(exist_ok=True)
voice='zh-CN-XiaoxiaoNeural'
sem=asyncio.Semaphore(5)
def load():
    chapters=[]
    for f in sorted(Path('lessons').glob('*.txt')):
        for block in f.read_text('utf-8-sig').strip().split('\n\n'):
            head,*lines=block.strip().splitlines()
            tag,title,nodes=head.split('|')
            assert len(lines)==6,head
            scenes=[]
            for line in lines:
                cue,body=line.split('|')
                speech=(cue+'？' if len(scenes)>=3 else '')+body
                for a,b in [('？？','？'),('Hit@5','前五命中率'),('Recall@5','前五召回率'),('P95','百分之九十五分位数'),('IVFFlat','I V F Flat'),('HNSW','H N S W'),('MCP','M C P'),('RAG','R A G'),('P99','百分之九十九分位数'),('ReAct','Re Act'),('0.8','零点八'),('SHA-256','文件摘要'),('Top K','前 K 条')]:speech=speech.replace(a,b)
                scenes.append(dict(cue=cue,body=body,speech=speech))
            chapters.append(dict(tag=tag,title=title,nodes=nodes.split('/'),scenes=scenes))
    return chapters
def path(s):return cache/(hashlib.sha256((voice+s['speech']).encode()).hexdigest()[:16]+'.mp3')
async def gen(s):
    p=path(s)
    if p.exists():return
    async with sem:
        for i in range(3):
            try:
                t=p.with_suffix('.part')
                await asyncio.wait_for(edge_tts.Communicate(s['speech'],voice,rate='-4%',connect_timeout=38,receive_timeout=75).save(str(t)),118)
                assert t.stat().st_size>5000
                t.replace(p)
                print(len(list(cache.glob('*.mp3'))),s['cue'],flush=True);return
            except Exception as e:
                print(type(e).__name__,str(e)[:55],flush=True);await asyncio.sleep(2**i)
async def main():
    for i in range(500):
        data=load();scenes=[s for c in data for s in c['scenes']]
        await asyncio.gather(*(gen(s) for s in scenes))
        if 'watch' not in sys.argv or len(data)>=31 and all(path(s).exists() for s in scenes):break
        await asyncio.sleep(5)
    if 'watch' in sys.argv:return
    import walk,assemble,runpy
    await walk.watch()
    runpy.run_path("extend.py")
    assemble.assemble()
if __name__=='__main__':
    sys.modules['build']=sys.modules[__name__]
    asyncio.run(main())
