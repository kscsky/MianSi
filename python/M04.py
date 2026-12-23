# M04 多 Agent 冲突解决与共识投票机制
# 当多个专家 Agent 给出互相矛盾的结论时，系统怎么裁决？投票真的比单判官更准吗？

def resolve(votes):
    # votes: [(agent, decision, weight, veto)]
    if any(v[3] and v[1] == 'REJECT' for v in votes):
        return 'BLOCKED_VETO', 1.0
    scores = {}
    total = sum(v[2] for v in votes)
    for _, dec, w, _ in votes:
        scores[dec] = scores.get(dec, 0.0) + w
    winner, best = max(scores.items(), key=lambda x: x[1])
    ratio = round(best / total, 2)
    return (winner, ratio) if ratio >= 0.7 else ('ESCALATE_HUMAN', ratio)
case1 = [('a1', 'APPROVE', 1.0, False), ('a2', 'APPROVE', 1.5, False), ('a3', 'REJECT', 0.8, False)]
case2 = [('a1', 'APPROVE', 1.0, False), ('a2', 'REJECT', 1.0, False), ('sec', 'REJECT', 1.0, True)]
case3 = [('a1', 'A', 1.0, False), ('a2', 'B', 1.0, False)]
print(resolve(case1), resolve(case2), resolve(case3))
