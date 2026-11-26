"""Deterministic browser smoke tests for the offline Canvas path."""
from datetime import datetime
from pathlib import Path
import os
from playwright.sync_api import sync_playwright

HTML = (Path(__file__).resolve().parents[1] / 'index.html').read_text()
NOW = datetime.fromisoformat('2026-11-27T12:00:00+00:00')

with sync_playwright() as pw:
    options = {'args': ['--no-sandbox']}
    if os.getenv('CHROMIUM_PATH'):
        options['executable_path'] = os.environ['CHROMIUM_PATH']
    browser = pw.chromium.launch(**options)
    for w, h in [(1440, 900), (390, 844), (844, 390)]:
        page = browser.new_page(viewport={'width': w, 'height': h}, timezone_id='UTC')
        errors = []
        page.on('pageerror', lambda error: errors.append(str(error)))
        page.route('https://cdn.jsdelivr.net/**', lambda route: route.abort())
        page.clock.set_fixed_time(NOW)
        page.set_content(HTML)
        for i in range(5):
            page.wait_for_function('layout.points.length === items.length && width === stage.clientWidth')
            state = page.evaluate('''() => ({level, n:items.length, fit:layout.points.every(p=>p.x>=0&&p.x<=width&&p.y>=0&&p.y<=height), continuous:items.every((p,j)=>j===0||items[j-1].end===p.start), boundaries:items[0].start===birth&&items.at(-1).end===end, scroll:document.documentElement.scrollWidth>innerWidth||document.documentElement.scrollHeight>innerHeight})''')
            assert state['level']==i and state['fit'] and state['continuous'] and state['boundaries'] and not state['scroll'], state
            if i==4:
                assert state['n']==32873, state
            else:
                page.locator('#plus').click()
        page.locator('#birth').fill('2000-02-29')
        page.locator('#birth').dispatch_event('change')
        assert page.evaluate('iso(end)') == '2090-03-01'
        assert page.evaluate('items.length === (end-birth)/DAY')
        assert not errors, errors
        print(f'PASS {w}×{h}: five scales, interval continuity, no scroll, leap-day date change')
        page.close()
    browser.close()
