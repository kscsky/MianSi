# P08 【ERP 问答】模型超时限流用 RetryPolicy 指数退避，如何防重复发群消息？
# 调用大模型超时或限流时你用了 RetryPolicy 做指数退避，那怎么保证不会因此往企微群里连发两三条一模一样的回复？

# 教学示例：模型节点指数退避，群发节点严格幂等解耦
def backoff_delays(base=0.5, cap=4.0, attempts=4):
    return [min(cap, base * (2 ** i)) for i in range(attempts)]
sent_keys, group_msgs = set(), []
def llm_generate_with_retry(fail_times):
    for i in range(4):
        if i >= fail_times:
            return '排查结论：网关超时', i + 1
    return '降级转人工', 4
def send_wecom_once(msg_id, text):
    key = f'{msg_id}:reply'
    if key not in sent_keys:
        sent_keys.add(key); group_msgs.append(text)
delays = backoff_delays()
reply, tries = llm_generate_with_retry(2)
send_wecom_once('wx_901', reply); send_wecom_once('wx_901', reply)
print(delays, tries, len(group_msgs))
