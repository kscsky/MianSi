# C05 Plan-and-Execute、ReAct、ReWOO 三大架构对比
# ReAct、Plan-and-Execute、ReWOO 三种规划范式怎么选型？

def estimate_calls(steps, replan=1):
    return {
        'react': steps + 1,
        'plan_exec': replan + steps,
        'rewoo': 2,
    }

def rewoo_plan():
    return [
        ('#E1', 'search', 'A公司营收'),
        ('#E2', 'search', 'B公司营收'),
        ('#E3', 'diff', '#E1-#E2'),
    ]

c6 = estimate_calls(steps=6, replan=2)
plan = rewoo_plan()
saved_ratio = round((c6['react'] - c6['rewoo']) / c6['react'], 2)
print(c6, saved_ratio)
