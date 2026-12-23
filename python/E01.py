# E01 Python 异步编程与高并发避坑
# 用 asyncio 做高并发 Agent/LLM 调用时，为什么明明用了 async 还是会卡死？常见坑有哪些？

import asyncio
async def fetch_llm(name, sem, delay=0.01):
    async with sem:
        await asyncio.sleep(delay)
        return f"{name}:ok"
async def main():
    sem = asyncio.Semaphore(2)
    tasks = [fetch_llm(f"r{i}", sem) for i in range(4)]
    return await asyncio.gather(*tasks, return_exceptions=True)
results = asyncio.run(main())
ok_cnt = sum(isinstance(r, str) and r.endswith(":ok") for r in results)
bad_sync = "time.sleep(1) 会阻塞整个事件循环"
print(ok_cnt, results)
