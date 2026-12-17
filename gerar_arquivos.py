#!/usr/bin/env python3
"""Gera arquivos.json (lista de tudo que o app guarda para funcionar offline).
Rode DE NOVO sempre que mudar qualquer arquivo do site (index.html, midia/...):
    python gerar_arquivos.py
Sem isso, o app instalado não percebe as mudanças."""
import hashlib, json, os, datetime
RAIZ = os.path.dirname(os.path.abspath(__file__))
IGNORA_DIRS = {'.git', 'node_modules', '__pycache__'}
IGNORA_ARQ = {'arquivos.json', 'sw.js', 'gerar_arquivos.py', '.gitignore'}
def ignora(nome):
    return nome in IGNORA_ARQ or nome.startswith('index_ANTES_') or nome.endswith('.md') or nome.endswith('.zip')
def hash12(caminho):
    h = hashlib.sha1()
    with open(caminho, 'rb') as f:
        for bloco in iter(lambda: f.read(1 << 20), b''):
            h.update(bloco)
    return h.hexdigest()[:12]
arquivos = []
for pasta, dirs, nomes in os.walk(RAIZ):
    dirs[:] = sorted(d for d in dirs if d not in IGNORA_DIRS)
    for n in sorted(nomes):
        if ignora(n): continue
        c = os.path.join(pasta, n)
        arquivos.append({'url': os.path.relpath(c, RAIZ).replace(os.sep, '/'), 'tam': os.path.getsize(c), 'h': hash12(c)})
arquivos.sort(key=lambda a: a['url'])
versao = hashlib.sha1(''.join(a['url'] + a['h'] for a in arquivos).encode()).hexdigest()[:10]
agora = datetime.datetime.now().strftime('%Y-%m-%dT%H:%M')
with open(os.path.join(RAIZ, 'arquivos.json'), 'w', encoding='utf-8') as f:
    json.dump({'versao': versao, 'data': agora, 'arquivos': arquivos}, f, ensure_ascii=False, indent=1)
tot = sum(a['tam'] for a in arquivos)
print(f'{len(arquivos)} arquivos, {tot/1048576:.0f} MB, versão {versao}')
