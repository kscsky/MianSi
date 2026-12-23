# 事件流 · 按最后编号恢复
events = [(1,"接收"),(2,"查询"),(3,"完成")]
last = 1
todo = [(n,v) for n,v in events if n > last]
n,v = todo[0]
frame = f"id: {n}\ndata: {v}\n\n"
print(frame.endswith("\n\n"))
