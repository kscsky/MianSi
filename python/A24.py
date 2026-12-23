# 父子切片 · 命中后补全例外
parent = {"P1":"车费可报。私人出行除外。"}
chunks = [("P1", s) for s in
          parent["P1"].split("。") if s]
hits = [pid for pid,s in chunks if "车费" in s]
context = [parent[i] for i in dict.fromkeys(hits)]
print(context[0])
