# R05 多语言与专业术语召回
# 中文问英文文档，或者用户搜缩写/型号 `ERR_5021`，纯向量召回总是失灵怎么办？

glossary = {
    'K8S': ['Kubernetes', '容器编排'],
    '心肌梗死': ['心梗', 'acute myocardial infarction', 'AMI'],
}
def expand_query(q, glossary):
    terms = [q]
    for k, syns in glossary.items():
        if k in q or any(s in q for s in syns):
            terms.extend([k] + syns)
    return list(dict.fromkeys(terms))
q1 = expand_query('K8S 报 ERR_5021 怎么办', glossary)
q2 = expand_query('心梗 急诊处理', glossary)
has_code = 'ERR_5021' in q1[0]
print(q1, q2, has_code)
