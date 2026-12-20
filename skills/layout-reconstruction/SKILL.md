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

## Reconstruct constraints from two views

Use two captures of the same state. Verify that the text, language, zoom and sidebar state match. Measure the edge of the content box rather than the full browser frame. Keep a separate record of the viewport width and the containing block width.

| Observation | First hypothesis | Competing explanation | Test |
|---|---|---|---|
| Margin stays near 24px | Fixed padding | Clamped fluid padding at its minimum | Inspect an intermediate width |
| Content width stops growing | Maximum width | Fixed-width parent | Measure both parent and child |
| Action moves below price | Wrap driven by content | Explicit layout breakpoint | Replace price with a much longer string |
| Image changes proportion | Responsive crop | New asset for mobile | Compare distinctive edges and source files |
| Footer jumps upward | Content collapsed | Late font load | Wait for fonts and compare the same state |

```python
from math import floor

def track_count(container, pad, gap, minimum):
    if min(container,minimum) <= 0 or min(pad,gap) < 0:
        raise ValueError("Invalid container geometry")
    usable = container - 2*pad
    if usable < minimum:
        return 0
    return floor((usable + gap)/(minimum + gap))

assert track_count(632,24,24,280) == 2
assert track_count(631,24,24,280) == 1
```

A zero means a single minimum-sized item does not fit. Reduce the intrinsic floor or switch the representation. Do not hide the overflowing edge. Check both sides of each predicted threshold with real text and keyboard navigation.

## Produce the constraint table

For each element provide its owner, parent, preferred span, minimum readable size, allowed wrap, order, crop behaviour and narrow fallback. Mark values from a single screenshot as proposals. When a fixed rail displaces critical copy, convert the rail into a labelled row and preserve the reading order.

For print, replace viewport tests with output dimensions, trim, safe area and physical proof. Do not assign a press bleed from a screenshot. Confirm it with the production specification.

## Tool contracts

Read the live MCP schema for the installed version before sending arguments. These fields describe PinLens 2.1.0.

### layout_map

| Argument | Accepted shape | Required or default |
|---|---|---|
| `source` | string | required |
| `grid` | integer | `3` |

Use cells[].row and column with a one-based origin. A smaller grid hides narrow gutters.

### extract_design_dna

| Argument | Accepted shape | Required or default |
|---|---|---|
| `source` | string | required |
| `regions` | list of Region or null | `null` |
| `colors` | integer | `6` |

Inspect aligned_within_one_percent and pair_gaps under annotated. Pair gaps are projected separations, not nearest-neighbour recommendations.
