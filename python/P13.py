# P13 【Hot Potato】Go 状态机、结构化交接单、模型自检 vs 系统实测与人工验收
# 介绍你的个人项目 Hot Potato：为什么用 Go 状态机串联 Codex 和 Claude Code？为什么必须区分“模型自检”和“系统实测”？

# 教学示例：模拟 Hot Potato 交接单“模型自检 vs 系统实测”降级逻辑
existing_files = {'internal/fsm.go', 'README.md'}
handoff = {
    'from': 'codex', 'to': 'claude_code',
    'agent_claim': 'completed',
    'declared_files': ['internal/fsm.go', 'internal/verify.go'],
    'open_issues': ['需补单测'],
}
def verify_handoff(h, disk):
    verified = [f for f in h['declared_files'] if f in disk]
    missing = [f for f in h['declared_files'] if f not in disk]
    status = h['agent_claim'] if not missing else 'partial'
    issues = h['open_issues'] + [f'缺失文件: {m}' for m in missing]
    return {'status': status, 'verified_files': verified, 'open_issues': issues}
res = verify_handoff(handoff, existing_files)
print(res)
