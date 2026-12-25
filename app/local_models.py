"""Read model inventories only from loopback. Never pull models or follow redirects."""
import json
import os
import re
from urllib.parse import urlsplit

import requests

LM_PREFIX = 'LM Studio · '
NETWORK_ERRORS = (requests.RequestException, ValueError, TypeError, KeyError)
NON_CHAT = re.compile(r'embed|rerank|(?:^|[/_.:-])(?:bge|e5|bert|nomic-bert)(?:$|[/_.:-])', re.I)


def base_url(provider):
    if provider == 'ollama':
        host = os.environ.get('OLLAMA_HOST', '').strip()
        if host:
            try:
                parsed = urlsplit(host if '://' in host else 'http://' + host)
                if parsed.hostname in ('localhost', '127.0.0.1', '0.0.0.0', '::1', '::'):
                    port = parsed.port or 11434
                    loopback = '[::1]' if parsed.hostname in ('::1', '::') else '127.0.0.1'
                    return f'http://{loopback}:{port}'
            except ValueError:
                pass
        return 'http://127.0.0.1:11434'
    port = os.environ.get('ASC_LM_STUDIO_PORT', '1234')
    if not re.fullmatch(r'[0-9]{1,5}', port) or not 1 <= int(port) <= 65535:
        port = '1234'
    return 'http://127.0.0.1:' + port


def local_request(session, method, url, **kwargs):
    session.trust_env = False
    response = session.request(method, url, allow_redirects=False, **kwargs)
    if response.status_code != 200:
        detail = ''
        try:
            detail = ' '.join(response.text.split())[:300]
        except Exception:
            detail = ''
        response.close()
        message = f'Local model service returned HTTP {response.status_code}'
        if detail:
            message += ': ' + detail
        raise ValueError(message)
    return response


def inventory_url(provider):
    return base_url(provider) + ('/api/v1/models' if provider == 'lmstudio' else '/api/tags')


def inventory(session, provider):
    url = inventory_url(provider)
    with local_request(session, 'GET', url, timeout=(1, 3)) as response:
        return parse_inventory(provider, response.json())


def parse_inventory(provider, data):
    lm = provider == 'lmstudio'
    if not isinstance(data, dict) or not isinstance(data.get('models'), list):
        raise ValueError('Invalid model list')
    found = {}
    for item in data['models']:
        if not isinstance(item, dict):
            continue
        name = item.get('key') if lm else item.get('name') or item.get('model')
        if not isinstance(name, str) or not name.isprintable() or not name.strip() or len(name) > 512:
            continue
        if lm:
            if item.get('type') != 'llm':
                continue
            name = LM_PREFIX + name
        else:
            if name == 'ZCode' or name.startswith(LM_PREFIX) or item.get('remote_host') or item.get('remote_model'):
                continue
            if re.search(r'[:_-]cloud(?:$|[-:])', name, re.I):
                continue
            details = item.get('details') or {}
            family = details.get('family', '') if isinstance(details, dict) else ''
            caps = item.get('capabilities')
            if isinstance(caps, list) and caps:
                if 'completion' not in caps:
                    continue
            elif NON_CHAT.search(name) or NON_CHAT.search(str(family)):
                continue
        found[name] = dict(item, name=name)
    return list(found.values())


def discover(session):
    """A missing service must not hide the other one."""
    models, online = [], []
    for provider in ('ollama', 'lmstudio'):
        try:
            models.extend(inventory(session, provider))
            online.append(provider)
        except NETWORK_ERRORS:
            continue
    return models, online


def choose(models, preferred=''):
    names = [entry['name'] for entry in models]
    if preferred and preferred in names:
        return preferred
    if not names:
        return ''
    # Prefer the smallest local Ollama model on first use, then a stable name.
    def key(entry):
        size = entry.get('size') or entry.get('size_bytes')
        return (entry['name'].startswith(LM_PREFIX),
                size if isinstance(size, (int, float)) and size > 0 else float('inf'),
                entry['name'].casefold())
    return min(models, key=key)['name']


def require_model(models, requested):
    if not models:
        raise ValueError('没有可用的本地对话模型。请启动 Ollama 或 LM Studio 本地服务，安装对话模型后刷新。')
    if requested and requested not in [entry['name'] for entry in models]:
        raise ValueError('所选本地模型已不可用，请刷新并重新选择：' + str(requested))
    return choose(models, requested)


def lm_chat(session, model, messages, schema, max_tokens):
    body = dict(model=model[len(LM_PREFIX):], messages=messages, temperature=0,
                max_tokens=max_tokens, stream=False,
                response_format={'type': 'json_schema', 'json_schema': {
                    'name': 'asc_result', 'schema': schema, 'strict': True}})
    url = base_url('lmstudio') + '/v1/chat/completions'
    with local_request(session, 'POST', url, json=body, timeout=(5, 300)) as response:
        result = response.json()
    choices = result.get('choices') if isinstance(result, dict) else None
    if not choices or not isinstance(choices[0], dict):
        raise ValueError('LM Studio 未返回模型回答')
    if choices[0].get('finish_reason') == 'length':
        raise ValueError('模型输出被截断')
    content = choices[0].get('message', {}).get('content')
    if not isinstance(content, str) or len(content) > 40000:
        raise ValueError('LM Studio 输出无效或超过上限')
    return json.loads(content)


def unload(session, model):
    if not model or model == 'ZCode' or model.startswith(LM_PREFIX):
        return
    with local_request(session, 'POST', base_url('ollama') + '/api/generate',
                       json={'model': model, 'keep_alive': 0}, timeout=5):
        pass
