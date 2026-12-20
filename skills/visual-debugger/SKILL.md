---
name: visual-debugger
description: Run responsive browser diagnostics on an approved prototype or configured local development page, trial CSS repairs, locate causes and verify a narrowly scoped code change.
---

# Investigate a visible failure

For a short run, request this guide with `section="core"`. Use `section="index"` to choose a worked case. Calibration data is illustrative. Use verified project inputs for client work.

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

## Tool contracts

Read the live MCP schema for the installed version before sending arguments. These fields describe PinLens 2.1.0.

### audit_rendered_design

| Argument | Accepted shape | Required or default |
|---|---|---|
| `board` | string | required |
| `target` | integer | required |
| `local_app` | boolean | `false` |
| `capture` | boolean | `false` |

After status measured compare baseline, trial, fixed and introduced per width. Capture is opt-in. Missing dependencies, browser errors and app failures are incomplete attempts.

### studio_revision

| Argument | Accepted shape | Required or default |
|---|---|---|
| `board` | string | required |
| `direction` | integer | required |
| `agent` | string | required |
| `title` | string | required |
| `image` | string | required |
| `note` | string | required |
| `previous` | integer | `0` |

Supply a predecessor only for the same direction and original dimensions. Inspect diff.changed_percent and diff.bounds before inferring an improvement.

## Calibration workshop

These exercises use controlled diagnostic records. They are examples of how to interpret observations and do not claim live browser execution. The CSS is proposed for a minimal reproduction. A tool trial already in the codebase only targets some horizontal overflow and some small buttons.

Reproduce each case on a local test route that you control. Keep one baseline and one trial with the same viewport. Record rule and selector together. The assessment helper treats each pair as a set member. A moved element can change its positional selector. Examine both screens before concluding a bug is new or fixed.

```python
from visual_debug import assess

def report(issues, unknown=0, truncated=False):
    return dict(issues=[dict(rule=rule, selector=selector) for rule,selector in issues],
                unknown_backgrounds=unknown, truncated=truncated)

failure = report([("overflow", "body > :nth-child(1)")])
assert assess(failure,report([]))["recommendation"] == "inspect trial"
assert assess(failure,report([],unknown=1))["recommendation"] == "keep baseline"
assert assess(failure,report([],truncated=True))["recommendation"] == "keep baseline"
```

### Known boundaries

The built-in audit uses 320, 768 and 1440 CSS pixel widths with a 900 pixel viewport height. Custom widths require a separate host test. The monitor checks simple visible DOM boxes and direct text nodes. It does not inspect every canvas pixel, pseudo-element, nested browsing context, shadow root, interactive state or transition. It cannot certify keyboard access or accessibility conformance.

The screen capture option stores a downscaled preview on the board. Use it only for non-sensitive fixtures. If the user wants analysis without retention, keep capture false. The agent still records an audit summary after a successful run.

## Fixed width hero

### Reproduction at 320 CSS pixels

A fixed 600px child exceeds the mobile content box.

### Diagnostic exercise

```json
{
  "baseline": {
    "width": 320,
    "issues": [
      {
        "rule": "reflow",
        "selector": "body"
      },
      {
        "rule": "overflow",
        "selector": "body > :nth-child(1)"
      }
    ],
    "truncated": false,
    "unknown_backgrounds": 0
  },
  "trial": {
    "width": 320,
    "issues": [],
    "truncated": false,
    "unknown_backgrounds": 0
  }
}
```

### Result from visual_debug.assess

```json
{
  "fixed": [
    [
      "overflow",
      "body > :nth-child(1)"
    ],
    [
      "reflow",
      "body"
    ]
  ],
  "introduced": [],
  "recommendation": "inspect trial"
}
```

### Component-level candidate

```css
.hero {
  width:min(100%, 37.5rem); box-sizing:border-box;
}
```

### Manual verdict

Compare the image crop at 319, 320 and 321 pixels. Verify the surrounding controls remain reachable.

**Retest.** Inspect the parent content area after accounting for border and padding. Do not assume the full viewport is usable.

## Long order identifier

