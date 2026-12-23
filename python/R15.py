# R15 知识库增量更新与缓存一致性
# 业务文档刚改了退款规则，怎么做到秒级增量更新且不让用户查到旧缓存或“幽灵切片”？

old_doc = {'c1': 'h_aaa', 'c2': 'h_bbb', 'c3': 'h_ccc'}
new_doc = {'c1': 'h_aaa', 'c2': 'h_NEW', 'c4': 'h_ddd'}
def plan_diff(old_map, new_map):
    old_vals, new_vals = set(old_map.values()), set(new_map.values())
    to_embed = [k for k, h in new_map.items() if h not in old_vals]
    to_delete = [k for k, h in old_map.items() if h not in new_vals]
    return to_embed, to_delete
def make_cache_key(tenant, kb_ver, q_hash):
    return f'rag:{tenant}:v{kb_ver}:{q_hash}'
embed_ids, del_ids = plan_diff(old_doc, new_doc)
k_before = make_cache_key('t1', 12, 'q9f')
k_after  = make_cache_key('t1', 13, 'q9f')
print(embed_ids, del_ids, k_before, k_after)
