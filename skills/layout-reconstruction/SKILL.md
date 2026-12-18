---
name: layout-reconstruction
description: Infer a flexible grid, reading order and safe text placement from references for posters, editorial spreads and responsive screens.
---

# Layout reconstruction

## Establish the frame

Record source dimensions, target aspect ratios, copy in priority order, minimum legal or product text, and any platform overlays. Inspect the preview. Identify the true artwork boundary before measuring. If a Pin is a photograph of packaging or a framed print, separate the object from the surrounding mockup. Perspective can make equal margins appear unequal. Mark uncertain dimensions as estimates.

## Map the hierarchy

1. Look at a thumbnail first. Name the first, second and third thing you see. Give each a cause such as size, local contrast, isolation, face direction or an intersecting line. Repeat in grayscale if available. If the intended action disappears, fix priority before adding decoration.
2. Using the top left as origin, estimate each main block as fractions x, y, width and height. Record alignment edges and the largest uninterrupted negative space. Convert an edge by dividing by the artwork width. Compare multiple elements before asserting a grid. A single left edge supports an alignment, not a twelve-column system.
3. Call layout_map(source, grid=3) and inspect the top three quiet_first entries against the image. Row and column begin at one. Try grid=5 for narrower options. Low grayscale deviation may describe sky, skin, packaging or a blank wall. Reject subject overlap, faces, marks, busy colour boundaries and regions that vanish after cropping.
4. Estimate available text width across neighbouring cells. Test the actual longest line with the intended type. Confirm the background under each glyph and check contrast. Use a scrim or solid panel only when it improves the reading order.
5. Propose a fresh grid. For canvas width W, margin M, gap G and N columns, use (W − 2M − (N − 1)G) / N. A span of k columns includes k − 1 gaps. Ensure the final right edge lands at W − M. Round final boundaries consistently.

## Reflow example

A 1080 px portrait with margins of 72 px, six columns and 24 px gaps yields 136 px columns. A four-column title spans 616 px. At 360 px wide use 20 px margins, four columns and 12 px gaps for 71 px columns. Recompose the title across all four and place the date beneath. Preserve the focal point when recropping. If the subject is cut off, use a second crop or stack the text.

## Deliver and verify

Return a normalized block table, proposed pixel geometry, intentional differences from the source, a crop plan per ratio and the first likely failure. Check 320 px, the target viewport and a wide layout when building for web. Test real copy, a longer translation and enlarged text. For print, obtain trim and bleed from the printer. Keep unknown safe zones explicit. Do not present estimated measurements as original design files.
