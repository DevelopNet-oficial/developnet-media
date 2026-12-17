import sys, os, asyncio
from playwright.async_api import async_playwright

async def main(times, out):
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=os.environ.get('CHROME', '/usr/bin/google-chrome'),
            args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width': 1080, 'height': 1920})
        msgs = []
        pg.on('console', lambda m: msgs.append(m.text))
        pg.on('pageerror', lambda e: msgs.append('ERR ' + str(e)))
        await pg.goto('http://localhost:8765/index.html')
        await pg.wait_for_function('window.renderAt && window.ready')
        await pg.evaluate('window.ready')
        await pg.wait_for_timeout(400)
        for t in times:
            await pg.evaluate(f'renderAt({t})')
            await pg.screenshot(path=f'{out}/s_{t:05.2f}.jpg', type='jpeg', quality=88)
        print('\n'.join(msgs[:20]))
        await b.close()

asyncio.run(main([float(x) for x in sys.argv[2:]], sys.argv[1]))
