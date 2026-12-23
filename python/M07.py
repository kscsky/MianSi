# M07 Human-in-the-Loop（HITL）审批流与中断恢复
# 高危操作要停下来等人工审批——人可能 2 小时后才点通过，怎么做到不占线程还能原样恢复执行？

import hashlib, json
DB = {}
digest = lambda a: hashlib.sha256(json.dumps(a, sort_keys=True).encode()).hexdigest()[:10]
def pause(run_id, action):
    DB[run_id] = {'status': 'WAITING', 'action': action, 'hash': digest(action)}
    return DB[run_id]
def resume(run_id, decision, shown_hash, actor):
    cp = DB[run_id]
    if cp['status'] != 'WAITING': return 'ALREADY_HANDLED'
    if shown_hash != cp['hash']: return 'HASH_MISMATCH'
    cp['status'] = 'EXECUTED' if decision == 'APPROVE' else 'REJECTED'
    cp['actor'] = actor
    return cp['status']
cp = pause('run-7', {'tool': 'refund', 'amount': 500})
bad = resume('run-7', 'APPROVE', 'deadbeef00', 'boss')
ok = resume('run-7', 'APPROVE', cp['hash'], 'boss')
dup = resume('run-7', 'APPROVE', cp['hash'], 'boss')
print(bad, ok, dup)
