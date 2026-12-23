# E09 SSE 长连接管理、事件协议与取消传播
# 为什么大模型流式输出大多选 SSE 而不是 WebSocket？怎么管理长连接与取消传播？

def fmt_sse(event, data, eid):
    return f"id: {eid}\nevent: {event}\ndata: {data}\n\n"
chunks = ["你好", "，我是", "助手"]
cancel_at = 2
sent, cancelled = [], False
for idx, tok in enumerate(chunks, 1):
    if idx > cancel_at:
        sent.append(fmt_sse("cancelled", "client_abort", idx))
        cancelled = True
        break
    sent.append(fmt_sse("delta", tok, idx))
if not cancelled:
    sent.append(fmt_sse("done", "[DONE]", len(chunks) + 1))
print(len(sent), sent[-1].splitlines()[1])
