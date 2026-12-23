# C03 Reflection 反思机制
# Reflection 机制是怎么提升输出质量的，什么时候会“越反思越差”？

def evaluate(draft):
    issues = []
    if '结论' not in draft: issues.append('缺少结论')
    if len(draft) < 12: issues.append('内容过短')
    return issues
def refine(draft, issues):
    if '缺少结论' in issues: draft += '；结论：可行。'
    if '内容过短' in issues: draft = '分析表明' + draft
    return draft
d0 = '延迟降低一半'
issues0 = evaluate(d0)
d1 = refine(d0, issues0)
issues1 = evaluate(d1)
print(d1, issues1)
