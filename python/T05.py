# T05 Skills 封装与百级工具按需加载
# 当系统接入上百个 MCP 工具时，全塞给模型会爆 Token 还会选错，Skills 封装和按需加载怎么设计？

SKILLS = {
    'sql_audit': {'desc': '慢查询与索引分析', 'tokens': 1200, 'tags': {'sql', '慢查询', '索引'}},
    'k8s_ops': {'desc': 'Pod 崩溃与日志排查', 'tokens': 1400, 'tags': {'pod', 'k8s', '崩溃'}},
    'expense': {'desc': '差旅报销审批规则', 'tokens': 1100, 'tags': {'报销', '发票', '差旅'}},
}
full_cost = sum(v['tokens'] for v in SKILLS.values())
catalog_cost = len(SKILLS) * 30
def load_skill(query):
    hits = [k for k, v in SKILLS.items() if any(t in query for t in v['tags'])]
    return hits, catalog_cost + sum(SKILLS[k]['tokens'] for k in hits)
hits, active_cost = load_skill('帮我排查线上 pod 崩溃原因')
saved = round(1 - active_cost / full_cost, 2)
print(hits, active_cost, full_cost, saved)
