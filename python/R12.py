# R12 GraphRAG 知识图谱检索
# 普通向量 RAG 解决不了什么问题？GraphRAG 是怎么做的，成本高在哪？

from collections import deque
graph = {
    'A公司': [('收购', 'B公司')], 'B公司': [('董事长', '张三')],
    '张三': [('任职', 'C科技'), ('投资', 'D芯片')],
    'C科技': [('主营', 'AI推理卡')],
}
def k_hop_subgraph(start, k=2):
    q, seen, edges = deque([(start, 0)]), {start}, []
    while q:
        u, d = q.popleft()
        if d >= k: continue
        for rel, v in graph.get(u, []):
            edges.append((u, rel, v))
            if v not in seen:
                seen.add(v); q.append((v, d + 1))
    return edges
e1, e3 = k_hop_subgraph('A公司', 1), k_hop_subgraph('A公司', 3)
print(len(e1), e3)
