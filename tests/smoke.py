"""Deterministic browser smoke tests for the offline Canvas path."""
from datetime import datetime
from pathlib import Path
import os
from urllib.parse import parse_qs, urlsplit
from playwright.sync_api import sync_playwright

HTML = (Path(__file__).resolve().parents[1] / 'index.html').read_text()
NOW = datetime.fromisoformat('2026-11-27T12:00:00+00:00')


def luminance(hex_color):
    channels = [int(hex_color[index:index + 2], 16) / 255 for index in (1, 3, 5)]
    linear = [value / 12.92 if value <= .04045 else ((value + .055) / 1.055) ** 2.4 for value in channels]
    return sum(value * weight for value, weight in zip(linear, (.2126, .7152, .0722)))


def contrast(first, second):
    high, low = sorted((luminance(first), luminance(second)), reverse=True)
    return (high + .05) / (low + .05)


def assert_theme_contrast(page):
    colors = page.evaluate('''() => {
      const style = getComputedStyle(document.documentElement);
      return Object.fromEntries(['paper', 'stage', 'ink', 'muted', 'line', 'accent', 'future']
        .map(name => [name, style.getPropertyValue(`--${name}`).trim()]));
    }''')
    dot_colors = page.evaluate('([...phases, ...seasons].map(period => period.c))')
    assert contrast(colors['ink'], colors['paper']) >= 4.5, colors
    assert contrast(colors['muted'], colors['paper']) >= 4.5, colors
    assert contrast(colors['muted'], colors['stage']) >= 4.5, colors
    assert contrast(colors['accent'], colors['paper']) >= 4.5, colors
    assert contrast(colors['accent'], colors['stage']) >= 4.5, colors
    assert contrast(colors['paper'], colors['accent']) >= 4.5, colors
    assert contrast(colors['line'], colors['paper']) >= 3, colors
    assert contrast(colors['line'], colors['stage']) >= 3, colors
    assert contrast(colors['future'], colors['stage']) >= 3, colors
    assert all(contrast(color, colors['stage']) >= 3 for color in dot_colors), (colors, dot_colors)


