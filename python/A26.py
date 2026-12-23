# 异步等待 · 两个独立来源
import asyncio
async def read(name):
    await asyncio.sleep(.01)
    return name
async def main():
    a, b = read("知识库"), read("工单")
    return await asyncio.gather(a,b)
rows = asyncio.run(main())
print(len(rows))
