#!/usr/bin/env python3
"""Append one line about a posted plan to log/published.md. Usage: log_post.py queue/x.json out/post_result.json"""
import datetime, json, os, sys

plan = json.load(open(sys.argv[1], encoding='utf-8'))
res = json.load(open(sys.argv[2], encoding='utf-8'))
ist = datetime.datetime.utcnow() + datetime.timedelta(hours=5, minutes=30)
line = ' | '.join([
    ist.strftime('%Y-%m-%d'),
    plan.get('topic', plan['slug']) + ' [brainrot] {fmt:' + plan.get('format', 'fact') + '}',
    plan.get('style', 'Paper Atlas'),
    plan['title'],
    res.get('youtube', 'failed'),
    res.get('instagram', 'failed'),
    res.get('facebook', 'failed'),
])
os.makedirs('log', exist_ok=True)
path = 'log/published.md'
prefix = ''
if os.path.exists(path):
    data = open(path, encoding='utf-8').read()
    if data and not data.endswith('\n'):
        prefix = '\n'
with open(path, 'a', encoding='utf-8') as f:
    f.write(prefix + line + '\n')
print(line)
