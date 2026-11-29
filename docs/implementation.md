# Implementation notes

The app is a self-contained HTML page. `periods()` generates chronological half-open intervals `[start, end)` and caches the result per scale. `geometry()` packs the groups into the viewport. The WebGL point cloud and Canvas fallback use the same positions and states.

## Calendar conventions

- The end boundary is the 90th birthday plus one day. February 29 birthdays use the last valid day of February in non-leap anniversary years.
- Day counts measure the difference between civil dates, rather than hours elapsed. The current date is taken from the device and represented at UTC midnight for arithmetic.
- Birth and end can cut through a week, month or season. A tile may therefore represent only the part of the interval within the modeled lifespan.
- Meteorological seasons begin in December, March, June and September. Winter is grouped under the year in which January falls; a partial season can straddle the end of the modeled lifetime.
- Weeks start on Monday. They are grouped by the month containing their interval start, including the first partial week.
- Completed seasons have ended; remaining seasons include any season currently in progress.
- The current period is marked with an amber square. The annual view uses illustrative age categories, not medical or demographic classifications.
- Calendar marks are square pixels at every scale. A subtle 8 px grid sits behind the canvas; it does not cover or alter the timeline data.
- The day, month and year picker is shown on page load and can be reopened from the birth-date button. The date is held in page memory only; it is not persisted.
- The theme control cycles through automatic, light and dark modes. Explicit choices are held in page memory only and follow the device again after a reload.
- The smoke suite checks theme text and control contrast at 4.5:1 or greater, and control edges and meaningful timeline colors at 3:1 or greater against their adjacent backgrounds.
- A shared link may contain `#birth=YYYY-MM-DD&scale=N`. The fragment is read locally on page load; it is added only when the visitor chooses Share. The date is not sent to the server as part of the page request.
- The visual timeline is a canvas. Its text view exposes 50 chronological periods at a time, with date ranges and completion states; selecting an entry focuses the corresponding visual dot.
- Interactive controls and date-wheel rows have 44 CSS-pixel hit areas. On short viewports, the page can scroll instead of clipping the interface, and mobile layouts respect the device safe area. Share results appear in a temporary status message announced to assistive technology.
- The web app manifest and service worker use paths relative to the app, including on the GitHub Pages subpath. The worker caches the HTML shell and app icons, uses the network when available, and serves the shell from Cache Storage after an offline navigation. It does not cache the birth date or the cross-origin Three.js module; the renderer falls back to Canvas when that module cannot load.
- For dates beyond the hypothetical end, the remaining count is zero. The end is not a prediction.

## Rendering and testing

Three.js is pinned to 0.160.1 via jsDelivr; the Canvas fallback does not require the CDN. On scale changes, a vertex shader interpolates each period tile between positions derived from overlapping date intervals, along with color, fill, opacity and size. Coarser tiles unfold into finer intervals when zooming in; finer tiles gather into their destination intervals when zooming out. A short depth lift reinforces the split or gathering, and the amber current-period tile follows the same transition. The animation runs only during scale changes, pauses while the document is hidden and is skipped when reduced motion is requested; changing the preference during a transition cancels it. The Canvas fallback updates immediately. `tests/pwa_smoke.py` verifies the manifest assets and an offline reload under `/The-Last-Dot/`; `tests/webgl_smoke.py` checks the CDN-backed renderer and reduced-motion transition lifecycle in Chromium. Visual checks on physical browsers and GPUs remain a manual release check. `tests/performance.py` reports local Canvas update and first-paint timings at desktop, portrait-mobile and landscape-mobile viewports without sending telemetry. Screenshots use the example birth date 1 January 1990 and a fixed reference date of 29 November 2026.
