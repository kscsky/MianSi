# S06 如何设计统一大模型调用网关
# 企业内部有多条业务线调用不同模型（OpenAI/Qwen/DeepSeek/私有化），如何设计统一的 LLM Gateway？

providers = [
    {'name': 'qwen-main', 'healthy': False, 'cost': 0.004},
    {'name': 'deepseek-bak', 'healthy': True, 'cost': 0.003},
    {'name': 'local-vllm', 'healthy': True, 'cost': 0.001},
]
def route(models, max_cost=0.005):
    ok = [m for m in models if m['healthy'] and m['cost'] <= max_cost]
    if not ok:
        return {'provider': None, 'status': 503}
    best = min(ok, key=lambda x: x['cost'])
    return {'provider': best['name'], 'status': 200}
sel = route(providers)
budget_hit = route(providers, max_cost=0.0005)
print(sel, budget_hit)
