# P12 【ERP 问答】置信度低于 0.8 转人工：阈值怎么定、30%+ 指标怎么算？
# 简历里写了置信度低于 0.8 转人工、复用历史解答直接回复 30%+ 重复问题——0.8 阈值怎么定？30%+ 的分子分母口径是什么？

# 教学示例（非真实线上数）：扫描阈值权衡直回率与错答率
samples = [
    (0.95, True), (0.91, True), (0.86, True), (0.82, True),
    (0.78, False), (0.72, True), (0.65, False), (0.55, False),
]
def eval_tau(tau):
    auto = [ok for s, ok in samples if s >= tau]
    cov = round(len(auto) / len(samples), 2)
    err = round(1 - sum(auto) / len(auto), 2) if auto else 0.0
    return {'tau': tau, 'coverage': cov, 'auto_err': err, 'handoff': round(1 - cov, 2)}
res = [eval_tau(t) for t in (0.7, 0.8, 0.9)]
print(res)
