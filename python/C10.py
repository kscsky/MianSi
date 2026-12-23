# C10 上下文工程与摘要压缩
# Context Window 越来越大，为什么还需要上下文工程和摘要压缩？

def compact_messages(msgs, sys_prompt, budget=80, keep_last=2):
    used = len(sys_prompt)
    recent = msgs[-keep_last:]
    older = msgs[:-keep_last]
    summary = '摘要:' + '/'.join(m[:6] for m in older) if older else ''
    remain = budget - used - len(summary)
    kept = []
    for m in reversed(recent):
        if len(m) <= remain:
            kept.insert(0, m)
            remain -= len(m)
    return {'sys': sys_prompt, 'sum': summary, 'recent': kept}

msgs = ['需求背景很长说明', '限制预算在五百内', '确认用方案A', '请输出最终报价']
pack = compact_messages(msgs, '你是采购助手', budget=45, keep_last=2)
total_len = len(pack['sys']) + len(pack['sum']) + sum(len(x) for x in pack['recent'])
print(pack, total_len)
