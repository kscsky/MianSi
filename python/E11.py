# E11 流式输出安全审核与跨片敏感词拦截
# 流式吐字时一个敏感词被切成“违”和“禁词”两个 chunk 怎么办？怎么兼顾安全与首字延迟？

def stream_filter(chunks, banned):
    buf, out, hold = "", [], len(banned) - 1
    for ch in chunks:
        buf += ch
        if banned in buf:
            return True, "".join(out), buf
        if len(buf) > hold:
            out.append(buf[:-hold])
            buf = buf[-hold:]
    return False, "".join(out) + buf, ""
chunks = ["这是", "一段包含违", "禁词的", "回复"]
blocked, emitted, hit_buf = stream_filter(chunks, "违禁词")
safe_ok, safe_txt, _ = stream_filter(["正常", "输出"], "违禁词")
print(blocked, emitted, safe_txt)
