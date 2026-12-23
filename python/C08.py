# C08 Agent 记忆分层：短期状态与长期记忆
# Agent 的记忆一般怎么分层？工作记忆、情景记忆、语义记忆、程序记忆有什么区别？

memory = {
    'working': ['用户：帮我订明早去上海的机票'],
    'episodic': [{'ts': '2026-01', 'event': '上次改签东航 MU5101'}],
    'semantic': {'seat_pref': '靠窗', 'city': '北京'},
    'procedural': {'book_flight': '先查预算→校验身份证→待用户确认'},
}
def build_context(mem, intent):
    return {
        'sop': mem['procedural'].get(intent),
        'profile': mem['semantic'],
        'recent_ep': mem['episodic'][-1]['event'],
        'window': mem['working'][-3:],
    }
ctx = build_context(memory, 'book_flight')
print(list(ctx.keys()))
