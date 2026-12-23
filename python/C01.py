# C01 Agent 与工作流本质区别
# Workflow 和 Agent 到底有什么本质区别，什么场景该用哪个？

def workflow(query):
    steps = ['classify', 'search_kb', 'draft_reply']
    return steps

def agent_decide(obs, done=False):
    if done:
        return 'finish'
    if 'error' in obs:
        return 'retry_tool'
    if 'need_order' in obs:
        return 'query_order'
    return 'answer'

wf_path = workflow('查订单')
ag_step1 = agent_decide('need_order')
ag_step2 = agent_decide('error')
print(wf_path, ag_step1, ag_step2)
