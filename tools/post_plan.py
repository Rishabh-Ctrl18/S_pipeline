#!/usr/bin/env python3
"""Publish a rendered plan to YouTube, Instagram and Facebook through Zapier MCP.
Usage: post_plan.py queue/x.json out   (needs env ZAPIER_MCP_TOKEN and GITHUB_REPOSITORY)
The three videos (-yt, -ig, -fb) must already be on the media branch of this repo.
Writes out/post_result.json and, if anything was posted, any_success=true to GITHUB_OUTPUT."""
import asyncio, json, os, re, sys, time, urllib.request
from fastmcp import Client
from fastmcp.client.transports import StreamableHttpTransport

plan_path, out_dir = sys.argv[1], sys.argv[2]
plan = json.load(open(plan_path, encoding='utf-8'))
slug = plan['slug']
REPO = os.environ['GITHUB_REPOSITORY']

YT_CONN = '029728f3-07f8-87a2-884e-7d24378f2a14'
IG_CONN = '02bf53b4-7cd9-8051-bf26-11f9db0e3587'
FB_CONN = '029c190d-4307-8301-908b-846398466995'
IG_PAGE = '17841445631852609'
FB_PAGE = '1481904638332867'

title = plan['title']
title_plain = re.sub(r'\s*#shorts\s*$', '', title, flags=re.I).strip()
tags = list(plan.get('tags', []))[:5]
hashtags = ' '.join('#' + re.sub(r'[^A-Za-z0-9]', '', t) for t in tags if re.sub(r'[^A-Za-z0-9]', '', t))
desc = plan.get('description', title_plain)


def head_len(url):
    try:
        req = urllib.request.Request(url, method='HEAD')
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, int(r.headers.get('Content-Length', '-1'))
    except Exception:
        return 0, -1


def find_urls():
    for repo in (REPO, REPO.lower()):
        base = 'https://raw.githubusercontent.com/%s/media/' % repo
        urls, good = {}, True
        for tag in ('yt', 'ig', 'fb'):
            size = os.path.getsize(os.path.join(out_dir, '%s-%s.mp4' % (slug, tag)))
            url = base + '%s-%s.mp4' % (slug, tag)
            for _ in range(12):
                st, ln = head_len(url)
                if st == 200 and ln == size:
                    break
                time.sleep(15)
            else:
                good = False
                break
            urls[tag] = url
        if good:
            return urls
    return None


def text_of(res):
    out = []
    for c in getattr(res, 'content', None) or []:
        t = getattr(c, 'text', None)
        if t:
            out.append(t)
    return '\n'.join(out)


async def call(client, tool, args):
    try:
        res = await client.call_tool(tool, args)
        return True, text_of(res)
    except Exception as e:
        return False, str(e)


def find_id(txt):
    m = re.search(r'"id"\s*:\s*"?([A-Za-z0-9_-]+)', txt)
    return m.group(1) if m else None


async def post_youtube(client, url):
    args = {'action': 'upload_video', 'selected_api': 'YouTubeV4CLIAPI', 'tool_name': 'youtube_upload_video', 'connection_id': YT_CONN,
            'params': {'video': url, 'title': title,
                       'description': desc + '\n\nSubscribe for a new Short every day.\n' + hashtags + ' #shorts',
                       'tags': tags, 'category_id': str(plan.get('category_id', '27')), 'privacy_status': 'public',
                       'made_for_kids': False, 'embeddable': True, 'notify_subscribers': True,
                       'default_language': 'en', 'license': 'youtube'}}
    for attempt in range(3):
        ok, txt = await call(client, 'execute_zapier_write_action', args)
        print('YouTube attempt', attempt + 1, ok, txt[:300], flush=True)
        if ok:
            vid = find_id(txt)
            return 'https://www.youtube.com/watch?v=%s' % vid if vid else 'uploaded (id unknown)'
        if '429' in txt or 'Too Many' in txt:
            await asyncio.sleep(70)
            continue
        break
    return 'failed'


async def post_instagram(client, url):
    caption = '%s 🤯\n\nFollow for a new fact every day.\n\n%s' % (title_plain, hashtags)
    args = {'action': 'publish_video', 'selected_api': 'InstagramBusinessCLIAPI', 'tool_name': 'instagram_for_business_publish_video',
            'connection_id': IG_CONN, 'params': {'instagramPageId': IG_PAGE, 'video': url, 'caption': caption}}
    for attempt in range(6):
        ok, txt = await call(client, 'execute_zapier_write_action', args)
        print('Instagram attempt', attempt + 1, ok, txt[:300], flush=True)
        if ok:
            mid = find_id(txt)
            return 'IG id %s' % mid if mid else 'posted (id unknown)'
        low = txt.lower()
        if 'still processing' in low or 'in progress' in low:
            await asyncio.sleep(90)
            continue
        break
    return 'failed'


async def post_facebook(client, url):
    args = {'action': 'page_video', 'selected_api': 'FacebookV2CLIAPI', 'tool_name': 'facebook_pages_create_page_video',
            'connection_id': FB_CONN,
            'params': {'page': FB_PAGE, 'source': url, 'title': title_plain,
                       'description': desc + '\n\nFollow for a new fact every day.\n\n' + hashtags}}
    ok, txt = await call(client, 'execute_zapier_write_action', args)
    print('Facebook', ok, txt[:300], flush=True)
    if ok:
        fid = find_id(txt)
        return 'https://www.facebook.com/reel/%s' % fid if fid else 'posted (id unknown)'
    return 'failed'


async def main():
    res = {'youtube': 'failed', 'instagram': 'failed', 'facebook': 'failed'}
    try:
        urls = find_urls()
        if not urls:
            print('The video files are not reachable by URL, nothing was posted.')
        else:
            transport = StreamableHttpTransport('https://mcp.zapier.com/api/v1/connect',
                                                headers={'Authorization': 'Bearer ' + os.environ['ZAPIER_MCP_TOKEN']})
            async with Client(transport=transport) as client:
                res['youtube'] = await post_youtube(client, urls['yt'])
                res['instagram'] = await post_instagram(client, urls['ig'])
                res['facebook'] = await post_facebook(client, urls['fb'])
    except Exception as e:
        print('Posting stopped with an error:', e)
    json.dump(res, open(os.path.join(out_dir, 'post_result.json'), 'w'))
    print('RESULT', res)
    if any(v != 'failed' for v in res.values()) and os.environ.get('GITHUB_OUTPUT'):
        with open(os.environ['GITHUB_OUTPUT'], 'a') as f:
            f.write('any_success=true\n')


asyncio.run(main())
