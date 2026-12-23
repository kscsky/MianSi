# C11 LangChain 与 LangGraph 架构选型
# LangChain 和 LangGraph 分别适合什么场景，生产项目该怎么选？

def route(state):
    if state['approved']:
        return 'publish'
    if state['draft_count'] >= 2:
        return 'human_review'
    return 'revise'

def step_graph(state):
    nxt = route(state)
    if nxt == 'revise':
        return {**state, 'draft_count': state['draft_count'] + 1, 'node': nxt}
    return {**state, 'node': nxt}

s0 = {'approved': False, 'draft_count': 0, 'node': 'start'}
s1 = step_graph(s0)
s2 = step_graph(s1)
s3 = step_graph(s2)
print(s1['node'], s2['node'], s3['node'])