### Reproduction at 320 CSS pixels

A flex item refuses to shrink and its parent is clipping overflow.

### Diagnostic exercise

```json
{
  "baseline": {
    "width": 320,
    "issues": [
      {
        "rule": "overflow",
        "selector": "body > :nth-child(1)"
      }
    ],
    "truncated": false,
    "unknown_backgrounds": 0
  },
  "trial": {
    "width": 320,
    "issues": [
      {
        "rule": "clipped",
        "selector": "body > :nth-child(1)"
      }
    ],
    "truncated": false,
    "unknown_backgrounds": 0
  }
}
```

### Result from visual_debug.assess

```json
{
  "fixed": [
    [
      "overflow",
      "body > :nth-child(1)"
    ]
  ],
  "introduced": [
    [
      "clipped",
      "body > :nth-child(1)"
    ]
  ],
  "recommendation": "keep baseline"
}
```

### Component-level candidate

```css
.order-id {
  min-inline-size:0; overflow-wrap:anywhere;
}
```

### Manual verdict

Reject the trial that merely hides the string. Copy the full ID and compare every character with the source.

**Retest.** Copy the identifier from the display and compare its length against the original string.

## Small touch action

### Reproduction at 768 CSS pixels

An icon defines the whole hit area.

### Diagnostic exercise

```json
{
  "baseline": {
    "width": 768,
    "issues": [
      {
        "rule": "target",
        "selector": "body > :nth-child(1)"
      }
    ],
    "truncated": false,
    "unknown_backgrounds": 0
  },
  "trial": {
    "width": 768,
    "issues": [],
    "truncated": false,
    "unknown_backgrounds": 0
  }
}
```

### Result from visual_debug.assess

```json
{
  "fixed": [
    [
      "target",
      "body > :nth-child(1)"
    ]
  ],
  "introduced": [],
  "recommendation": "inspect trial"
}
```

### Component-level candidate

```css
.close {
  min-width:2.75rem; min-height:2.75rem;
}
```

### Manual verdict

Measure the actual button rectangle and inspect neighbouring controls. A decorative icon can stay small.

**Retest.** Follow the focus outline around the newly expanded close button. Check that it remains visible against the panel edge.

## Low contrast caption

### Reproduction at 1440 CSS pixels

A secondary token is too light on the active surface.

### Diagnostic exercise

```json
{
  "baseline": {
    "width": 1440,
    "issues": [
      {
        "rule": "contrast",
        "selector": "body > :nth-child(1)"
      }
    ],
    "truncated": false,
    "unknown_backgrounds": 0
  },
  "trial": {
    "width": 1440,
    "issues": [
      {
        "rule": "contrast",
        "selector": "body > :nth-child(1)"
      }
    ],
    "truncated": false,
    "unknown_backgrounds": 0
  }
}
```

### Result from visual_debug.assess

```json
{
  "fixed": [],
  "introduced": [],
  "recommendation": "keep baseline"
}
```

### Component-level candidate

```css
.caption {
  color:var(--ink);
}
```

### Manual verdict

Use the computed foreground and backing. Retest the hover state and every dark-mode token mapping.

**Retest.** Check the actual text run after a font-weight change. Large text eligibility can change when the type specification changes.

## Missing product photo

### Reproduction at 768 CSS pixels

An asset fails and the image has no alternative description.

### Diagnostic exercise

```json
{
  "baseline": {
    "width": 768,
    "issues": [
      {
        "rule": "broken-image",
        "selector": "body > :nth-child(1)"
      },
      {
        "rule": "image",
        "selector": "body > :nth-child(1)"
      }
    ],
    "truncated": false,
    "unknown_backgrounds": 0
  },
  "trial": {
    "width": 768,
    "issues": [
      {
        "rule": "image",
        "selector": "body > :nth-child(1)"
      }
    ],
    "truncated": false,
    "unknown_backgrounds": 0
  }
}
```

### Result from visual_debug.assess

```json
{
  "fixed": [
    [
      "broken-image",
      "body > :nth-child(1)"
    ]
  ],
  "introduced": [],
  "recommendation": "inspect trial"
}
```

