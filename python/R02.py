# R02 文档切片策略与父子文档召回
# Chunk 切太大还是切太小各有啥问题？父子文档召回（Parent-Child）怎么解？

parents = {
    'P1': '【退货政策】商品签收 7 天内可无理由退货。定制商品及拆封贴身衣物除外。',
    'P2': '【运费说明】质量问题由商家承担运费；无理由退货由买家承担首重运费。',
}
children = [
    {'id': 'c1', 'pid': 'P1', 'text': '商品签收 7 天内可无理由退货'},
    {'id': 'c2', 'pid': 'P1', 'text': '定制商品及拆封贴身衣物除外'},
    {'id': 'c3', 'pid': 'P2', 'text': '质量问题由商家承担运费'},
]
hits = [c for c in children if '无理由' in c['text'] or '除外' in c['text']]
parent_ids = list(dict.fromkeys(c['pid'] for c in hits))
context = [parents[pid] for pid in parent_ids]
print([c['id'] for c in hits], parent_ids, context)
