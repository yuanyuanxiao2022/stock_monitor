import os
import requests
import json
from log.logger import logger

class LLMClient:
    def __init__(self):
        self.api_key = os.getenv("DEEPSEEK_API_KEY")
        # Default to Qwen (Aliyun) if not set
        self.base_url = os.getenv("DEEPSEEK_BASE_URL", "https://dashscope.aliyuncs.com/compatible-mode/v1")
        self.model = os.getenv("DEEPSEEK_MODEL", "qwen-max")

    def analyze(self, prompt):
        if not self.api_key:
            logger.warning("API key not set (DEEPSEEK_API_KEY).")
            return "Analysis skipped."
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        # 构造请求数据
        data = {
            "model": self.model,
            "messages": [
                {"role": "user", "content": prompt}
            ],
            "stream": False
        }
        
        try:
            # 拼接完整的 URL
            # 如果 base_url 包含 /v1，则追加 /chat/completions
            # 否则可能需要根据具体 API 文档调整
            url = self.base_url.rstrip('/') + "/chat/completions"
            
            logger.info(f"Calling LLM API: {url} with model {self.model}")
            
            response = requests.post(url, headers=headers, json=data, timeout=60)
            response.raise_for_status()
            
            result = response.json()
            # 兼容 OpenAI 格式的响应
            if 'choices' in result and len(result['choices']) > 0:
                content = result['choices'][0]['message']['content']
                return content
            else:
                logger.error(f"Unexpected API response format: {result}")
                return "Analysis failed: Unexpected response format."
            
        except Exception as e:
            logger.error(f"LLM API call failed: {e}")
            return f"Analysis failed: {e}"

# Alias for backward compatibility
DeepSeekClient = LLMClient
