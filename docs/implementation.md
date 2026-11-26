# Implementation notes

The app is a self-contained HTML page. `periods()` generates chronological half-open intervals `[start, end)` and caches the result per scale. `geometry()` packs the groups into the viewport. The WebGL point cloud and Canvas fallback use the same positions and states.

## Calendar conventions

- The end boundary is the 90th birthday plus one day. February 29 birthdays use the last valid day of February in non-leap anniversary years.
- Day counts measure the difference between civil dates, rather than hours elapsed. The current date is taken from the device and represented at UTC midnight for arithmetic.
- Birth and end can cut through a week, month or season. A dot may therefore represent only the part of the interval within the modeled lifespan.
- Meteorological seasons begin in December, March, June and September. Winter is grouped under the year in which January falls; a partial season can straddle the end of the modeled lifetime.
- Weeks start on Monday. They are grouped by the month containing their interval start, including the first partial week.
- Completed seasons have ended; remaining seasons include any season currently in progress.
- The current period has a red outline. The annual view uses illustrative age categories, not medical or demographic classifications.
- For dates beyond the hypothetical end, the remaining count is zero. The end is not a prediction.

## Rendering and testing

Three.js is pinned to 0.160.1 via jsDelivr. The offline fallback does not require the CDN. Canvas rendering, calendar grouping and navigation are covered by the smoke suite. The shader path still requires validation with a WebGL-enabled browser and CDN access. Screenshots use the example birth date 1 January 1990 and a fixed reference date of 27 November 2026.