with sync_playwright() as pw:
    options = {'args': ['--no-sandbox']}
    if os.getenv('CHROMIUM_PATH'):
        options['executable_path'] = os.environ['CHROMIUM_PATH']
    browser = pw.chromium.launch(**options)
    for w, h in [(1440, 900), (720, 450), (390, 844), (320, 568), (844, 390)]:
        page = browser.new_page(viewport={'width': w, 'height': h}, timezone_id='UTC')
        errors = []
        page.on('pageerror', lambda error: errors.append(str(error)))
        page.route('https://cdn.jsdelivr.net/**', lambda route: route.abort())
        page.clock.set_fixed_time(NOW)
        page.set_content(HTML)
        page.locator('#birth-confirm').click()
        footer = page.evaluate('''() => {
          const selectors = ['.scale-meta', '.zoom', '.actions'];
          const boxes = selectors.map(selector => {
            const element = document.querySelector(selector);
            const rect = element.getBoundingClientRect();
            return {visible: getComputedStyle(element).display !== 'none', left: rect.left, right: rect.right};
          }).filter(box => box.visible);
          const buttons = [...document.querySelectorAll('footer button')].filter(button => !button.hidden).map(button => {
            const rect = button.getBoundingClientRect();
            return rect.left >= 0 && rect.right <= innerWidth && rect.top >= 0 && rect.bottom <= innerHeight;
          });
          return {overlap: boxes.some((box, index) => index > 0 && boxes[index - 1].right > box.left + 1), buttonsInside: buttons.every(Boolean)};
        }''')
        assert not footer['overlap'] and footer['buttonsInside'], footer
        theme = page.locator('#themeMode')
        assert theme.text_content() == 'Auto'
        theme.click()
        assert theme.text_content() == 'Light'
        assert page.evaluate("document.documentElement.dataset.theme") == 'light'
        if w == 1440:
            assert_theme_contrast(page)
        theme.click()
        assert theme.text_content() == 'Dark'
        assert page.evaluate("document.documentElement.dataset.theme") == 'dark'
        if w == 1440:
            assert_theme_contrast(page)
        theme.click()
        assert theme.text_content() == 'Auto'
        assert not page.evaluate("'theme' in document.documentElement.dataset")
        if w == 1440:
            assert_theme_contrast(page)
            page.emulate_media(color_scheme='dark')
            page.wait_for_function("getComputedStyle(document.documentElement).getPropertyValue('--paper').trim() === '#101819'")
            assert_theme_contrast(page)
            page.emulate_media(color_scheme='light')
            page.wait_for_function("getComputedStyle(document.documentElement).getPropertyValue('--paper').trim() === '#e7edf0'")
            assert_theme_contrast(page)
        page.locator('#birth-open').click()
        page.locator('#wheel-day').focus()
        page.keyboard.press('ArrowDown')
        assert '2 January 1990' in page.locator('#birth-summary').inner_text()
        page.keyboard.press('Escape')
        assert not page.locator('#birth-dialog').is_visible()
        assert page.evaluate("document.activeElement.id === 'birth-open'")
        page.locator('#text-view-open').focus()
        page.keyboard.press('Enter')
        assert page.locator('#text-periods .text-period-button').count() == 50
        assert 'periods 1–50 of 91' in page.locator('#text-page-status').inner_text()
        page.locator('#text-next').focus()
        page.keyboard.press('Enter')
        assert 'periods 51–91 of 91' in page.locator('#text-page-status').inner_text()
        page.locator('#text-periods .text-period-button[data-index="50"]').focus()
        page.keyboard.press('Enter')
        assert page.evaluate('selected === 50')
        page.wait_for_function("document.activeElement.id === 'stage'")
        assert page.evaluate("document.activeElement.id === 'stage'")
        page.keyboard.press('ArrowRight')
        assert page.evaluate('selected === 51')
        assert page.locator('#announce').text_content()
        page.keyboard.press('ArrowLeft')
        assert page.evaluate('selected === 50')
        page.keyboard.press('Home')
        assert page.evaluate('selected === 0')
        page.keyboard.press('End')
        assert page.evaluate('selected === items.length - 1')
        for i in range(5):
            page.wait_for_function('layout.points.length === items.length && width === stage.clientWidth')
            state = page.evaluate('''() => ({level, n:items.length, fit:layout.points.every(p=>p.x>=0&&p.x<=width&&p.y>=0&&p.y<=height), continuous:items.every((p,j)=>j===0||items[j-1].end===p.start), boundaries:items[0].start===birth&&items.at(-1).end===end, scroll:document.documentElement.scrollWidth>innerWidth||document.documentElement.scrollHeight>innerHeight})''')
            assert state['level']==i and state['fit'] and state['continuous'] and state['boundaries'] and not state['scroll'], state
            if i==4:
                assert state['n']==32873, state
            else:
                page.locator('#plus').click()
        page.locator('#birth-open').click()
        page.get_by_role('option', name='2000', exact=True).click()
        page.get_by_role('option', name='February', exact=True).click()
        page.get_by_role('option', name='29', exact=True).click()
        page.locator('#birth-confirm').click()
        assert page.evaluate('iso(end)') == '2090-03-01'
        assert page.evaluate('items.length === (end-birth)/DAY')
        page.locator('#birth-open').click()
        page.get_by_role('option', name='2026', exact=True).click()
        page.get_by_role('option', name='November', exact=True).click()
        page.get_by_role('option', name='28', exact=True).click()
        assert page.locator('#birth-confirm').is_disabled()
        assert page.get_by_role('alert').inner_text() == 'Choose a date that is not in the future.'
        page.get_by_role('option', name='27', exact=True).click()
        page.locator('#birth-confirm').click()
        assert page.evaluate('iso(birth)') == '2026-11-27'
        shared_url = page.evaluate('shareTimelineURL()')
        shared = parse_qs(urlsplit(shared_url).fragment)
        assert shared == {'birth': ['2026-11-27'], 'scale': ['4']}, shared
        page.evaluate("Object.defineProperty(navigator, 'share', {configurable: true, value: data => { window.__sharedTimeline = data; return Promise.resolve(); }})")
        page.locator('#share').click()
        page.wait_for_function('window.__sharedTimeline !== undefined')
        payload = page.evaluate('window.__sharedTimeline')
        assert payload['url'] == shared_url, payload
        assert 'includes the selected date and scale' in payload['text'], payload
        restored = page.evaluate('''url => {
          location.hash = new URL(url).hash;
          dateInput.value = '1990-01-01'; level = 0; cache = [];
          applySharedTimeline(); update();
          return {birth: iso(birth), level};
        }''', shared_url)
        assert restored == {'birth': '2026-11-27', 'level': 4}, restored
        assert not errors, errors
        print(f'PASS {w}×{h}: themes, keyboard text navigation, five scales, date guards and shared link')
        page.close()

    timezone_cases = [
        ('America/Los_Angeles', '2026-11-27T00:30:00+00:00', '2026-11-26'),
        ('Pacific/Kiritimati', '2026-11-27T00:30:00+00:00', '2026-11-27'),
        ('America/Los_Angeles', '2026-03-09T06:30:00+00:00', '2026-03-08'),
        ('America/Los_Angeles', '2026-03-09T07:30:00+00:00', '2026-03-09'),
    ]
    for timezone, instant, expected in timezone_cases:
        page = browser.new_page(viewport={'width': 390, 'height': 844}, timezone_id=timezone)
        page.route('https://cdn.jsdelivr.net/**', lambda route: route.abort())
        page.clock.set_fixed_time(datetime.fromisoformat(instant))
        page.set_content(HTML)
        state = page.evaluate('''() => ({today: iso(today), max: dateInput.max, elapsed: Number(el('elapsed').textContent.replaceAll(',', ''))})''')
        assert state['today'] == expected and state['max'] == expected, (timezone, instant, state)
        assert state['elapsed'] == (page.evaluate('today - birth') // page.evaluate('DAY'))
        page.close()
    print('PASS calendar: local date boundaries and daylight-saving transition')
    browser.close()
