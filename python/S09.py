# S09 如何设计高并发多角色 AI 客服系统
# 如何设计一个覆盖售前、售后、物流、投诉等多个角色的高并发 AI 客服系统，并平滑衔接人工坐席？

def route_cs(text, conf, sentiment, retries):
    if '投诉' in text or sentiment < -0.5 or retries >= 3 or conf < 0.75:
        return {'role': 'human', 'reason': 'escalate', 'summary': text[:20]}
    if any(k in text for k in ('快递', '物流', '运单')):
        return {'role': 'logistics', 'reason': 'intent', 'summary': ''}
    if any(k in text for k in ('退款', '退货', '换货')):
        return {'role': 'aftersales', 'reason': 'intent', 'summary': ''}
    return {'role': 'presales', 'reason': 'default', 'summary': ''}
r1 = route_cs('我的快递卡三天了', 0.92, 0.1, 0)
r2 = route_cs('再不处理我就投诉！', 0.90, -0.8, 2)
r3 = route_cs('这个怎么配', 0.61, 0.0, 1)
print(r1, r2, r3)
