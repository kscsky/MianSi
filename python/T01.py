# T01 Function Calling 底层机制与 Schema 设计
# 大模型并不会真的执行函数，Function Calling 底层到底发生了什么？好的工具 Schema 怎么设计？

import json
SCHEMA = {'name': 'get_weather', 'required': ['city'], 'enums': {'unit': ['c', 'f']}}
def validate(call, schema):
    if call.get('name') != schema['name']: return 'unknown_tool'
    args = call.get('arguments', {})
    miss = [k for k in schema['required'] if k not in args]
    if miss: return f'missing:{miss}'
    for k, opts in schema['enums'].items():
        if k in args and args[k] not in opts: return f'bad_enum:{k}'
    return 'ok'
raw = '{"name":"get_weather","arguments":{"city":"上海","unit":"c"}}'
call = json.loads(raw)
status = validate(call, SCHEMA)
bad = validate({'name': 'get_weather', 'arguments': {'city': '上海', 'unit': 'k'}}, SCHEMA)
print(status, bad)
