# C02 ReAct 范式与决策闭环
# ReAct 的 Thought-Action-Observation 循环是怎么工作的，为什么比纯 CoT 更稳？

def run_tool(name, arg):
    db = {'beijing': '22C', 'shanghai': '26C'}
    return db.get(arg, 'not_found')

def mock_policy(history):
    if not history:
        return ('查北京天气', 'get_weather', 'beijing')
    return ('已有证据', 'finish', history[-1][2])

history = []
for step in range(4):
    thought, tool, arg = mock_policy(history)
    if tool == 'finish':
        final = f'北京天气是{arg}'
        break
    obs = run_tool(tool, arg)
    history.append((thought, tool, obs))
print(final, len(history))
