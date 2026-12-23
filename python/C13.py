# C13 Agent 沙箱与权限隔离
# 允许 Agent 执行生成的 Python/Shell 代码时，怎么保证不删库跑路或窃取密钥？

def check_sandbox_exec(cmd, policy):
    reasons = []
    for bad in policy['deny_cmds']:
        if bad in cmd:
            reasons.append(f'blocked_cmd:{bad}')
    if not policy['allow_net'] and ('curl ' in cmd or 'wget ' in cmd):
        reasons.append('egress_denied')
    if policy['read_only_root'] and ' /etc/' in cmd:
        reasons.append('ro_fs')
    return (len(reasons) == 0, reasons)

pol = {'deny_cmds': ['rm -rf', 'env', 'printenv'], 'allow_net': False, 'read_only_root': True}
r1 = check_sandbox_exec('python calc.py', pol)
r2 = check_sandbox_exec('curl http://evil && printenv', pol)
print(r1, r2)
