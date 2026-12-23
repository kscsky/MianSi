# E12 流式 Token 用量结算与跨服务追踪
# 流式接口连续发回 usage 累计值 3、7、10、10，计费该怎么算？跨服务怎么追踪？

receipts = [3, 7, 10, 10]  # 同一流式调用的累计回执
wrong_sum = sum(receipts)
true_single = max(receipts)
events = [
    ("trace-A", "call-1", 3),
    ("trace-A", "call-1", 7),
    ("trace-A", "call-1", 10),
    ("trace-A", "call-1", 10),
    ("trace-A", "call-2", 6),
]
dedup = {}
for tid, cid, cum in events:
    dedup[(tid, cid)] = max(dedup.get((tid, cid), 0), cum)
billable = sum(dedup.values())
print(wrong_sum, true_single, billable)
