#!/usr/bin/env python3
"""
聊天机器人Agent
具有更智能的对话能力和上下文记忆
"""

import json
from datetime import datetime
from typing import List, Dict, Any


class ChatAgent:
    """聊天机器人Agent"""
    
    def __init__(self, name="ChatBot", personality="friendly"):
        self.name = name
        self.personality = personality
        self.conversation_history = []
        self.user_context = {}  # 用户信息上下文
        
    def add_to_history(self, role: str, content: str):
        """添加对话到历史记录"""
        self.conversation_history.append({
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat()
        })
        
    def extract_user_info(self, user_input: str):
        """从用户输入中提取信息"""
        user_input_lower = user_input.lower()
        
        # 提取姓名
        if "我叫" in user_input or "我是" in user_input:
            words = user_input.split()
            for i, word in enumerate(words):
                if word in ["我叫", "我是"] and i + 1 < len(words):
                    name = words[i + 1].strip("，。！？")
                    self.user_context["name"] = name
                    break
                    
        # 提取兴趣爱好
        if "喜欢" in user_input:
            if "interests" not in self.user_context:
                self.user_context["interests"] = []
            # 简单提取喜欢的内容
            parts = user_input.split("喜欢")
            if len(parts) > 1:
                interest = parts[1].split("，")[0].split("。")[0].strip()
                if interest not in self.user_context["interests"]:
                    self.user_context["interests"].append(interest)
    
    def generate_response(self, user_input: str) -> str:
        """生成智能回应"""
        user_input_lower = user_input.lower()
        
        # 更新用户信息
        self.extract_user_info(user_input)
        
        # 问候
        if any(word in user_input_lower for word in ["你好", "hi", "hello"]):
            if self.user_context.get("name"):
                return f"你好，{self.user_context['name']}！很高兴再次见到你。"
            else:
                return "你好！我是一个聊天机器人，很高兴认识你。请告诉我你的名字吧！"
        
        # 告别
        elif any(word in user_input_lower for word in ["再见", "bye", "goodbye"]):
            if self.user_context.get("name"):
                return f"再见，{self.user_context['name']}！期待下次聊天。"
            else:
                return "再见！很高兴与你聊天。"
        
        # 询问机器人信息
        elif "你是谁" in user_input or "你叫什么" in user_input:
            return f"我是{self.name}，一个聊天机器人。我可以记住我们的对话，和你进行有趣的聊天。"
        
        # 询问用户信息
        elif "我是谁" in user_input or "你知道我吗" in user_input:
            if self.user_context.get("name"):
                response = f"你是{self.user_context['name']}"
                if self.user_context.get("interests"):
                    interests = "、".join(self.user_context["interests"])
                    response += f"，我记得你喜欢{interests}"
                return response + "。"
            else:
                return "我还不知道你的名字呢，可以告诉我吗？"
        
        # 兴趣话题
        elif "喜欢" in user_input:
            return "真有趣！我会记住你的喜好。你还有什么其他爱好吗？"
        
        # 询问历史记录
        elif "我们聊了什么" in user_input or "历史" in user_input:
            if len(self.conversation_history) > 0:
                return f"我们已经聊了{len(self.conversation_history)}句话。你想回顾哪个话题呢？"
            else:
                return "这是我们第一次对话哦！"
        
        # 默认回应
        else:
            responses = [
                "我理解你的想法。能详细说说吗？",
                "这很有意思！你是怎么看的？",
                "我在学习理解你的话。请多包涵！",
                "让我们继续聊下去吧！",
                f"{'很高兴听你这么说！' if self.personality == 'friendly' else '我明白了。'}"
            ]
            import random
            return random.choice(responses)
    
    def chat(self, user_input: str) -> str:
        """处理用户输入并返回回应"""
        # 添加用户输入到历史
        self.add_to_history("user", user_input)
        
        # 生成回应
        response = self.generate_response(user_input)
        
        # 添加回应到历史
        self.add_to_history("assistant", response)
        
        return response
    
    def get_conversation_summary(self) -> Dict[str, Any]:
        """获取对话摘要"""
        return {
            "total_messages": len(self.conversation_history),
            "user_context": self.user_context,
            "recent_messages": self.conversation_history[-5:] if self.conversation_history else []
        }
    
    def save_conversation(self, filename: str):
        """保存对话历史到文件"""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump({
                "conversation_history": self.conversation_history,
                "user_context": self.user_context
            }, f, ensure_ascii=False, indent=2)
    
    def load_conversation(self, filename: str):
        """从文件加载对话历史"""
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                data = json.load(f)
                self.conversation_history = data.get("conversation_history", [])
                self.user_context = data.get("user_context", {})
        except FileNotFoundError:
            print(f"未找到文件 {filename}")


def main():
    """演示聊天机器人的使用"""
    agent = ChatAgent("小聊", "friendly")
    
    print("=== 智能聊天机器人 ===")
    print("我是小聊，你的智能聊天伙伴！")
    print("输入 'quit' 退出，'summary' 查看对话摘要，'save' 保存对话")
    
    while True:
        user_input = input("\n你: ")
        
        if user_input.lower() == 'quit':
            print(f"\n小聊: 再见！我们聊了{len(agent.conversation_history)}句话。")
            break
        elif user_input.lower() == 'summary':
            summary = agent.get_conversation_summary()
            print(f"\n=== 对话摘要 ===")
            print(f"总消息数: {summary['total_messages']}")
            print(f"用户信息: {summary['user_context']}")
            continue
        elif user_input.lower() == 'save':
            agent.save_conversation("conversation.json")
            print("\n对话已保存到 conversation.json")
            continue
            
        response = agent.chat(user_input)
        print(f"小聊: {response}")


if __name__ == "__main__":
    main()