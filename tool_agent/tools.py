#!/usr/bin/env python3
"""
工具定义模块
定义各种工具供Agent调用
"""

import os
import subprocess
import json
import requests
from datetime import datetime
from typing import Dict, Any, List


class Tool:
    """工具基类"""
    
    def __init__(self, name: str, description: str):
        self.name = name
        self.description = description
    
    def execute(self, **kwargs) -> Dict[str, Any]:
        """执行工具，返回结果"""
        raise NotImplementedError


class CalculatorTool(Tool):
    """计算器工具"""
    
    def __init__(self):
        super().__init__(
            name="calculator",
            description="执行数学计算，支持基本的四则运算、幂运算等"
        )
    
    def execute(self, expression: str) -> Dict[str, Any]:
        """执行数学表达式计算"""
        try:
            # 安全的数学表达式评估
            allowed_chars = "0123456789+-*/().**"
            if any(c not in allowed_chars for c in expression.replace(" ", "")):
                return {
                    "success": False,
                    "error": "表达式包含不允许的字符",
                    "result": None
                }
            
            result = eval(expression)
            return {
                "success": True,
                "result": result,
                "expression": expression
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "result": None
            }


class FileOperationTool(Tool):
    """文件操作工具"""
    
    def __init__(self):
        super().__init__(
            name="file_ops",
            description="文件操作工具：读取、写入、列出文件"
        )
    
    def execute(self, operation: str, **kwargs) -> Dict[str, Any]:
        """执行文件操作"""
        try:
            if operation == "read":
                filepath = kwargs.get("filepath")
                with open(filepath, 'r', encoding='utf-8') as f:
                    content = f.read()
                return {
                    "success": True,
                    "operation": "read",
                    "filepath": filepath,
                    "content": content
                }
            
            elif operation == "write":
                filepath = kwargs.get("filepath")
                content = kwargs.get("content", "")
                with open(filepath, 'w', encoding='utf-8') as f:
                    f.write(content)
                return {
                    "success": True,
                    "operation": "write",
                    "filepath": filepath,
                    "message": "文件写入成功"
                }
            
            elif operation == "list":
                directory = kwargs.get("directory", ".")
                files = os.listdir(directory)
                return {
                    "success": True,
                    "operation": "list",
                    "directory": directory,
                    "files": files
                }
            
            else:
                return {
                    "success": False,
                    "error": f"不支持的操作: {operation}"
                }
                
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }


class WeatherTool(Tool):
    """天气查询工具（模拟）"""
    
    def __init__(self):
        super().__init__(
            name="weather",
            description="查询指定城市的天气信息"
        )
    
    def execute(self, city: str) -> Dict[str, Any]:
        """查询天气（模拟数据）"""
        # 模拟天气数据
        weather_data = {
            "北京": {"temperature": "22°C", "condition": "晴", "humidity": "45%"},
            "上海": {"temperature": "25°C", "condition": "多云", "humidity": "60%"},
            "深圳": {"temperature": "28°C", "condition": "小雨", "humidity": "80%"},
            "广州": {"temperature": "27°C", "condition": "阴", "humidity": "70%"}
        }
        
        if city in weather_data:
            return {
                "success": True,
                "city": city,
                "weather": weather_data[city],
                "timestamp": datetime.now().isoformat()
            }
        else:
            return {
                "success": False,
                "error": f"暂不支持查询{city}的天气",
                "supported_cities": list(weather_data.keys())
            }


class SystemCommandTool(Tool):
    """系统命令执行工具"""
    
    def __init__(self):
        super().__init__(
            name="system_cmd",
            description="执行系统命令（限制安全命令）"
        )
        # 允许的安全命令
        self.allowed_commands = ["ls", "pwd", "date", "whoami", "uname"]
    
    def execute(self, command: str) -> Dict[str, Any]:
        """执行系统命令"""
        try:
            cmd_parts = command.split()
            if not cmd_parts or cmd_parts[0] not in self.allowed_commands:
                return {
                    "success": False,
                    "error": f"不允许执行命令: {command}",
                    "allowed_commands": self.allowed_commands
                }
            
            result = subprocess.run(
                command, 
                shell=True, 
                capture_output=True, 
                text=True,
                timeout=10
            )
            
            return {
                "success": True,
                "command": command,
                "stdout": result.stdout,
                "stderr": result.stderr,
                "return_code": result.returncode
            }
            
        except subprocess.TimeoutExpired:
            return {
                "success": False,
                "error": "命令执行超时"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }


class ToolRegistry:
    """工具注册表"""
    
    def __init__(self):
        self.tools = {}
        self._register_default_tools()
    
    def _register_default_tools(self):
        """注册默认工具"""
        default_tools = [
            CalculatorTool(),
            FileOperationTool(),
            WeatherTool(),
            SystemCommandTool()
        ]
        
        for tool in default_tools:
            self.register_tool(tool)
    
    def register_tool(self, tool: Tool):
        """注册工具"""
        self.tools[tool.name] = tool
    
    def get_tool(self, name: str) -> Tool:
        """获取工具"""
        return self.tools.get(name)
    
    def list_tools(self) -> List[Dict[str, str]]:
        """列出所有工具"""
        return [
            {
                "name": tool.name,
                "description": tool.description
            }
            for tool in self.tools.values()
        ]
    
    def execute_tool(self, tool_name: str, **kwargs) -> Dict[str, Any]:
        """执行工具"""
        tool = self.get_tool(tool_name)
        if not tool:
            return {
                "success": False,
                "error": f"未找到工具: {tool_name}",
                "available_tools": list(self.tools.keys())
            }
        
        return tool.execute(**kwargs)