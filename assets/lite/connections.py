"""Render VLESS links from the authoritative LITE installation state."""
from urllib.parse import urlencode


def links(state):
    client = state['client']['uuid']
    result = []
    if 'reality' in state:
        reality = state['reality']
        query = urlencode({
            'encryption': 'none', 'security': 'reality', 'type': 'tcp',
            'flow': 'xtls-rprx-vision', 'fp': 'firefox', 'sni': reality['domain'],
            'pbk': reality['public_key'], 'sid': reality['short_id'],
        })
        result.append(f"vless://{client}@{reality['domain']}:443?{query}#REALITY")
    if 'xhttp' in state:
        xhttp = state['xhttp']
        query = urlencode({
            'encryption': 'none', 'security': 'tls', 'type': 'xhttp',
            'mode': 'stream-one', 'alpn': 'h2', 'fp': 'firefox',
            'sni': xhttp['domain'], 'path': xhttp['path'],
        })
        result.append(f"vless://{client}@{xhttp['domain']}:443?{query}#XHTTP")
    return result
