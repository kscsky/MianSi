# P11 【ERP 问答】用历史咨询建评测集（Hit@5/Recall@5），如何区分三类错误？
# 你说用历史咨询建了评测集、看 Hit@5 和 Recall@5，怎么区分“知识缺失、检索遗漏、生成错误”这三类错误？

# 教学示例：计算 Hit@5 / Recall@5 并做三类错误归因
cases = [
    {'gold': set(),         'top5': ['c1'],       'ans_ok': False},
    {'gold': {'c2', 'c3'},  'top5': ['c2', 'c9'], 'ans_ok': False},
    {'gold': {'c4'},        'top5': ['c4', 'c8'], 'ans_ok': False},
    {'gold': {'c5', 'c6'},  'top5': ['c5', 'c6'], 'ans_ok': True},
]
def classify(c):
    if c['ans_ok']: return 'PASS'
    if not c['gold']: return 'KB_MISSING'
    if not c['gold'].issubset(set(c['top5'])): return 'RETRIEVAL_MISS'
    return 'GEN_ERROR'
in_kb = [c for c in cases if c['gold']]
hit5 = round(sum(bool(c['gold'] & set(c['top5'])) for c in in_kb) / len(in_kb), 2)
rec5 = round(sum(len(c['gold'] & set(c['top5'])) / len(c['gold']) for c in in_kb) / len(in_kb), 2)
triage = [classify(c) for c in cases]
print(hit5, rec5, triage)
