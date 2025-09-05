#!/usr/bin/env python3
"""
最基础的AI Agent实现
这个例子展示了一个简单的AI agent的核心组件
"""

class SimpleAgent:
    """简单的AI Agent基类"""
    
    def __init__(self, name="SimpleAgent"):
        self.name = name
        self.memory = []  # 简单的记忆存储
        
    def perceive(self, input_data):
        """感知环境输入"""
        print(f"[{self.name}] 接收到输入: {input_data}")
        return input_data
    
    def think(self, perception):
        """思考和决策"""
        # 简单的规则基础思考
        if "你好" in perception or "hello" in perception.lower():
            response = "你好！我是一个简单的AI agent。"
        elif "再见" in perception or "bye" in perception.lower():
            response = "再见！很高兴与你聊天。"
        elif "你是谁" in perception:
            response = f"我是{self.name}，一个简单的AI助手。"
        else:
            response = "我理解了你的话，但我只是一个简单的agent，功能有限。"
        
        return response
    
    def act(self, decision):
        """执行动作"""
        print(f"[{self.name}] 回应: {decision}")
        # 存储到记忆中
        self.memory.append({"type": "response", "content": decision})
        return decision
    
    def run(self, user_input):
        """完整的运行循环：感知->思考->行动"""
        perception = self.perceive(user_input)
        decision = self.think(perception)
        response = self.act(decision)
        return response


def main():
    """演示基础agent的使用"""
    agent = SimpleAgent("小助手")
    
    print("=== 基础AI Agent演示 ===")
    print("输入 'quit' 退出")
    
    while True:
        user_input = input("\n你: ")
        if user_input.lower() == 'quit':
            break
            
        response = agent.run(user_input)
        
    print("\n对话结束！")


if __name__ == "__main__":
    main()