# T04 A2A 协议与 MCP 的区别及协同方式
# 有了 MCP 为什么还要有 A2A？两者分别解决什么问题，线上系统里怎么协同？

CARD = {'name': 'BillingAgent', 'skills': ['refund_check'], 'auth': 'oauth2'}
def mcp_fetch_order(oid):
    return {'order_id': oid, 'amount': 199, 'status': 'delivered'}
def a2a_handle_task(task):
    if 'order_id' not in task['input']:
        return {'id': task['id'], 'state': 'input-required', 'msg': '缺 order_id'}
    order = mcp_fetch_order(task['input']['order_id'])
    return {'id': task['id'], 'state': 'completed', 'artifact': order}
t1 = a2a_handle_task({'id': 't1', 'input': {}})
t2 = a2a_handle_task({'id': 't2', 'input': {'order_id': 'ORD-101'}})
print(CARD['skills'], t1['state'], t2['state'], t2['artifact']['amount'])
