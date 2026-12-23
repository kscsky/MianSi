# T03 MCP 传输层：stdio、SSE 与 Streamable HTTP
# MCP 为什么从 HTTP+SSE 演进到 Streamable HTTP？stdio、SSE、Streamable HTTP 各自用在什么场景？

def route_mcp(method, wants_stream, session_id=None, last_event=0):
    headers = {'Mcp-Session-Id': session_id or 'stateless'}
    if method == 'DELETE':
        return {'status': 204, 'ctype': None, 'headers': headers}
    if method == 'POST' and not wants_stream:
        return {'status': 200, 'ctype': 'application/json', 'headers': headers}
    if wants_stream:
        return {'status': 200, 'ctype': 'text/event-stream', 'resume_from': last_event + 1}
    return {'status': 405, 'ctype': None}
r_short = route_mcp('POST', False)
r_stream = route_mcp('POST', True, 'sid-42', last_event=5)
r_close = route_mcp('DELETE', False, 'sid-42')
print(r_short['ctype'], r_stream['resume_from'], r_close['status'])
