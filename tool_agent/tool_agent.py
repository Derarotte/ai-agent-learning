#!/usr/bin/env python3
"""
工具调用Agent
具有调用各种工具能力的智能代理
"""

import json
import re
from typing import Dict, Any, List, Optional
from tools import ToolRegistry


class ToolAgent:
    """具有工具调用能力的Agent"""
    
    def __init__(self, name="ToolAgent"):
        self.name = name
        self.tool_registry = ToolRegistry()
        self.conversation_history = []
        
    def add_to_history(self, role: str, content: str, tool_calls: Optional[List] = None):
        """添加对话到历史记录"""
        entry = {
            "role": role,
            "content": content,
            "timestamp": self._get_timestamp()
        }
        if tool_calls:
            entry["tool_calls"] = tool_calls
        self.conversation_history.append(entry)
    
    def _get_timestamp(self) -> str:
        """获取时间戳"""
        from datetime import datetime
        return datetime.now().isoformat()
    
    def parse_tool_request(self, user_input: str) -> List[Dict[str, Any]]:
        """解析用户输入中的工具调用请求"""
        tool_calls = []
        user_input_lower = user_input.lower()
        
        # 计算器工具
        calc_patterns = [
            r'计算\s*(.+)',
            r'算一下\s*(.+)',
            r'(.+)\s*等于多少',
            r'(.+)\s*的结果',
        ]
        
        for pattern in calc_patterns:
            match = re.search(pattern, user_input)
            if match:
                expression = match.group(1).strip()
                # 清理表达式
                expression = expression.replace('等于多少', '').replace('的结果', '').strip()
                if expression:
                    tool_calls.append({
                        "tool": "calculator",
                        "parameters": {"expression": expression}
                    })
        
        # 天气查询工具
        weather_patterns = [
            r'(.+?)的天气',
            r'查询(.+?)天气',
            r'(.+?)天气怎么样',
        ]
        
        for pattern in weather_patterns:
            match = re.search(pattern, user_input)
            if match:
                city = match.group(1).strip()
                tool_calls.append({
                    "tool": "weather", 
                    "parameters": {"city": city}
                })
        
        # 文件操作工具
        if "读取文件" in user_input or "打开文件" in user_input:
            # 提取文件路径
            file_match = re.search(r'读取文件\s*([^\s]+)|打开文件\s*([^\s]+)', user_input)
            if file_match:
                filepath = file_match.group(1) or file_match.group(2)
                tool_calls.append({
                    "tool": "file_ops",
                    "parameters": {"operation": "read", "filepath": filepath}
                })
        
        elif "列出文件" in user_input or "ls" in user_input_lower:
            # 提取目录路径
            dir_match = re.search(r'列出文件\s*([^\s]*)', user_input)
            directory = dir_match.group(1) if dir_match and dir_match.group(1) else "."
            tool_calls.append({
                "tool": "file_ops",
                "parameters": {"operation": "list", "directory": directory}
            })
        
        # 系统命令工具
        sys_cmd_patterns = [
            r'执行命令\s*(.+)',
            r'运行\s*(.+)',
        ]
        
        for pattern in sys_cmd_patterns:
            match = re.search(pattern, user_input)
            if match:
                command = match.group(1).strip()
                tool_calls.append({
                    "tool": "system_cmd",
                    "parameters": {"command": command}
                })
        
        return tool_calls
    
    def execute_tools(self, tool_calls: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """执行工具调用"""
        results = []
        
        for call in tool_calls:
            tool_name = call["tool"]
            parameters = call["parameters"]
            
            print(f"[{self.name}] 调用工具: {tool_name} with {parameters}")
            
            result = self.tool_registry.execute_tool(tool_name, **parameters)
            result["tool_name"] = tool_name
            results.append(result)
        
        return results
    
    def format_tool_results(self, results: List[Dict[str, Any]]) -> str:
        """格式化工具执行结果"""
        if not results:
            return "没有执行任何工具。"
        
        formatted_results = []
        
        for result in results:
            tool_name = result.get("tool_name", "未知工具")
            
            if result.get("success"):
                if tool_name == "calculator":
                    formatted_results.append(
                        f"计算结果：{result['expression']} = {result['result']}"
                    )
                elif tool_name == "weather":
                    weather = result["weather"]
                    formatted_results.append(
                        f"{result['city']}的天气：{weather['condition']}，"
                        f"温度 {weather['temperature']}，湿度 {weather['humidity']}"
                    )
                elif tool_name == "file_ops":
                    if result["operation"] == "read":
                        content = result["content"][:200]  # 限制显示长度
                        if len(result["content"]) > 200:
                            content += "..."
                        formatted_results.append(f"文件内容：\n{content}")
                    elif result["operation"] == "list":
                        files = ", ".join(result["files"])
                        formatted_results.append(f"目录 {result['directory']} 中的文件：{files}")
                elif tool_name == "system_cmd":
                    stdout = result["stdout"].strip()
                    formatted_results.append(f"命令执行结果：\n{stdout}")
                else:
                    formatted_results.append(f"{tool_name} 执行成功")
            else:
                error = result.get("error", "未知错误")
                formatted_results.append(f"{tool_name} 执行失败：{error}")
        
        return "\n\n".join(formatted_results)
    
    def generate_response(self, user_input: str, tool_results: Optional[List[Dict]] = None) -> str:
        """生成回应"""
        # 如果有工具执行结果，基于结果生成回应
        if tool_results:
            formatted_results = self.format_tool_results(tool_results)
            return f"我已经为你执行了相关工具：\n\n{formatted_results}"
        
        # 常规对话回应
        user_input_lower = user_input.lower()
        
        if "你好" in user_input_lower or "hi" in user_input_lower:
            tools_info = self.tool_registry.list_tools()
            tool_names = [tool["name"] for tool in tools_info]
            return f"你好！我是{self.name}，我可以帮你调用各种工具。\n当前可用工具：{', '.join(tool_names)}"
        
        elif "工具" in user_input or "help" in user_input_lower:
            tools_info = self.tool_registry.list_tools()
            tool_list = "\n".join([f"- {tool['name']}: {tool['description']}" for tool in tools_info])
            return f"我目前支持以下工具：\n\n{tool_list}\n\n你可以直接说出需求，我会自动调用相应的工具！"
        
        elif "再见" in user_input_lower or "bye" in user_input_lower:
            return "再见！很高兴为你提供工具调用服务。"
        
        else:
            return "我理解了。如果你需要使用工具，请直接告诉我你的需求，比如'计算2+3'、'查询北京的天气'、'列出文件'等。"
    
    def process_input(self, user_input: str) -> str:
        """处理用户输入的主函数"""
        # 添加用户输入到历史
        self.add_to_history("user", user_input)
        
        # 解析工具调用请求
        tool_calls = self.parse_tool_request(user_input)
        
        # 执行工具
        tool_results = []
        if tool_calls:
            tool_results = self.execute_tools(tool_calls)
        
        # 生成回应
        response = self.generate_response(user_input, tool_results)
        
        # 添加回应到历史
        self.add_to_history("assistant", response, tool_calls if tool_calls else None)
        
        return response


def main():
    """演示工具调用Agent的使用"""
    agent = ToolAgent("工具助手")
    
    print("=== 工具调用AI Agent ===")
    print("我可以帮你调用各种工具！")
    print("尝试说：'计算 2+3*4'、'查询北京的天气'、'列出文件'")
    print("输入 'help' 查看所有工具，输入 'quit' 退出")
    
    while True:
        user_input = input("\n你: ")
        
        if user_input.lower() == 'quit':
            break
            
        response = agent.process_input(user_input)
        print(f"\n{agent.name}: {response}")
    
    print("\n对话结束！")


if __name__ == "__main__":
    main()