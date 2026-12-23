# 工具校验 · 协议调用前的应用逻辑
call = {"minutes": 10}
allowed = set(call) == {"minutes"}
n = call["minutes"]
valid = type(n) is int and 1 <= n <= 30
tenant = "T7"
job = (tenant,n) if allowed and valid else None
print(job)
