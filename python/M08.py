# M08 异构 Agent 协同（Codex + Claude Code + 人工验收契约）
# 怎么把 Codex、Claude Code 这类异构编码 Agent 和人类评审组合成一条稳健的交付流水线？

CONTRACT = {'owned': {'src/auth.py', 'tests/test_auth.py'}, 'require_tests': True}
def check_merge_gate(changed_files, tests_ok, peer_review_ok, human_ok):
    out_of_scope = set(changed_files) - CONTRACT['owned']
    if out_of_scope: return f'SCOPE_VIOLATION:{sorted(out_of_scope)}'
    if CONTRACT['require_tests'] and not tests_ok: return 'TESTS_FAILED'
    if not peer_review_ok: return 'REVIEW_BLOCKED'
    if not human_ok: return 'WAITING_HUMAN'
    return 'MERGE_READY'
g1 = check_merge_gate(['src/auth.py', 'src/pay.py'], True, True, True)
g2 = check_merge_gate(['src/auth.py'], True, True, False)
g3 = check_merge_gate(['src/auth.py', 'tests/test_auth.py'], True, True, True)
print(g1, g2, g3)
