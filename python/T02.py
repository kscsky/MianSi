# T02 MCP 协议核心架构与 Tools/Resources/Prompts
# MCP 到底解决了什么痛点？Host、Client、Server 怎么分工，Tools/Resources/Prompts 三者怎么区分？

class MiniMCPServer:
    def __init__(self):
        self.caps = {'tools': {}, 'resources': {}, 'prompts': {}}
        self.tools = {'sum': lambda a, b: a + b}
        self.resources = {'doc://guide': '部署前先备份数据库'}
        self.prompts = {'review': lambda f: f'请审查 {f} 的安全风险'}
    def handle(self, req):
        m, p = req['method'], req.get('params', {})
        if m == 'initialize': return {'protocolVersion': '2025-03-26', 'capabilities': self.caps}
        if m == 'tools/call': return {'content': self.tools[p['name']](**p['arguments'])}
        if m == 'resources/read': return {'text': self.resources[p['uri']]}
        if m == 'prompts/get': return {'prompt': self.prompts[p['name']](**p['arguments'])}
srv = MiniMCPServer()
init = srv.handle({'method': 'initialize'})
res = srv.handle({'method': 'resources/read', 'params': {'uri': 'doc://guide'}})
out = srv.handle({'method': 'tools/call', 'params': {'name': 'sum', 'arguments': {'a': 3, 'b': 4}}})
print(init['protocolVersion'], res['text'], out['content'])
