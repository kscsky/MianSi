# P02 【ERP 问答】群排查 ReAct 循环怎么设计、怎么停下来？
# 在做疑似故障排查时，ReAct 循环怎么设计？怎么防止它一直查日志停不下来？

# 教学示例：带最大步数与重复检测的有界 ReAct 循环
actions = [('log', 'E502'), ('code', 'pay.py'), ('log', 'E502')]
def run_react(plan, max_steps=4):
    seen, trace = set(), []
    for step, act in enumerate(plan, 1):
        if step > max_steps:
            return {'stop': 'MAX_STEPS', 'trace': trace}
        if act in seen:
            return {'stop': 'REPEAT_CALL', 'trace': trace}
        seen.add(act)
        trace.append(act)
    return {'stop': 'RESOLVED', 'trace': trace}
res = run_react(actions)
print(res)
