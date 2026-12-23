# T08 工具失败分级与外部副作用核对
# 调外部 API 突然超时了，你根本不知道对方有没有执行成功，Agent 该怎么处理才不出事故？

def classify_and_recover(http_status, is_write, has_sent, remote_state):
    if http_status in (401, 403): return 'STOP_AUTH'
    if http_status == 400: return 'FIX_ARGS'
    if http_status in (429, 503) and not has_sent: return 'RETRY_BACKOFF'
    if is_write and has_sent and http_status == 'TIMEOUT':
        if remote_state == 'EXISTS': return 'RECONCILED_OK'
        if remote_state == 'NOT_FOUND': return 'SAFE_RETRY_WITH_KEY'
        return 'ESCALATE_MANUAL'
    return 'UNKNOWN_CHECK'
c1 = classify_and_recover(400, False, True, None)
c2 = classify_and_recover('TIMEOUT', True, True, 'EXISTS')
c3 = classify_and_recover('TIMEOUT', True, True, 'NOT_FOUND')
c4 = classify_and_recover('TIMEOUT', True, True, 'AMBIGUOUS')
print(c1, c2, c3, c4)
