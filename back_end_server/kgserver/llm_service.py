import os
import json
import requests

LLM_BASE_URL = os.getenv('LLM_BASE_URL', 'http://localhost:11434/v1')
LLM_MODEL = os.getenv('LLM_MODEL', 'qwen2.5:7b')
LLM_API_KEY = os.getenv('LLM_API_KEY', 'ollama')


def chat(prompt: str, system: str = '', temperature: float = 0.7) -> str:
    messages = []
    if system:
        messages.append({'role': 'system', 'content': system})
    messages.append({'role': 'user', 'content': prompt})

    resp = requests.post(
        f'{LLM_BASE_URL}/chat/completions',
        headers={
            'Authorization': f'Bearer {LLM_API_KEY}',
            'Content-Type': 'application/json'
        },
        json={
            'model': LLM_MODEL,
            'messages': messages,
            'temperature': temperature,
            'max_tokens': 800
        },
        timeout=60
    )
    resp.raise_for_status()
    data = resp.json()
    if 'choices' in data and len(data['choices']) > 0:
        return data['choices'][0]['message']['content']
    return data.get('text', '')


def extract_entities(question: str) -> dict:
    system = '''你是历史信息抽取专家。从用户的历史问题中提取：
1. entities：问题中提到的具体历史事件名称（列表）
2. intent：问题意图（从以下选择：cause=为什么/原因, follow=然后/之后/影响, enable=条件/基础, person=人物, general=一般查询）

只返回JSON，不要其他内容。格式：{"entities": ["事件1", "事件2"], "intent": "cause"}'''

    result = chat(question, system, temperature=0.1)
    try:
        clean = result.strip().replace('```json', '').replace('```', '').strip()
        return json.loads(clean)
    except Exception:
        return {'entities': [question[:20]], 'intent': 'general'}
