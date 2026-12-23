# M03 多 Agent 通信协议与结构化交接单
# 多 Agent 之间怎么通信才不会越聊越歪？一份生产级“结构化交接单”应该包含哪些字段？

REQUIRED = ('task_id', 'goal', 'acceptance', 'facts', 'budget_left')
def make_handoff(task_id, goal, acceptance, facts, artifacts, risks, budget):
    return {'task_id': task_id, 'goal': goal, 'acceptance': acceptance,
            'facts': facts, 'artifacts': artifacts, 'risks': risks,
            'budget_left': budget}
def validate_handoff(msg):
    missing = [k for k in REQUIRED if k not in msg or msg[k] in (None, '')]
    if msg.get('budget_left', 0) <= 0: return 'budget_exhausted'
    return 'ok' if not missing else f'missing:{missing}'
h1 = make_handoff('T-9', '修复超时', ['单测全过'], [{'k': 'p99', 'v': '4.2s', 'ref': 'log://1'}],
                  ['patch://diff-9'], ['未验证高并发'], 3)
h2 = make_handoff('T-10', '', ['ok'], [], [], [], 2)
print(validate_handoff(h1), validate_handoff(h2))
