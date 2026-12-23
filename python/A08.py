# 重试预算 · 不执行真实等待
attempts = 3
delays = [2**n for n in range(attempts-1)]
spent = sum(delays) + attempts * 2
print(spent <= 8)
