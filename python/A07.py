# 线程隔离 · 话题定位
msg = {"ref": "a1", "room": "R"}
tenant = "T7"
key = tenant, msg["room"], msg["ref"]
db = {key: "退款"}
topic = db.get(key, "澄清")
print(db.get(("T8","R","a1"), "澄清"))
