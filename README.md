<p align="center">
  <img src="favicon.svg" width="64" alt="Three square tiles: lived, remaining and today">
</p>
<h1 align="center">The Last Dot.</h1>
<p align="center">A lifetime on one screen.</p>
<p align="center">
  <img alt="Version 1.0.0" src="https://img.shields.io/badge/version-1.0.0-172a38?style=flat-square">
  <img alt="Vanilla JavaScript" src="https://img.shields.io/badge/JavaScript-vanilla-e7edf0?style=flat-square&logo=javascript&logoColor=172a38">
  <img alt="Three.js r160" src="https://img.shields.io/badge/Three.js-r160-172a38?style=flat-square&logo=three.js">
  <a href="LICENSE"><img alt="MIT license" src="https://img.shields.io/badge/license-MIT-905208?style=flat-square"></a>
</p>

<p align="center">
  <a href="https://marius93rm.github.io/The-Last-Dot/">Open the live version →</a>
</p>

![Annual view showing a lifetime as square pixels, with days lived and days left at the top](docs/images/years.png)

Enter your date of birth. Imagine living to 90 years and one day. The entire interval fits on your screen, down to the individual day. Filled squares mark time lived; hollow squares mark time ahead. An amber square marks the current period.

The end date is a fixed thought experiment, not a life expectancy estimate.

## Five ways to look at the same life

| Scale | What a dot represents |
| :--- | :--- |
| Years | A year of age, colored by life stage, plus one final day |
| Seasons | A meteorological-season tile, with counts of completed and remaining seasons |
| Months | A calendar month, grouped by year |
| Weeks | A calendar week, grouped by the month in which its displayed interval begins |
| Days | One date, arranged in miniature calendars |

<table>
  <tr><td width="50%"><img src="docs/images/seasons.png" alt="Square season tiles grouped by year"><br><sub>Seasons · winter, spring, summer, autumn</sub></td><td width="50%"><img src="docs/images/months.png" alt="Square calendar-month tiles grouped by year"><br><sub>Months · twelve positions per year</sub></td></tr>
  <tr><td><img src="docs/images/weeks.png" alt="Square calendar-week tiles organized within years and months"><br><sub>Weeks · the rhythm of a calendar</sub></td><td><img src="docs/images/days.png" alt="Every day of the hypothetical lifespan in miniature square calendars"><br><sub>Days · the entire interval, date by date</sub></td></tr>
</table>

## Campaign

The print-ready [No Continue Button poster](docs/marketing/no-continue-button.svg) carries the same pixel grid into an arcade-style street campaign. Its QR opens the live app; the [campaign notes](docs/marketing/campaign.md) cover copy, placement and the illustrative marker.

## Run it

There is no build step, backend or application account. Download the repository and open [`index.html`](index.html) in a browser, or serve it locally:

```sh
python3 -m http.server 8000
```

Open <http://localhost:8000>. Choose your date of birth in the opening day, month and year picker; reopen it from the date button whenever you need to change it. The calculation uses your device's local date and refreshes when the day changes.

| Control | Action |
| :--- | :--- |
| Birth date button | Open the day, month and year picker |
| `+` / `−` or mouse wheel | Change time scale |
| Click or tap a dot | Inspect its date or date range |
| Arrow keys (while the grid is focused) | Move between tiles |
| Home / End | Jump to the first / last dot |
| Text view button | Browse periods in a paginated, screen-reader-friendly list |
| Theme button | Cycle between automatic, light and dark themes |
| Fullscreen button | Enter or leave fullscreen, where supported |

## Under the surface

<img src="docs/images/mobile.png" alt="The annual pixel view on a narrow phone screen" width="220" align="right">

- **Rendering:** Three.js r160 square-pixel field with a custom shader, plus a Canvas 2D fallback if WebGL or the CDN is unavailable.
- **Scale changes:** Three.js animates tiles between calendar resolutions. Zooming in unfolds broader periods into smaller intervals; zooming out gathers them back into wider intervals. The transition runs only when the scale changes, pauses while the page is hidden and is skipped for reduced-motion preferences. The Canvas fallback updates immediately.
- **Offline use:** On a supported browser, install the app from its HTTPS page (or `localhost` for local testing). After the first visit while connected to the site, a service worker caches the app shell and icons so it can reopen without a network; Three.js remains a CDN dependency, so offline use switches to the Canvas renderer.
- **Appearance:** square-pixel arcade identity, a quiet 8-pixel stage grid and an amber current-period marker; automatic system theme plus explicit light and dark overrides.
- **Calendar:** UTC arithmetic over calendar dates, anchored to the device's local day. Intervals are clipped at birth and at the hypothetical end, with leap days retained.
- **Layout:** responsive packing of calendar groups in the available viewport; no scrolling is required in the tested viewports.
- **Life stages:** eight illustrative age bands; the percentage measures elapsed days in each band, not the share of the entire life.
- **Privacy:** birth dates are processed in the browser and are not stored. The service worker caches app files, not dates. If you choose to share, the date and scale are included in the link fragment. The app has no analytics; the Three.js CDN request is external.

The initial date is a fictional example. For details on boundary conventions and testing, see [Implementation notes](docs/implementation.md).

<br clear="both">

## Development

```sh
python3 -m pip install -r requirements-dev.txt
python3 -m playwright install chromium
python3 tests/smoke.py
python3 tests/pwa_smoke.py
python3 tests/performance.py
python3 tests/webgl_smoke.py
```

The smoke suite checks keyboard use of the date picker, text view and visual timeline, screen-reader announcements, future-date and leap-day handling, share-link restoration, all five scales, interval continuity, viewport fit, local-date boundaries across time zones and a DST change, and text/control/timeline contrast in each theme. The PWA check verifies the install manifest, service-worker cache and an offline reload from the deployed subpath. The performance script reports local Canvas timings. The WebGL check needs network access for Three.js and a Chromium WebGL context; it also verifies that reduced-motion settings skip and cancel transitions. See [Contributing](CONTRIBUTING.md) for the manual browser checks and for reporting issues or submitting changes.

GitHub Actions runs the functional, offline and performance checks on pushes and pull requests. Pushes to `main` also deploy the static site; set the repository's Pages source to **GitHub Actions** once in Settings → Pages.

## License

[MIT](LICENSE). Three.js is independently distributed under the [MIT license](https://github.com/mrdoob/three.js/blob/dev/LICENSE).
