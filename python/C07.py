# C07 行动与证据一致性
# 如何防止 Agent 编造“我已经帮你改好了”或者给出没有工具证据支撑的结论？

ledger = {
    'rcp_101': {'tool': 'cancel_order', 'status': 'ok', 'amount': '199'},
    'rcp_102': {'tool': 'refund', 'status': 'failed', 'amount': '199'},
}
claims = [
    {'text': '订单已取消', 'ref': 'rcp_101', 'expect_status': 'ok'},
    {'text': '退款已到账', 'ref': 'rcp_102', 'expect_status': 'ok'},
]
def verify(claims, ledger):
    bad = []
    for c in claims:
        rec = ledger.get(c['ref'])
        if not rec or rec['status'] != c['expect_status']:
            bad.append(c['text'])
    return bad
unverified = verify(claims, ledger)
print(unverified)
