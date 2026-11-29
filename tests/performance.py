"""Report local Canvas render timings at desktop and mobile viewports."""
from datetime import datetime
from pathlib import Path
import json
import os
from playwright.sync_api import sync_playwright

HTML = (Path(__file__).resolve().parents[1] / 'index.html').read_text()
NOW = datetime.fromisoformat('2026-11-27T12:00:00+00:00')
VIEWPORTS = [(1440, 900), (390, 844), (844, 390)]

with sync_playwright() as pw:
    options = {'args': ['--no-sandbox']}
    if os.getenv('CHROMIUM_PATH'):
        options['executable_path'] = os.environ['CHROMIUM_PATH']
    browser = pw.chromium.launch(**options)
    for width, height in VIEWPORTS:
        page = browser.new_page(viewport={'width': width, 'height': height}, timezone_id='UTC')
        page.route('https://cdn.jsdelivr.net/**', lambda route: route.abort())
        page.clock.set_fixed_time(NOW)
        page.set_content(HTML)
        page.locator('#birth-confirm').click()
        page.wait_for_function('layout.points.length === items.length && width === stage.clientWidth')
        results = page.evaluate('''async () => {
          const longTasks = [];
          const observer = 'PerformanceObserver' in window && PerformanceObserver.supportedEntryTypes?.includes('longtask')
            ? new PerformanceObserver(list => longTasks.push(...list.getEntries().map(entry => Math.round(entry.duration * 10) / 10)))
            : null;
          observer?.observe({type: 'longtask'});
          const scales = [];
          for (let scale = 0; scale < 5; scale++) {
            const start = performance.now();
            setLevel(scale, false);
            const updateMs = performance.now() - start;
            await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
            scales.push({
              scale: units[scale],
              dots: items.length,
              updateMs: Math.round(updateMs * 10) / 10,
              firstPaintMs: Math.round((performance.now() - start) * 10) / 10
            });
          }
          await new Promise(resolve => setTimeout(resolve, 0));
          observer?.disconnect();
          return {scales, longTasksMs: longTasks};
        }''')
        print(f'{width}x{height} Canvas: {json.dumps(results, separators=(",", ":"))}')
        page.close()
    browser.close()
