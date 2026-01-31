import requests
import os
import json
from log.logger import logger

class FeishuSender:
    def __init__(self):
        self.webhook = os.getenv("FEISHU_WEBHOOK")

    def send_markdown(self, title, text):
        if not self.webhook:
            logger.warning("Feishu webhook not set, skipping message send.")
            return

        headers = {'Content-Type': 'application/json'}
        # 构造飞书卡片消息
        data = {
            "msg_type": "interactive",
            "card": {
                "header": {
                    "title": {
                        "tag": "plain_text",
                        "content": title
                    },
                    "template": "blue"
                },
                "elements": [
                    {
                        "tag": "div",
                        "text": {
                            "tag": "lark_md",
                            "content": text
                        }
                    }
                ]
            }
        }
        
        try:
            response = requests.post(self.webhook, headers=headers, data=json.dumps(data))
            if response.status_code == 200:
                res_json = response.json()
                if res_json.get("code") == 0:
                    logger.info("Message sent to Feishu successfully.")
                else:
                    logger.error(f"Failed to send message to Feishu: {res_json}")
            else:
                logger.error(f"Failed to send message to Feishu: {response.text}")
        except Exception as e:
            logger.error(f"Error sending message to Feishu: {e}")

class DingTalkSender:
    def __init__(self):
        self.webhook = os.getenv("DINGTALK_WEBHOOK")

    def send_markdown(self, title, text):
        if not self.webhook:
            logger.warning("DingTalk webhook not set, skipping message send.")
            return

        headers = {'Content-Type': 'application/json'}
        data = {
            "msgtype": "markdown",
            "markdown": {
                "title": title,
                "text": text
            }
        }
        try:
            response = requests.post(self.webhook, headers=headers, data=json.dumps(data))
            if response.status_code == 200:
                logger.info("Message sent to DingTalk successfully.")
            else:
                logger.error(f"Failed to send message to DingTalk: {response.text}")
        except Exception as e:
            logger.error(f"Error sending message to DingTalk: {e}")

# 优先使用飞书，如果未配置飞书则尝试钉钉
if os.getenv("FEISHU_WEBHOOK"):
    sender = FeishuSender()
    logger.info("Using FeishuSender")
else:
    sender = DingTalkSender()
    logger.info("Using DingTalkSender")
