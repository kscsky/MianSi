# C04 Self-Correction 自我纠错
# 工具报错、JSON 解析失败、代码运行崩溃时，Agent 怎么实现可靠自我纠错？

def classify_error(err):
    if 'SyntaxError' in err or 'Unknown column' in err: return 'model_fix'
    if '429' in err or 'Timeout' in err: return 'transient'
    return 'fatal'
def handle_error(err, attempt):
    kind = classify_error(err)
    if kind == 'model_fix' and attempt < 2: return 'rewrite_with_traceback'
    if kind == 'transient' and attempt < 3: return f'backoff_{2 ** attempt}s'
    return 'escalate_or_fallback'
a1 = handle_error('Unknown column: user_amt', 0)
a2 = handle_error('HTTP 429 rate limit', 1)
a3 = handle_error('PermissionDenied', 0)
print(a1, a2, a3)