### Component-level candidate

```css
.product img {
  max-inline-size:100%; height:auto;
}
```

### Manual verdict

Repair the source and provide appropriate alt in markup. The CSS only constrains image dimensions.

**Retest.** Wait for image decoding. A temporarily empty naturalWidth before settlement does not establish a permanent error.

## Decorative thumbnail

### Reproduction at 320 CSS pixels

The image repeats adjacent text and may be decorative.

### Diagnostic exercise

```json
{
  "baseline": {
    "width": 320,
    "issues": [
      {
        "rule": "image",
        "selector": "body > :nth-child(1)"
      }
    ],
    "truncated": false,
    "unknown_backgrounds": 0
  },
  "trial": {
    "width": 320,
    "issues": [],
    "truncated": false,
    "unknown_backgrounds": 0
  }
}
```

### Result from visual_debug.assess

```json
{
  "fixed": [
    [
      "image",
      "body > :nth-child(1)"
    ]
  ],
  "introduced": [],
  "recommendation": "inspect trial"
}
```

### Component-level candidate

```css
.ornament {
  display:block; max-width:100%;
}
```

### Manual verdict

Use an explicit empty alt only after confirming no task depends on the image. Check the focusable parent still has an accessible name.

**Retest.** Hide the ornament and verify the adjacent text continues to convey the whole message.

## Intentional carousel

### Reproduction at 1440 CSS pixels

A neighbouring slide peeks into the viewport by design.

### Diagnostic exercise

```json
{
  "baseline": {
    "width": 1440,
    "issues": [
      {
        "rule": "overflow",
        "selector": "body > :nth-child(1)"
      }
    ],
    "truncated": false,
    "unknown_backgrounds": 0
  },
  "trial": {
    "width": 1440,
    "issues": [
      {
        "rule": "overflow",
        "selector": "body > :nth-child(1)"
      }
    ],
    "truncated": false,
    "unknown_backgrounds": 0
  }
}
```

### Result from visual_debug.assess

```json
{
  "fixed": [],
  "introduced": [],
  "recommendation": "keep baseline"
}
```

### Component-level candidate

```css
.rail {
  overflow-x:auto; scroll-snap-type:x proximity;
}
```

### Manual verdict

Verify keyboard access to all slides. Document any intentional overflow only after checking document scroll width.

**Retest.** Move through every interactive slide using only the keyboard. Verify the focused slide scrolls fully into view.

## Shadowed badge

### Reproduction at 768 CSS pixels

A newly translucent surface makes colour calculation uncertain.

### Diagnostic exercise

```json
{
  "baseline": {
    "width": 768,
    "issues": [
      {
        "rule": "contrast",
        "selector": "body > :nth-child(1)"
      }
    ],
    "truncated": false,
    "unknown_backgrounds": 0
  },
  "trial": {
    "width": 768,
    "issues": [],
    "truncated": false,
    "unknown_backgrounds": 1
  }
}
```

### Result from visual_debug.assess

```json
{
  "fixed": [
    [
      "contrast",
      "body > :nth-child(1)"
    ]
  ],
  "introduced": [],
  "recommendation": "keep baseline"
}
```

### Component-level candidate

```css
.badge {
  background:var(--surface); color:var(--ink);
}
```

### Manual verdict

Retest using an opaque backing or sample the real composite. A newly unknown background blocks acceptance.

**Retest.** Compare the brightest and darkest content that scrolls underneath the badge.

## Clipped script marks

### Reproduction at 320 CSS pixels

A fixed line box removes part of a script mark.

### Diagnostic exercise

```json
{
  "baseline": {
    "width": 320,
    "issues": [
      {
        "rule": "clipped",
        "selector": "body > :nth-child(1)"
      }
    ],
    "truncated": false,
    "unknown_backgrounds": 0
  },
  "trial": {
    "width": 320,
    "issues": [],
    "truncated": false,
    "unknown_backgrounds": 0
  }
}
```

### Result from visual_debug.assess

