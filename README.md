<p align="center">
  <img src="favicon.svg" width="64" alt="Three dots: lived, remaining and today">
</p>
<h1 align="center">The Last Dot.</h1>
<p align="center">A lifetime on one screen.</p>
<p align="center">
  <img alt="Version 1.0.0" src="https://img.shields.io/badge/version-1.0.0-172a38?style=flat-square">
  <img alt="Vanilla JavaScript" src="https://img.shields.io/badge/JavaScript-vanilla-e7edf0?style=flat-square&logo=javascript&logoColor=172a38">
  <img alt="Three.js r160" src="https://img.shields.io/badge/Three.js-r160-172a38?style=flat-square&logo=three.js">
  <a href="LICENSE"><img alt="MIT license" src="https://img.shields.io/badge/license-MIT-b13b20?style=flat-square"></a>
</p>

<p align="center">
  <a href="https://marius93rm.github.io/The-Last-Dot/">Open the live version →</a>
</p>

![Annual view showing a lifetime as colored, filled and hollow dots, with days lived and days left at the top](docs/images/years.png)

Enter your date of birth. Imagine living to 90 years and one day. The entire interval fits on your screen, down to the individual day. A filled dot marks time lived; a hollow dot marks time ahead. A red outline marks the period you are in.

The end date is a fixed thought experiment, not a life expectancy estimate.

## Five ways to look at the same life

| Scale | What a dot represents |
| :--- | :--- |
| Years | A year of age, colored by life stage, plus one final day |
| Seasons | A meteorological season, with counts of completed and remaining seasons |
| Months | A calendar month, grouped by year |
| Weeks | A calendar week, grouped by the month in which its displayed interval begins |
| Days | One date, arranged in miniature calendars |

<table>
  <tr><td width="50%"><img src="docs/images/seasons.png" alt="Seasons grouped by year"><br><sub>Seasons · winter, spring, summer, autumn</sub></td><td width="50%"><img src="docs/images/months.png" alt="Calendar months grouped by year"><br><sub>Months · twelve positions per year</sub></td></tr>
  <tr><td><img src="docs/images/weeks.png" alt="Calendar weeks organized within years and months"><br><sub>Weeks · the rhythm of a calendar</sub></td><td><img src="docs/images/days.png" alt="Every day of the hypothetical lifespan in miniature calendars"><br><sub>Days · the entire interval, date by date</sub></td></tr>
</table>

## Run it

There is no build step, backend or application account. Download the repository and open [`index.html`](index.html) in a browser, or serve it locally:

```sh
python3 -m http.server 8000
```

Open <http://localhost:8000>. Change the example birth date to your own. The calculation uses your device's local date and refreshes when the day changes.

| Control | Action |
| :--- | :--- |
| `+` / `−` or mouse wheel | Change time scale |
| Click or tap a dot | Inspect its date or date range |
| Arrow keys (while the grid is focused) | Move between dots |
| Home / End | Jump to the first / last dot |
| Fullscreen button | Enter or leave fullscreen, where supported |

## Under the surface

<img src="docs/images/mobile.png" alt="The annual view on a narrow phone screen" width="220" align="right">

- **Rendering:** Three.js r160 point cloud with a custom shader, plus a Canvas 2D fallback if WebGL or the CDN is unavailable.
- **Scale changes:** Three.js animates dots between calendar resolutions. Zooming in unfolds broader periods into their children; zooming out gathers them back into wider intervals. The transition runs only when the scale changes, pauses while the page is hidden and is skipped for reduced-motion preferences. The Canvas fallback updates immediately.
- **Calendar:** UTC arithmetic over calendar dates, anchored to the device's local day. Intervals are clipped at birth and at the hypothetical end, with leap days retained.
- **Layout:** responsive packing of calendar groups in the available viewport; no scrolling is required in the tested viewports.
- **Life stages:** eight illustrative age bands; the percentage measures elapsed days in each band, not the share of the entire life.
- **Privacy:** birth dates are processed in the browser. The app has no analytics or storage; the Three.js CDN request is external.

The initial date is a fictional example. For details on boundary conventions and testing, see [Implementation notes](docs/implementation.md).

<br clear="both">

## Development

```sh
python3 -m pip install -r requirements-dev.txt
python3 -m playwright install chromium
python3 tests/smoke.py
```

The smoke suite checks all five scales, date changes, calendar boundaries and viewport fit using the Canvas fallback. See [Contributing](CONTRIBUTING.md) for reporting issues and submitting changes.

## License

[MIT](LICENSE). Three.js is independently distributed under the [MIT license](https://github.com/mrdoob/three.js/blob/dev/LICENSE).
