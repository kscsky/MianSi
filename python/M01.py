# M01 多 Agent 何时收益大于成本
# 是不是所有复杂业务都要拆成多 Agent？什么时候单 Agent 更好，什么时候才值得上多 Agent？

def eval_roi(parallel_tasks, single_acc, multi_acc, t_each, handoff_ms=400):
    single_lat = parallel_tasks * t_each
    multi_lat = t_each + handoff_ms * 2
    token_mult = 1.0 + 0.8 * parallel_tasks
    acc_gain = round(multi_acc - single_acc, 3)
    worth = (multi_lat < single_lat * 0.7) or (acc_gain >= 0.08)
    return {'lat_s': (single_lat/1000, multi_lat/1000), 'tok_x': round(token_mult,1), 'worth': worth}
simple = eval_roi(1, 0.88, 0.89, 1200)
heavy = eval_roi(4, 0.68, 0.86, 1500)
print(simple, heavy)
