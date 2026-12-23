# P01 【ERP 问答】为什么企微群咨询助手用 LangGraph 而不是普通函数？
# 你做的企微群咨询助手，为什么选择 LangGraph 编排，直接写几个 Python 函数 if/else 不行吗？

# 教学示例：模拟企微群助手的 LangGraph 条件路由
def route_after_intent(state):
    if state['intent'] == 'common_op' and state['conf'] >= 0.8:
        return 'direct_reply'
    if state['intent'] == 'suspected_bug' and state['steps'] < 3:
        return 'mcp_investigate'
    if state['conf'] < 0.8:
        return 'handoff_human'
    return 'direct_reply'
s1 = {'intent': 'common_op', 'conf': 0.91, 'steps': 0}
s2 = {'intent': 'suspected_bug', 'conf': 0.85, 'steps': 1}
s3 = {'intent': 'suspected_bug', 'conf': 0.62, 'steps': 3}
out = [route_after_intent(s) for s in (s1, s2, s3)]
print(out)
