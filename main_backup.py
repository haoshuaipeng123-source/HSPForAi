"""
简单的AI对话程序（备选方案）
使用多个免费API，自动切换
"""

import requests
import json
from datetime import datetime

# 多个API端点作为备选
API_ENDPOINTS = [
    {
        "name": "Hugging Face Router",
        "url": "https://router.huggingface.co/models/Qwen/Qwen2.5-0.5B-Instruct",
        "headers": {"Content-Type": "application/json"}
    },
    {
        "name": "Hugging Face Inference",
        "url": "https://api-inference.huggingface.co/models/Qwen/Qwen2.5-0.5B-Instruct",
        "headers": {"Content-Type": "application/json"}
    }
]

current_api_index = 0

def get_ai_response(user_input, conversation_history):
    """
    获取AI回复（自动尝试多个API端点）
    """
    global current_api_index
    
    for attempt in range(len(API_ENDPOINTS)):
        api = API_ENDPOINTS[current_api_index]
        
        try:
            # 构建对话格式
            messages = conversation_history + [{"role": "user", "content": user_input}]
            
            # 准备请求数据
            payload = {
                "inputs": messages,
                "parameters": {
                    "max_new_tokens": 512,
                    "temperature": 0.7,
                    "return_full_text": False
                }
            }
            
            # 发送请求
            response = requests.post(
                api["url"], 
                headers=api["headers"], 
                json=payload, 
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                # 处理不同的响应格式
                if isinstance(result, list) and len(result) > 0:
                    if isinstance(result[0], dict):
                        ai_response = result[0].get("generated_text", "").strip()
                    else:
                        ai_response = str(result[0]).strip()
                elif isinstance(result, dict):
                    ai_response = result.get("generated_text", "").strip()
                else:
                    ai_response = str(result).strip()
                
                if ai_response:
                    return ai_response
                return "抱歉，我没有理解您的问题，请再试一次。"
            elif response.status_code == 503:
                # 切换到下一个API
                current_api_index = (current_api_index + 1) % len(API_ENDPOINTS)
                if attempt < len(API_ENDPOINTS) - 1:
                    continue
                return "模型正在加载中，请稍候几秒后重试..."
            else:
                # 尝试下一个API
                current_api_index = (current_api_index + 1) % len(API_ENDPOINTS)
                if attempt < len(API_ENDPOINTS) - 1:
                    continue
                return f"API请求失败: {response.status_code} - {response.text[:100]}"
                
        except requests.exceptions.Timeout:
            # 尝试下一个API
            current_api_index = (current_api_index + 1) % len(API_ENDPOINTS)
            if attempt < len(API_ENDPOINTS) - 1:
                continue
            return "请求超时，请检查网络连接后重试。"
        except requests.exceptions.RequestException as e:
            # 尝试下一个API
            current_api_index = (current_api_index + 1) % len(API_ENDPOINTS)
            if attempt < len(API_ENDPOINTS) - 1:
                continue
            return f"网络错误: {str(e)}"
        except Exception as e:
            return f"发生错误: {str(e)}"
    
    return "所有API端点都不可用，请稍后重试。"

def chat_with_ai():
    """
    与AI进行对话的主函数
    """
    print("=" * 50)
    print("AI对话程序（多API备选版）")
    print("自动切换多个免费API，提高可用性")
    print("输入 'quit' 或 'exit' 退出程序")
    print("=" * 50)
    print()
    
    # 存储对话历史
    conversation_history = [
        {
            "role": "system",
            "content": "你是一个友好、乐于助人的AI助手。请用中文回答用户的问题。"
        }
    ]
    
    print("准备就绪！开始对话吧！\n")
    
    while True:
        # 获取用户输入
        user_input = input("你: ").strip()
        
        # 检查退出命令
        if user_input.lower() in ['quit', 'exit', '退出', 'q']:
            print("\n再见！")
            break
        
        if not user_input:
            print("请输入有效的问题...")
            continue
        
        # 获取AI回复
        print("\nAI: ", end="", flush=True)
        ai_response = get_ai_response(user_input, conversation_history)
        print(ai_response)
        print()
        
        # 更新对话历史
        conversation_history.append({"role": "user", "content": user_input})
        conversation_history.append({"role": "assistant", "content": ai_response})
        
        # 限制历史长度，避免请求过大
        if len(conversation_history) > 20:
            conversation_history = [conversation_history[0]] + conversation_history[-18:]

if __name__ == '__main__':
    chat_with_ai()
