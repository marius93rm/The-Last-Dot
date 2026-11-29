"""Exercise the CDN-backed Three.js renderer and scale transitions in Chromium."""
from datetime import datetime
from pathlib import Path
import os
from playwright.sync_api import sync_playwright

HTML = (Path(__file__).resolve().parents[1] / 'index.html').read_text()
NOW = datetime.fromisoformat('2026-11-27T12:00:00+00:00')

with sync_playwright() as pw:
    options = {
        'args': [
            '--no-sandbox',
            '--enable-webgl',
            '--ignore-gpu-blocklist',
            '--use-gl=angle',
            '--use-angle=swiftshader',
        ]
    }
    if os.getenv('CHROMIUM_PATH'):
        options['executable_path'] = os.environ['CHROMIUM_PATH']
    browser = pw.chromium.launch(**options)
    page = browser.new_page(viewport={'width': 1440, 'height': 900}, timezone_id='UTC')
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.clock.set_fixed_time(NOW)
    page.set_content(HTML)
    page.locator('#birth-confirm').click()
    page.wait_for_function('renderer !== null', timeout=45000)
    assert page.evaluate("!!el('gl').getContext('webgl2')"), 'WebGL2 context was not created'
    for expected_level in range(1, 5):
        page.locator('#plus').click()
        assert page.evaluate('!!activeTransition'), f'No WebGL transition started at level {expected_level}'
        page.wait_for_function('activeTransition === null', timeout=20000)
        state = page.evaluate('''() => ({
          level,
          points: items.length,
          geometryPoints: pointCloud.geometry.getAttribute('position').count,
          renderer: !!renderer
        })''')
        assert state['level'] == expected_level and state['renderer'], state
        assert state['geometryPoints'] > 0, state
    page.emulate_media(reduced_motion='reduce')
    page.locator('#minus').click()
    assert page.evaluate('level === 3 && activeTransition === null'), 'Reduced motion still animated a scale change'
    page.emulate_media(reduced_motion='no-preference')
    page.locator('#plus').click()
    assert page.evaluate('!!activeTransition'), 'Expected a WebGL transition with motion enabled'
    page.emulate_media(reduced_motion='reduce')
    page.wait_for_function('activeTransition === null')
    assert page.evaluate('level === 4'), 'Reduced motion did not complete the scale change'
    for expected_mode in ('light', 'dark', 'auto'):
        page.locator('#themeMode').click()
        page.wait_for_function('frame === 0')
        assert page.evaluate('themeMode') == expected_mode
        assert page.evaluate('!!renderer && pointCloud.geometry.getAttribute("aFromColor").count > 0')
    assert not errors, errors
    if screenshot_path := os.getenv('WEBGL_SCREENSHOT_PATH'):
        page.screenshot(path=screenshot_path, full_page=True)
    print('PASS WebGL: four scale transitions, reduced-motion handling and theme changes')
    browser.close()
