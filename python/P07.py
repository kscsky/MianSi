# P07 【ERP 问答】群里多人交叉追问，按商户/群/会话怎么隔离不串话？
# 企微群里经常同时有几个人讨论不同单据或问题，你的 FastAPI 服务和 Checkpoint 怎么隔离不串话？

# 教学示例：按商户/群/会话复合键隔离 LangGraph Checkpoint
def build_thread_id(merchant, chat, session):
    return f'{merchant}:{chat}:{session}'
ckpts = {}
def append_turn(merchant, chat, session, msg):
    tid = build_thread_id(merchant, chat, session)
    ckpts.setdefault(tid, []).append(msg)
    return tid, len(ckpts[tid])
append_turn('m1', 'g100', 's_zhang', '收银机报错 E502')
append_turn('m1', 'g100', 's_li', '怎么导出退货报表')
append_turn('m1', 'g100', 's_zhang', '重启了还是报 E502')
append_turn('m2', 'g100', 's_zhang', '另一商户同群号测试')
print(ckpts)
