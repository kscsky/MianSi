# R03 语料去噪、清洗与近重复消重
# 知识库里存在大量网页模板噪声和高度相似的旧版本文档，怎么清洗消重？

def shingles(text, k=3):
    t = ''.join(text.split())
    return {t[i:i+k] for i in range(max(1, len(t)-k+1))}
def jaccard(a, b):
    sa, sb = shingles(a), shingles(b)
    return round(len(sa & sb) / len(sa | sb), 3)
docs = [
    {'id': 'v1', 'ts': 2024, 'text': '年假按司龄计算满一年享受五天带薪年假'},
    {'id': 'v2', 'ts': 2026, 'text': '年假按司龄计算满一年享受五天带薪年假。'},
    {'id': 'other', 'ts': 2025, 'text': '差旅住宿一线城市每日上限六百元'},
]
sim_12 = jaccard(docs[0]['text'], docs[1]['text'])
sim_13 = jaccard(docs[0]['text'], docs[2]['text'])
kept = [d['id'] for d in sorted(docs, key=lambda x: -x['ts']) if d['id'] != 'v1']
print(sim_12, sim_13, kept)
