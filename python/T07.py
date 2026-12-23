# T07 工具调用幂等、并发控制与参数纠错
# 网络抖动重试会不会把一笔款扣两次？并发调工具撞车或参数报错时怎么优雅恢复？

import hashlib, json
STORE, db = {}, {'balance': 100}
def make_key(run_id, step, tool, args):
    raw = json.dumps([run_id, step, tool, args], sort_keys=True)
    return hashlib.sha256(raw.encode()).hexdigest()[:12]
def charge(idem_key, amount):
    if idem_key in STORE: return STORE[idem_key], 'replayed'
    if amount <= 0: return {'error': 'amount must be > 0'}, 'bad_arg'
    db['balance'] -= amount
    res = {'ok': True, 'balance': db['balance']}
    STORE[idem_key] = res
    return res, 'executed'
k = make_key('r1', 3, 'charge', {'amount': 30})
r1, s1 = charge(k, 30)
r2, s2 = charge(k, 30)
print(s1, s2, db['balance'], r1 == r2)
