#!/usr/bin/env python3
"""Check that the Zapier MCP token works and that YouTube, Instagram and Facebook Pages are enabled on that server."""
import asyncio, os, sys
from fastmcp import Client
from fastmcp.client.transports import StreamableHttpTransport

YT_CONN = '029728f3-07f8-87a2-884e-7d24378f2a14'
TOKEN = os.environ.get('ZAPIER_MCP_TOKEN', '').strip()
if not TOKEN:
    print('FAIL: ZAPIER_MCP_TOKEN is empty. In GitHub open Settings > Secrets and variables > Actions and check that a REPOSITORY secret named exactly ZAPIER_MCP_TOKEN exists and holds the token.')
    sys.exit(1)
transport = StreamableHttpTransport('https://mcp.zapier.com/api/v1/connect',
                                    headers={'Authorization': 'Bearer ' + TOKEN})

def text_of(res):
    out = []
    for c in getattr(res, 'content', None) or []:
        t = getattr(c, 'text', None)
        if t:
            out.append(t)
    return '\n'.join(out)

async def main():
    bad = 0
    async with Client(transport=transport) as client:
        tools = await client.list_tools()
        print('TOOLS:', [t.name for t in tools])
        res = await client.call_tool('inspect_zapier_actions', {})
        txt = text_of(res)
        for name, api in (('YouTube', 'YouTubeV4CLIAPI'), ('Instagram', 'InstagramBusinessCLIAPI'), ('Facebook Pages', 'FacebookV2CLIAPI')):
            ok = api in txt
            print('PASS' if ok else 'FAIL', name, 'is enabled on this Zapier server')
            bad += 0 if ok else 1
        res = await client.call_tool('execute_zapier_read_action', {
            'action': 'find_video', 'selected_api': 'YouTubeV4CLIAPI', 'tool_name': 'youtube_find_video',
            'connection_id': YT_CONN,
            'params': {'channel_id': 'UCQKj4N2hRbPJG4HGqssnM6w', 'max_results': '1', 'order': 'date'}})
        print('PASS YouTube read test:', text_of(res)[:300])
    sys.exit(1 if bad else 0)

asyncio.run(main())
