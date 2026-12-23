# C09 Agent 长期记忆的数据库设计
# 给多租户 Agent 设计长期记忆存储，表结构和索引怎么设计？

from math import exp
rows = [
    {'id': 1, 'tenant': 't1', 'status': 'active', 'sim': 0.82, 'age_d': 2, 'imp': 0.9},
    {'id': 2, 'tenant': 't1', 'status': 'superseded', 'sim': 0.95, 'age_d': 40, 'imp': 0.8},
    {'id': 3, 'tenant': 't2', 'status': 'active', 'sim': 0.99, 'age_d': 1, 'imp': 1.0},
    {'id': 4, 'tenant': 't1', 'status': 'active', 'sim': 0.78, 'age_d': 1, 'imp': 0.6},
]
def recall(rows, tenant, lam=0.05):
    valid = [r for r in rows if r['tenant'] == tenant and r['status'] == 'active']
    for r in valid:
        r['score'] = round(0.6*r['sim'] + 0.25*exp(-lam*r['age_d']) + 0.15*r['imp'], 3)
    return sorted(valid, key=lambda x: x['score'], reverse=True)
top = recall(rows, 't1')
print([(r['id'], r['score']) for r in top])
