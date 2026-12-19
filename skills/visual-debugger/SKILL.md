---
name: visual-debugger
description: Run responsive browser diagnostics on an approved prototype or configured local development page, trial CSS repairs, locate causes and verify a narrowly scoped code change.
---

# Investigate a visible failure

## Establish a baseline

1. Check studio_handoff for the exact direction or screenshot. Keep the target and review ID. For a pending review use the presentation for discussion. Do not infer approval from a preferred route.
2. Confirm the test page and the expected behaviour. Distinguish the generated prototype from the running product. Test the prototype with audit_rendered_design using local_app false. Use true only for a trusted, non-sensitive development page configured on the MCP server through PINLENS_AUDIT_URL.
3. Do not run against an admin panel, a private customer session or a page that changes data on load. The headless context starts fresh. External assets, sockets and write requests can be blocked. Record missing fonts, image services and API data as environment limitations.
4. If Chromium is unavailable, open debug.html from the approved ZIP in a browser. It tests the bundled prototype in three frames. A failed launch or partial scan never counts as a pass. Request the measured report before reporting success.
5. Log viewport, content version, route, language, font availability and whether animations were disabled. Use the same state for each comparison.

## Interpret each finding

| Flag | Confirm | Repair candidate | Regression check |
|---|---|---|---|
| reflow | Compare document width to viewport | Find the first child forcing expansion | Ensure the page still scrolls vertically |
| overflow | Inspect left and right bounds | Remove fixed widths or set a flex item's minimum inline size to zero | Preserve intentional edge artwork |
| clipped | Compare scroll and visible dimensions | Remove a fixed text height or allow wrapping | Preserve intentional crops and expanded states |
| contrast | Verify opaque text against its actual backing | Update the semantic ink token | Check hover, focus, links and disabled states separately |
| image | Decide what information the image adds | Write meaningful alt or explicitly empty alt for decoration | Check the flow with images hidden |
| broken-image | Confirm the resource should load in the test context | Fix the asset path or missing local fixture | Reload and inspect dimensions |
| target | Check measured hit area, spacing and inline exceptions | Enlarge the interactive element with padding | Retest adjacent controls by keyboard and touch |

Unknown backgrounds include translucency, effects and gradients. Review them manually. The scan is bounded to 2,000 elements and 100 flags per width. It cannot certify accessibility, brand fit, user preference, route correctness or all interaction states.

## Trace a flag back to source

Use the reported selector in the exact rendered state. Inspect computed styles and the cascade. Identify a stable component name, role or test identifier. Search the local project for that component and follow its style imports. Locate the narrowest owner of the faulty declaration. Generated positional selectors are for diagnosis only. Never paste them into production stylesheets.

## Trial, patch, verify

1. Examine baseline and trial results side by side. Trial CSS exists only in disposable browser frames. A smaller flag count may hide a worse issue. Review introduced and fixed pairs, unknown backgrounds, truncation and screenshots.
2. Resolve one cause at a time. For a long venue in a grid, test a shrinking track with minmax(0,1fr) before reducing text size. Avoid masking page overflow with body-level clipping.
3. When implementation is authorized, edit the responsible source rule. Preserve unrelated changes and keep a reversible diff. Run the project's tests and build.
4. Re-run the same audit on the actual local app. Compare at 320, 768 and 1440 pixels, plus the failing intermediate width. Check keyboard focus, reduced motion, 200% zoom, long translated content and the real primary action by hand.
5. Capture comparable before and after screenshots with the host browser if available. Use studio_revision with matching dimensions and direction. A changed pixel count is a location hint. It does not indicate which version is better.
6. Retain the change only when the target issue is resolved and no new failure appears. Revert just your unsuccessful patch. Stop after two unsuccessful trials and record what still needs investigation.
7. Publish a concise critique with the target ID, source path, observed problem, patch, verified outcomes and remaining limits. Ask for review of the new screenshot. Never label a trial patch as a shipped fix.
