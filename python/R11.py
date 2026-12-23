# R11 Query Rewrite、HyDE 与 Multi-Query
# 用户提问口语化、有省略指代或太抽象时，怎么在检索前改造 Query？

def rewrite(history, q):
    if '它' in q and history:
        subj = history[-1]
        return q.replace('它', subj)
    return q
def multi_query(q):
    return [q, f'{q} 申请条件', f'{q} 常见限制']
def hyde_blend(orig_vec, hyp_vec, alpha=0.5):
    return [round(alpha*a + (1-alpha)*b, 3) for a, b in zip(orig_vec, hyp_vec)]

rq = rewrite(['企业差旅高铁二等座'], '它怎么报销？')
mq = multi_query(rq)
hv = hyde_blend([0.2, 0.8], [0.6, 0.6], alpha=0.4)
print(rq, mq, hv)
