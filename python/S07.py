# S07 如何设计 Agent 权限管理与审计系统
# Agent 能调用工具、读数据库、发消息，如何设计一套防越权、可追溯的权限与审计系统？

USER_PERMS = {'alice': {'log:read', 'order:read'}}
AGENT_PERMS = {'ops_bot': {'log:read', 'cache:clear'}}
audit_log = []
def call_tool(user, agent, tool_perm, req_tenant, auth_tenant):
    if req_tenant != auth_tenant:
        decision = 'DENY_TENANT'
    elif tool_perm in (USER_PERMS[user] & AGENT_PERMS[agent]):
        decision = 'ALLOW'
    else:
        decision = 'DENY_SCOPE'
    audit_log.append({'user': user, 'perm': tool_perm, 'dec': decision})
    return decision
d1 = call_tool('alice', 'ops_bot', 'log:read', 't1', 't1')
d2 = call_tool('alice', 'ops_bot', 'log:read', 't2', 't1')
d3 = call_tool('alice', 'ops_bot', 'cache:clear', 't1', 't1')
print(d1, d2, d3, len(audit_log))
