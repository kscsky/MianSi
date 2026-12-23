# S08 如何设计支持断点恢复的 Agent 工作流
# 长耗时 Agent 工作流中途崩溃、发版重启或等待人工审批数小时，如何设计断点恢复（Durable Execution）？

NODES = ['parse', 'retrieve', 'notify_ops', 'report']
ckpt = {'run1': {'done': ['parse', 'retrieve'], 'next': 'notify_ops'}}
idemp_cache = {}
def side_effect_notify(key, calls):
    if key in idemp_cache: return idemp_cache[key], False
    calls.append(key)
    idemp_cache[key] = 'SENT_OK'
    return 'SENT_OK', True
def resume(run_id, calls):
    cur = ckpt[run_id]
    idx = NODES.index(cur['next'])
    for node in NODES[idx:]:
        if node == 'notify_ops':
            side_effect_notify(f'{run_id}:{node}', calls)
        cur['done'].append(node)
    return cur['done']
sent = []; first = resume('run1', sent); side_effect_notify('run1:notify_ops', sent)
print(first, sent)
