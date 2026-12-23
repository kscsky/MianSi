# M02 Supervisor-Worker 与 Swarm/Router 协作模式
# 多 Agent 常见的 Supervisor、Swarm、Router 三种拓扑各有什么优缺点，分别适合什么场景？

def run_router(intent):
    return [{'bill': 'BillingAgent', 'tech': 'TechAgent'}.get(intent, 'General')]
def run_supervisor(tasks):
    log = []
    for t in tasks:
        log.extend([f'sup->{t}', f'{t}->sup'])
    return log
def run_swarm(start, next_map, limit=4):
    cur, path = start, [start]
    while cur in next_map and len(path) < limit:
        cur = next_map[cur]
        path.append(cur)
    return path
r = run_router('bill')
s = run_supervisor(['search', 'verify'])
w = run_swarm('triage', {'triage': 'refund', 'refund': 'done'})
print(r, len(s), w)
