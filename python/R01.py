# R01 文档解析、版面还原与表格处理
# PDF、扫描件和复杂表格进入 RAG 前，为什么解析质量决定一半效果？

title = '2026 Q1 各大区营收表（单位：万元）'
headers = ['大区', '营收', '同比']
rows = [['华东', '1200', '+18%'], ['华南', '950', '+11%']]
def serialize_table(title, headers, rows):
    out = []
    for r in rows:
        pairs = ', '.join(f'{h}:{v}' for h, v in zip(headers, r))
        out.append(f'[{title}] {pairs}')
    return out
def strip_edge_noise(lines, noise={'页脚-机密'}):
    return [x for x in lines if x not in noise]
raw_lines = ['华东大区增长领先', '页脚-机密', '华南保持稳健']
clean = strip_edge_noise(raw_lines)
table_chunks = serialize_table(title, headers, rows)
print(clean, table_chunks)
