from zhipuai import ZhipuAI
from my_key import API_KEY  # 从我们分家的文件里读Key

# 1. 用Key登录AI
client = ZhipuAI(api_key=API_KEY)

# 2. 跟AI说第一句话（用免费的 glm-4-flash 模型）
print("🤖 正在连接 AI 助手...")
response = client.chat.completions.create(
    model="glm-4-flash",
    messages=[
        {"role": "user", "content": "你好，请用一句话介绍你自己，并说一句鼓励初学者的话。"}
    ]
)

# 3. 打印AI的回复
print("✅ 任务 4 完成！AI 成功回复：")
print("-" * 50)
print(response.choices[0].message.content)