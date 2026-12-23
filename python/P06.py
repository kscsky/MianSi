# P06 【ERP 问答】MCP 查日志/查代码时，谁选工具、谁真正鉴权执行？
# 在企微群排查流程里，接入了查日志和检索代码的 MCP 工具，到底是谁选工具、谁负责真正鉴权和执行？

# 教学示例：模型伪造 merchant_id 也无法穿透 MCP Server
LOG_STORE = {'m_jiuji': ['E502 pay timeout'], 'm_other': ['SECRET_TOKEN']}
def mcp_search_logs(trusted_ctx, llm_args):
    # 忽略 llm_args 里可能夹带的 merchant_id，强制取可信上下文
    mid = trusted_ctx['merchant_id']
    kw = str(llm_args.get('keyword', ''))[:32]
    if not kw:
        return {'ok': False, 'error': 'empty_keyword'}
    hits = [line for line in LOG_STORE.get(mid, []) if kw in line]
    return {'ok': True, 'merchant': mid, 'hits': hits}
ctx = {'merchant_id': 'm_jiuji'}
spoof = {'merchant_id': 'm_other', 'keyword': 'SECRET'}
res = mcp_search_logs(ctx, spoof)
print(res)