```json
{
  "fixed": [
    [
      "clipped",
      "body > :nth-child(1)"
    ]
  ],
  "introduced": [],
  "recommendation": "inspect trial"
}
```

### Component-level candidate

```css
.translation {
  height:auto; line-height:1.7; letter-spacing:normal;
}
```

### Manual verdict

Inspect marks above and below the line at 200% zoom. Confirm the following row moved without overlapping.

**Retest.** Inspect the first and last rendered lines separately. Cropping at the block edge can be invisible in its middle.

## Truncated scan

### Reproduction at 1440 CSS pixels

The document contains more nodes than the automatic scan covers.

### Diagnostic exercise

```json
{
  "baseline": {
    "width": 1440,
    "issues": [
      {
        "rule": "overflow",
        "selector": "body > :nth-child(1)"
      }
    ],
    "truncated": false,
    "unknown_backgrounds": 0
  },
  "trial": {
    "width": 1440,
    "issues": [],
    "truncated": true,
    "unknown_backgrounds": 0
  }
}
```

### Result from visual_debug.assess

```json
{
  "fixed": [
    [
      "overflow",
      "body > :nth-child(1)"
    ]
  ],
  "introduced": [],
  "recommendation": "keep baseline"
}
```

### Component-level candidate

```css
.results {
  min-width:0; max-width:100%;
}
```

### Manual verdict

Test a small isolated fixture and the last real result separately. Report the coverage boundary with the observed flags.

**Retest.** Sample the final displayed item after filtering. A virtualized list can omit most records from any one DOM snapshot.

## Regression after padding

### Reproduction at 320 CSS pixels

An enlarged control consumes more width than a non-wrapping toolbar allows.

### Diagnostic exercise

```json
{
  "baseline": {
    "width": 320,
    "issues": [
      {
        "rule": "target",
        "selector": "body > :nth-child(1)"
      }
    ],
    "truncated": false,
    "unknown_backgrounds": 0
  },
  "trial": {
    "width": 320,
    "issues": [
      {
        "rule": "overflow",
        "selector": "body > :nth-child(1)"
      },
      {
        "rule": "reflow",
        "selector": "body"
      }
    ],
    "truncated": false,
    "unknown_backgrounds": 0
  }
}
```

### Result from visual_debug.assess

```json
{
  "fixed": [
    [
      "target",
      "body > :nth-child(1)"
    ]
  ],
  "introduced": [
    [
      "overflow",
      "body > :nth-child(1)"
    ],
    [
      "reflow",
      "body"
    ]
  ],
  "recommendation": "keep baseline"
}
```

### Component-level candidate

```css
.toolbar button {
  min-block-size:2.75rem; padding-inline:.75rem;
}
```

### Manual verdict

Check the toolbar parent for wrapping. Preserve target size while changing row structure instead of shrinking icons.

**Retest.** Put the longest localized label on the last control. Check that it does not leave the toolbar at the transition.

## Long translated label

### Reproduction at 768 CSS pixels

A translated phrase exceeds a fixed control width.

### Diagnostic exercise

```json
{
  "baseline": {
    "width": 768,
    "issues": [
      {
        "rule": "overflow",
        "selector": "body > :nth-child(1)"
      },
      {
        "rule": "clipped",
        "selector": "body > :nth-child(1)"
      }
    ],
    "truncated": false,
    "unknown_backgrounds": 0
  },
  "trial": {
    "width": 768,
    "issues": [
      {
        "rule": "overflow",
        "selector": "body > :nth-child(1)"
      }
    ],
    "truncated": false,
    "unknown_backgrounds": 0
  }
}
```

### Result from visual_debug.assess

```json
{
  "fixed": [
    [
      "clipped",
      "body > :nth-child(1)"
    ]
  ],
  "introduced": [],
  "recommendation": "inspect trial"
}
```

### Component-level candidate

```css
.filter-label {
  white-space:normal; inline-size:auto;
}
```

### Manual verdict

One flag disappearing leaves horizontal overflow unresolved. Use an actual target language and inspect the menu state.

**Retest.** Confirm the dropdown arrow has room at the end of a two-line control label.
