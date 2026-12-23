# M05 LangGraph、AutoGen、CrewAI、MetaGPT 横向选型
# LangGraph、AutoGen、CrewAI、MetaGPT 四个框架核心差异是什么，企业生产怎么选型？

FRAMEWORKS = [
    {'name': 'LangGraph', 'control': 5, 'persist': 5, 'ease': 3, 'sop': 3},
    {'name': 'AutoGen',   'control': 3, 'persist': 3, 'ease': 4, 'sop': 3},
    {'name': 'CrewAI',    'control': 3, 'persist': 2, 'ease': 5, 'sop': 4},
    {'name': 'MetaGPT',   'control': 4, 'persist': 2, 'ease': 3, 'sop': 5},
]
def pick(weights):
    scored = [(sum(f[k]*w for k, w in weights.items()), f['name']) for f in FRAMEWORKS]
    return sorted(scored, reverse=True)
prod = pick({'control': 0.5, 'persist': 0.4, 'ease': 0.1})
poc = pick({'ease': 0.6, 'sop': 0.3, 'control': 0.1})
print(prod[0], poc[0])
