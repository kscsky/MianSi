# S05 如何设计自动化运维 Agent
# 如何设计一个面向线上故障排查与自愈的 AIOps 自动化运维 Agent？

RUNBOOK = {
    'query_logs': {'risk': 'low', 'auto': True},
    'clear_local_cache': {'risk': 'medium', 'auto': False},
    'rollback_release': {'risk': 'high', 'auto': False},
}
def decide_action(action, env, approved=False):
    meta = RUNBOOK.get(action)
    if not meta:
        return 'BLOCK_UNKNOWN'
    if meta['auto']:
        return 'AUTO_EXEC'
    if env == 'prod' and not approved:
        return 'WAIT_HUMAN_APPROVAL'
    return 'EXEC_WITH_ROLLBACK_HOOK'
r1 = decide_action('query_logs', 'prod')
r2 = decide_action('rollback_release', 'prod', False)
r3 = decide_action('rollback_release', 'prod', True)
print(r1, r2, r3)
