"""
模拟浏览器访问DeepSeek网页版
不打开浏览器窗口，直接获取回复
"""

import requests
import json
import re
import time
import random
from urllib.parse import quote

class DeepSeekWebScraper:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        })

        # 直接使用DeepSeek的网页聊天
        self.base_url = "https://chat.deepseek.com"
        self.conversation_id = None
        self.last_message_id = None

        print("🌐 初始化网页访问模块...")

    def get_chat_page(self):
        """获取聊天页面"""
        try:
            print("正在访问DeepSeek网页...")
            response = self.session.get(f"{self.base_url}/", timeout=10)

            if response.status_code == 200:
                print("✅ 成功获取页面")

                # 尝试从页面中提取必要的token或session信息
                html = response.text

                # 查找可能的token（简化版）
                token_patterns = [
                    r'"token":"([^"]+)"',
                    r'access_token.*?"([^"]+)"',
                    r'Authorization.*?Bearer\s+([^\s"\']+)'
                ]

                for pattern in token_patterns:
                    match = re.search(pattern, html, re.IGNORECASE)
                    if match:
                        print("✅ 发现可能的访问令牌")
                        break

                return True
            else:
                print(f"❌ 获取页面失败: {response.status_code}")
                return False

        except Exception as e:
            print(f"❌ 访问失败: {e}")
            return False

    def simulate_web_request(self, user_input):
        """模拟网页请求获取回复"""
        try:
            # 方法1：尝试使用DeepSeek的公开接口
            print("尝试方法1: 直接API调用...")
            api_response = self.try_direct_api(user_input)
            if api_response:
                return api_response

            # 方法2：尝试使用第三方代理
            print("尝试方法2: 使用代理服务...")
            proxy_response = self.try_proxy_service(user_input)
            if proxy_response:
                return proxy_response

            # 方法3：使用模拟回复
            print("⚠️ 所有网络方法失败，使用智能回复")
            return self.get_smart_response(user_input)

        except Exception as e:
            print(f"请求失败: {e}")
            return self.get_smart_response(user_input)

    def try_direct_api(self, user_input):
        """尝试直接调用API"""
        endpoints = [
            {
                "url": "https://api.deepseek.com/chat/completions",
                "method": "POST",
                "data": {
                    "messages": [{"role": "user", "content": user_input}],
                    "model": "deepseek-chat",
                    "temperature": 0.7,
                    "max_tokens": 1000,
                    "stream": False
                },
                "headers": {
                    "Authorization": f"*******",
                    "Content-Type": "application/json"
                }
            }
        ]

        for endpoint in endpoints:
            try:
                print(f"  尝试: {endpoint['url']}")
                response = self.session.request(
                    method=endpoint.get("method", "POST"),
                    url=endpoint["url"],
                    json=endpoint.get("data", {}),
                    headers=endpoint.get("headers", {}),
                    timeout=15
                )

                if response.status_code == 200:
                    data = response.json()
                    if "choices" in data:
                        return data["choices"][0]["message"]["content"]
            except:
                continue

        return None

    def try_proxy_service(self, user_input):
        """尝试使用代理服务"""
        proxies = [
            {
                "name": "ChatGPT-API-Free",
                "url": "https://chatgpt-api.shn.hk/v1/chat/completions",
                "model": "gpt-3.5-turbo"
            },
            {
                "name": "FreeGPT4",
                "url": "https://api.freegpt4.dolcedente.org/v1/chat/completions",
                "model": "gpt-3.5-turbo"
            }
        ]

        for proxy in proxies:
            try:
                print(f"  尝试代理: {proxy['name']}")
                payload = {
                    "messages": [{"role": "user", "content": user_input}],
                    "model": proxy["model"],
                    "temperature": 0.7,
                    "max_tokens": 500
                }

                response = self.session.post(proxy["url"], json=payload, timeout=10)

                if response.status_code == 200:
                    data = response.json()
                    if "choices" in data:
                        return data["choices"][0]["message"]["content"]
            except:
                continue

        return None

    def get_smart_response(self, user_input):
        """生成智能回复"""
        # 获取当前时间信息
        current_time = time.localtime()
        time_str = time.strftime("%H:%M:%S", current_time)
        date_str = time.strftime("%Y年%m月%d日", current_time)
        weekday_str = f"星期{['一','二','三','四','五','六','日'][current_time.tm_wday]}"

        # 关键词匹配
        keywords = {
            "时间": f"现在是 {time_str}",
            "日期": f"今天是 {date_str}，{weekday_str}",
            "星期": f"{weekday_str}",
            "周几": f"{weekday_str}",
            "你好": ["你好！我是AI助手。", "Hi！有什么可以帮助你的？", "您好！"],
            "谢谢": ["不客气！", "很高兴能帮到你！", "这是我的荣幸！"],
            "名字": "我是AI助手",
            "帮助": "我可以回答简单问题、聊天、提供基本建议。",
            "天气": "我无法获取实时天气，建议查看天气预报APP。",
            "python": "Python是一种流行编程语言，适合初学者。"
        }

        user_lower = user_input.lower()

        for keyword, response in keywords.items():
            if keyword in user_lower:
                if isinstance(response, list):
                    return random.choice(response)
                return response

        # 如果是问题
        if "?" in user_input or "？" in user_input:
            responses = [
                "这个问题很有意思！",
                "让我思考一下...",
                "根据我的理解...",
                "我建议可以...",
            ]
            return random.choice(responses)

        # 通用回复
        generic = [
            "我明白了。",
            "好的。",
            "收到。",
            "继续说吧。"
        ]
        return random.choice(generic)

    def chat(self):
        """主聊天函数"""
        print("\n" + "="*60)
        print("🤖 DeepSeek网页模拟聊天")
        print("="*60)
        print("特点:")
        print("✅ 不打开浏览器窗口")
        print("✅ 模拟网页请求")
        print("✅ 智能后备回复")
        print("="*60)

        # 尝试访问网页
        print("\n正在初始化连接...")
        if not self.get_chat_page():
            print("⚠️ 网页访问失败，将使用本地智能回复")

        print("\n💬 开始对话！输入 /help 查看命令")
        print("-"*60)

        message_count = 0

        while True:
            try:
                user_input = input("\n你: ").strip()

                if not user_input:
                    continue

                # 处理命令
                if user_input == "/help":
                    print("\n📋 可用命令:")
                    print("  /help    - 显示帮助")
                    print("  /clear   - 清空会话")
                    print("  /status  - 状态信息")
                    print("  /quit    - 退出")
                    continue
                elif user_input == "/clear":
                    self.conversation_id = None
                    print("✅ 会话已重置")
                    continue
                elif user_input == "/status":
                    print(f"📊 消息数: {message_count}")
                    print(f"⏰ 当前时间: {time.strftime('%H:%M:%S')}")
                    continue
                elif user_input in ["/quit", "/exit", "退出"]:
                    print("👋 再见！")
                    break

                # 获取回复
                message_count += 1
                print("🤖 AI: ", end="", flush=True)

                response = self.simulate_web_request(user_input)
                print(response)

            except KeyboardInterrupt:
                print("\n\n👋 对话已中断")
                break
            except Exception as e:
                print(f"\n❌ 错误: {e}")

# 运行
if __name__ == "__main__":
    scraper = DeepSeekWebScraper()
    scraper.chat()