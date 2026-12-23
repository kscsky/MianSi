# S01 如何设计企业级知识库问答系统
# 从文档接入、权限控制、检索生成到评测闭环，如何设计一套企业级知识库问答系统？

docs = [
    {'id': 'd1', 'dept': 'hr', 'ver': 2, 'score': 0.91},
    {'id': 'd2', 'dept': 'eng', 'ver': 1, 'score': 0.88},
    {'id': 'd3', 'dept': 'eng', 'ver': 3, 'score': 0.79},
    {'id': 'd4', 'dept': 'fin', 'ver': 1, 'score': 0.95},
]
def search_with_acl(user_depts, min_score=0.75, top_k=2):
    allowed = [d for d in docs if d['dept'] in user_depts]
    ranked = sorted(allowed, key=lambda x: x['score'], reverse=True)
    hits = [d for d in ranked if d['score'] >= min_score][:top_k]
    return {'hits': hits, 'refuse': len(hits) == 0}
eng_res = search_with_acl({'eng'})
sales_res = search_with_acl({'sales'})
print(eng_res, sales_res)
