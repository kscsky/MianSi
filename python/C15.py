# C15 Agent 全链路评测
# 怎么科学评测一个多步 Agent？只看最终答案对不对够不够？

def eval_case(expected_tools, actual_tools, final_ok, tokens, max_tok=1000):
    exp_set, act_set = set(expected_tools), set(actual_tools)
    hit = len(exp_set & act_set)
    prec = round(hit / len(act_set), 2) if act_set else 0.0
    rec = round(hit / len(exp_set), 2) if exp_set else 0.0
    pass_cost = tokens <= max_tok
    return {'ok': final_ok, 'prec': prec, 'rec': rec, 'steps': len(actual_tools), 'cost_ok': pass_cost}

def pass_power_k(p, k):
    return round(p ** k, 3)

r_good = eval_case(['search', 'calc'], ['search', 'calc'], True, 650)
r_noisy = eval_case(['search', 'calc'], ['search', 'weather', 'search', 'calc'], True, 1800)
stab = (pass_power_k(0.8, 3), pass_power_k(0.95, 3))
print(r_good, r_noisy, stab)
