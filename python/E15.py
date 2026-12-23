# E15 自部署决策与线上版本灰度实验
# 什么时候该调用闭源 API，什么时候该自部署开源模型？新 Prompt/新模型怎么灰度上线？

import hashlib
def bucket(user_id, exp="prompt_v2"):
    h = hashlib.md5(f"{exp}:{user_id}".encode()).hexdigest()
    return int(h[:8], 16) % 100
def choose_variant(user_id, canary_pct=10):
    return "canary" if bucket(user_id) < canary_pct else "stable"
users = [f"u{i}" for i in range(100)]
canary_users = [u for u in users if choose_variant(u, 10) == "canary"]
sticky = choose_variant("u7", 10) == choose_variant("u7", 10)
rollback = len(canary_users) / len(users) > 0.2
print(len(canary_users), sticky, rollback)
