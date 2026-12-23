# S02 如何设计 Text2SQL Agent
# 如何设计一个准确、安全、可落地的 Text2SQL Agent 来支持业务人员自然语言查数？

import re
ALLOWED_TABLES = {'orders', 'merchants'}
def validate_sql(sql, tenant_id, max_rows=100):
    s = sql.strip().rstrip(';')
    if ';' in s or not s.upper().startswith('SELECT '):
        return False, '仅允许单条 SELECT 查询'
    bad = re.search(r'\b(DROP|DELETE|UPDATE|INSERT|ALTER|INTO)\b', s, re.I)
    if bad:
        return False, f'命中禁用关键字: {bad.group(1)}'
    tables = {t.lower() for t in re.findall(r'\b(?:FROM|JOIN)\s+(\w+)', s, re.I)}
    if not tables or not tables.issubset(ALLOWED_TABLES):
        return False, f'非法表名: {tables - ALLOWED_TABLES}'
    if 'LIMIT' not in s.upper():
        s += f' LIMIT {max_rows}'
    return True, f'/* tenant={tenant_id} */ ' + s
ok1, r1 = validate_sql('SELECT amt FROM orders', 'm01')
ok2, r2 = validate_sql('SELECT * FROM users; DROP TABLE orders', 'm01')
print(ok1, r1, ok2, r2)
