# Changelog

## Unreleased

- Recast the timeline as an 8-bit field of crisp square pixels, with an amber current-period tile and a quiet 8 px grid texture.
- Updated the favicon and installable app icons to match the pixel identity, and revised page and social-preview descriptions.
- Added a vector arcade poster with a working QR destination and campaign guidance that keeps its sample marker clearly illustrative.
- Added an opening birth-date picker with future-date validation and leap-day handling.
- Added a paginated text view that exposes timeline periods to keyboards and screen readers.
- Added automatic, light and dark appearance modes.
- Share links restore the selected birth date and scale; those values are added to the URL only when the visitor chooses Share.
- Reduced first-entry work for the day view by formatting dates only when needed.
- Added browser checks for the date picker, shared links, Canvas performance and WebGL transitions, plus GitHub Actions checks and Pages deployment.
- Added canonical and social preview metadata, `robots.txt` and a sitemap.
- Added installable app metadata and offline app-shell caching, with a Canvas-only fallback when offline.
- Announced future-date validation to screen readers and extended calendar checks across time zones and daylight-saving changes.
- Raised light-theme control and future-dot contrast; smoke tests now check text, borders and timeline colors in every theme mode.
- Verified that reduced-motion preferences skip new WebGL transitions and cancel an active one.
- Added direct keyboard-navigation checks for timeline arrows, Home, End and screen-reader announcements.
- Increased mobile control and date-wheel hit areas, kept short viewports from clipping the interface, and added visible share feedback with clearer theme state announcements.

## 1.0.0

Initial release: five chronological scales, eight life-stage completion percentages, seasonal counts, responsive fullscreen layout, keyboard navigation and a Three.js renderer with Canvas fallback.
