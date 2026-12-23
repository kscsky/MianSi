# 写操作校验 · 只模拟决策
request = ("send", "report", 8)
approved = ("send", "report", 7)
allowed = {"read", "send"}
can = request[0] in allowed and request == approved
print("执行" if can else "重新确认")
