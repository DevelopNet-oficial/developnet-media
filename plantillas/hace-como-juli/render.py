import asyncio, subprocess, os, sys
from playwright.async_api import async_playwright

FPS = 30
import json, os
SHOTS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'voz', 'timeline3.json')))['shots']
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'parts')

async def render_shot(browser, i, a, b):
    final = f'{OUT}/p{i:02d}.mp4'
    if os.path.exists(final):
        return
    tmp = f'{OUT}/p{i:02d}.tmp.mp4'
    pg = await browser.new_page(viewport={'width': 1080, 'height': 1920})
    await pg.goto('http://localhost:8765/index.html')
    await pg.wait_for_function('window.renderAt && window.ready')
    await pg.evaluate('window.ready')
    await pg.wait_for_timeout(300)
    f0, f1 = round(a * FPS), round(b * FPS)
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'image2pipe', '-framerate', str(FPS), '-c:v', 'mjpeg',
                           '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p',
                           '-r', str(FPS), tmp], stdin=subprocess.PIPE)
    for f in range(f0, f1):
        await pg.evaluate(f'renderAt({f / FPS})')
        ff.stdin.write(await pg.screenshot(type='jpeg', quality=92))
    ff.stdin.close()
    if ff.wait() == 0:
        os.rename(tmp, final)
    await pg.close()
    print('ok', i, flush=True)

async def main():
    os.makedirs(OUT, exist_ok=True)
    async with async_playwright() as p:
        browsers = [await p.chromium.launch(executable_path=os.environ.get('CHROME', '/usr/bin/google-chrome'),
                    args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']) for _ in range(5)]
        sem = asyncio.Semaphore(5)
        async def run(i, a, b):
            async with sem:
                await render_shot(browsers[i % 5], i, a, b)
        await asyncio.gather(*[run(i, a, b) for i, (a, b) in enumerate(SHOTS)])
        for br in browsers:
            await br.close()

asyncio.run(main())
