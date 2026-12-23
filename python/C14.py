# C14 Tool Calling 安全与提示注入防护
# 网页或邮件里藏着恶意 Prompt Injection，怎么防止 Agent 被劫持去删数据或泄密？

def authorize_tool(tool, args, allow_domains, user_confirmed=False):
    if tool == 'read_doc':
        return 'allow'
    if tool == 'send_email':
        domain = args.get('to', '').split('@')[-1]
        if domain not in allow_domains:
            return 'deny_exfiltration'
        if not user_confirmed:
            return 'require_hitl'
        return 'allow'
    return 'deny_unknown'

allow = {'company.com'}
d1 = authorize_tool('send_email', {'to': 'hacker@evil.com'}, allow)
d2 = authorize_tool('send_email', {'to': 'boss@company.com'}, allow, False)
d3 = authorize_tool('send_email', {'to': 'boss@company.com'}, allow, True)
print(d1, d2, d3)
