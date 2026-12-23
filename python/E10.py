# E10 跨服务流式顺序、断流续传与多端合并渲染
# 流式响应经过多层微服务、弱网断流或多端同时打开时，怎么保证不乱序、不丢字、不重复渲染？

incoming = [(2, "世界"), (1, "你好"), (4, "！"), (2, "重复"), (3, "呀")]
def reorder(packets, last_seq=0):
    buf, out, skipped = {}, [], 0
    for seq, text in packets:
        if seq <= last_seq:
            skipped += 1
            continue
        buf.setdefault(seq, text)
        while last_seq + 1 in buf:
            last_seq += 1
            out.append(buf.pop(last_seq))
    return out, last_seq, skipped
rendered, ack_seq, dup_cnt = reorder(incoming)
joined = "".join(rendered)
print(joined, ack_seq, dup_cnt)
