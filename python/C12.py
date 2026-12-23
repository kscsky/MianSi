# C12 Agent 执行过程回放与断点恢复
# Agent 跑到第 8 步容器重启了，怎么做断点恢复（Resume）和时光机回放（Replay）？

checkpoints = []
def save_cp(step, state, parent=None):
    cp = {'cp_id': f'cp{step}', 'parent': parent, 'state': dict(state)}
    checkpoints.append(cp)
    return cp['cp_id']

s = {'step': 0, 'done': [], 'bal': 100}
c1 = save_cp(1, {**s, 'step': 1, 'done': ['fetch']})
c2 = save_cp(2, {**s, 'step': 2, 'done': ['fetch', 'calc'], 'bal': 80}, parent=c1)
# 模拟第 3 步崩溃后从最新 Checkpoint 恢复
latest = checkpoints[-1]
resumed = {**latest['state'], 'step': 3, 'done': latest['state']['done'] + ['notify']}
# 模拟回到 c1 分叉重跑另一条策略
fork = {**checkpoints[0]['state'], 'branch': 'vip_rule'}
print(latest['cp_id'], resumed['done'], fork)
