# Contributing

Keep the entire lifetime visible without scroll. Preserve the chronological order and distinguish completed, current and future periods by more than color alone.

For a bug, include the browser, viewport, time scale and reproduction steps. Use a fictional birth date when sharing screenshots. For a change to date arithmetic, include a boundary case such as a leap-day birth, year transition, partial week, time-zone boundary or daylight-saving transition.

Run the deterministic Canvas checks and local performance report after installing the development requirements:

```sh
python3 tests/smoke.py
python3 tests/pwa_smoke.py
python3 tests/performance.py
```

`tests/pwa_smoke.py` serves the site under the same `/The-Last-Dot/` subpath used by GitHub Pages, then verifies that the cached shell reloads offline and falls back to Canvas. For the CDN-backed WebGL path, run `python3 tests/webgl_smoke.py` with network access and Chromium WebGL enabled. The workflow does not gate changes on this environment-dependent check. Before a visual release, also inspect the site in at least one hardware-accelerated browser and on a physical phone, with reduced motion both enabled and disabled.

Use the keyboard to traverse the date picker, text view and timeline. Check the page at 200% zoom and with a screen reader. Report any viewport where controls or labels clip, and include the browser, viewport, scale and reproduction steps. Use a fictional birth date when sharing screenshots.
