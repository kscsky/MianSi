# 按需加载 · 先授权后匹配
tools = {"库存查询":900, "调拨":1200,
         "盘点":1100}
allowed = {"库存查询","盘点"}
need = {"库存查询","调拨"}
chosen = allowed & need
print(sum(tools[k] for k in chosen))
