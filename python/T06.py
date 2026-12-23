# T06 工具权限传递、身份绑定与敏感脱敏
# 怎么防止大模型被提示词注入后越权调用工具，或把别人的敏感数据泄露出来？

import re
ORDERS = {'u1': {'phone': '13812345678', 'item': '键盘'},
          'u2': {'phone': '13987654321', 'item': '显示器'}}
def redact(text):
    return re.sub(r'1\d{2}(\d{4})(\d{4})', r'1**\1****', text)
def exec_get_order(session_ctx, llm_args):
    # 忽略 llm_args 里可能被注入伪造的 user_id，强制绑定会话身份
    uid = session_ctx['user_id']
    row = ORDERS.get(uid, {})
    if 'read:order' not in session_ctx['scopes']: return {'error': 'forbidden'}
    return {'item': row['item'], 'phone': redact(row['phone'])}
injected = {'user_id': 'u2'}
out = exec_get_order({'user_id': 'u1', 'scopes': {'read:order'}}, injected)
denied = exec_get_order({'user_id': 'u1', 'scopes': set()}, injected)
print(out, denied)
