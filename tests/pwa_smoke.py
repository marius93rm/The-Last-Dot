"""Verify the install manifest and that the app shell survives an offline reload."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
import json
import os

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, _format, *args):
        pass


server = ThreadingHTTPServer(
    ('127.0.0.1', 0),
    partial(QuietHandler, directory=str(ROOT.parent)),
)
Thread(target=server.serve_forever, daemon=True).start()
base_url = f'http://127.0.0.1:{server.server_port}/{ROOT.name}/'

try:
    with sync_playwright() as pw:
        options = {'args': ['--no-sandbox']}
        if os.getenv('CHROMIUM_PATH'):
            options['executable_path'] = os.environ['CHROMIUM_PATH']
        browser = pw.chromium.launch(**options)
        context = browser.new_context()
        page = context.new_page()
        errors = []
        page.on('pageerror', lambda error: errors.append(str(error)))
        page.route('https://cdn.jsdelivr.net/**', lambda route: route.abort())

        response = page.goto(base_url, wait_until='load')
        assert response and response.status == 200, response
        manifest_response = page.request.get(base_url + 'manifest.webmanifest')
        assert manifest_response.status == 200, manifest_response.status
        manifest = json.loads(manifest_response.text())
        assert manifest['start_url'] == './' and manifest['scope'] == './', manifest
        assert {'192x192', '512x512'} <= {icon['sizes'] for icon in manifest['icons']}, manifest
        for icon in manifest['icons']:
            asset = page.request.get(base_url + icon['src'])
            assert asset.status == 200, (icon['src'], asset.status)

        page.wait_for_function('navigator.serviceWorker.controller !== null', timeout=15000)
        cached = page.evaluate('''async () => {
          const cache = await caches.open('the-last-dot-shell-v1');
          return {
            shell: !!await cache.match(new URL('./', location.href).href),
            manifest: !!await cache.match(new URL('manifest.webmanifest', location.href).href),
            icon: !!await cache.match(new URL('icons/icon-192.png', location.href).href)
          };
        }''')
        assert all(cached.values()), cached

        page.goto(base_url + '?birth=1980-02-29', wait_until='load')
        cache_urls = page.evaluate('''async () => {
          const cache = await caches.open('the-last-dot-shell-v1');
          return (await cache.keys()).map(request => request.url);
        }''')
        assert all('?' not in url for url in cache_urls), cache_urls
        page.goto(base_url, wait_until='load')

        context.set_offline(True)
        response = page.reload(wait_until='domcontentloaded', timeout=15000)
        assert response and response.status == 200, response
        page.wait_for_function("document.querySelector('#birth-confirm') !== null")
        page.locator('#birth-confirm').click()
        page.wait_for_function("el('gl').style.display === 'none'", timeout=15000)
        state = page.evaluate('''() => ({
          offline: navigator.onLine === false,
          controlled: !!navigator.serviceWorker.controller,
          canvas: !renderer && layout.points.length === items.length,
          periods: items.length
        })''')
        assert state == {'offline': True, 'controlled': True, 'canvas': True, 'periods': 91}, state
        assert not errors, errors

        print('PASS PWA: manifest assets cached; offline reload uses the Canvas fallback')
        context.close()
        browser.close()
finally:
    server.shutdown()
    server.server_close()
