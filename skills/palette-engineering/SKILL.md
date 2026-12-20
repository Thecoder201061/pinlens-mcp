---
name: palette-engineering
description: Turn image samples into a semantic colour system with contrast evidence, CSS and dark-mode decisions.
---

# Palette engineering

For a short run, request this guide with `section="core"`. Use `section="index"` to choose a worked case. Calibration data is illustrative. Use verified project inputs for client work.

## Gather evidence

Request the medium, required brand swatches, light or dark surfaces and actual interface states. Start with inspect_reference(source, colors=6) on an approved image. For a photographic board sample each image separately. Keep HEX, approximate area, source, object, and likely function in separate fields. Do not average a collection of unrelated art directions. If the caller only provides HEX values, skip visual claims and begin at pairing.

Inspect the preview at thumbnail and full available size. Mark the difference between a colour on a photographed product, a cast shadow, a paper background and a printed element. A white matte can inflate white on a transparent logo. Quantization can erase a small bright detail. Repeat at ten colours if necessary. If the accent is still missing, label any visual estimate explicitly. Ask for the brand file before promising exact matching. Treat RGB samples as screen approximations.

## Build candidate roles

1. Group close shades only after checking which functions they serve. Similar grays may distinguish an input border from a surface. Separate brand, neutral and status families.
2. Call audit_palette with 2–12 distinct candidates. Look at normal_passes and the full pairs. Choose the quiet surface that lets the most important text pass. Rank accent options by identifiable emphasis after meeting contrast needs. A button needs its own foreground.
3. If no pair passes, preserve the brand sample as decoration and introduce a new neutral for text. Move one end of a failing pair darker or lighter, then call check_contrast again. Record both the changed value and the design reason. Never silently report an adjusted colour as a measurement.
4. Call export_tokens(surface, ink, accent, on_accent). Resolve every avoid_normal_text warning for placements actually used. An accent may work as a filled button and fail as a text link. In that case use underlined ink for links and document the restriction.
5. Test focus, hover, error and disabled states independently. Add a non-colour cue to distinguish errors. Check adjacent boundaries and focus indicators. For photos, test actual pixels behind the glyphs or introduce a solid text plate. A passing flat swatch says nothing about a gradient's worst point.

## Worked decision

For a cream storefront try #FFF8EC as surface, #192725 as ink, #F4B547 as accent and #192725 as on-accent. Run the tool before quoting ratios. If gold text on cream fails, retain the gold fill and give the link a visible underline in dark ink. For dark mode choose a new surface first, then retest text, elevations and accent separately. Avoid blindly inverting photography.

## Handoff

Deliver an evidence ledger, a role-to-HEX table, two tested text pairs, rejected uses, CSS from the tool, and a review list for rendered states. Preserve the actual source ID. If print is requested, record stock and finish assumptions and request a printer proof before claiming colour fidelity. Never infer a spot-ink code from a preview.

## Tool contracts

Read the live MCP schema for the installed version before sending arguments. These fields describe PinLens 2.1.0.

### audit_palette

| Argument | Accepted shape | Required or default |
|---|---|---|
| `colors` | list of strings | required |

Inspect pairs, normal_passes and boolean thresholds. Duplicate swatches are removed before validation.

### check_contrast

| Argument | Accepted shape | Required or default |
|---|---|---|
| `foreground` | string | required |
| `background` | string | required |

Use normal_text_AA and large_text_AA before formatting ratio. Opaque HEX input is mandatory.

### export_tokens

| Argument | Accepted shape | Required or default |
|---|---|---|
| `surface` | string | required |
| `ink` | string | required |
| `accent` | string | required |
| `on_accent` | string | required |

Map the four tokens by role. Review contrast.body, contrast.button, contrast.accent_on_surface and avoid_normal_text.

## Calibration workshop

These are proposed screen palettes. Pass the first object to export_tokens. Compare all three pairs with the recorded result. The sample palettes are practice inputs, not extracted brand colours.

For an independent calculation, normalize each channel to 0–1. Convert sRGB to linear light, form luminance and divide the lighter adjusted value by the darker one. Compare the full-precision result before formatting.

```python
def luminance(hex_value):
    def linear(byte):
        v = byte / 255
        return v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4
    channels = bytes.fromhex(hex_value[1:])
    return sum(linear(v) * k for v,k in zip(channels, (.2126,.7152,.0722)))

def ratio(a,b):
    low, high = sorted((luminance(a),luminance(b)))
    return (high + .05) / (low + .05)

assert ratio("#FFFFFF","#000000") == 21
assert ratio("#777777","#FFFFFF") < 4.5 <= ratio("#767676","#FFFFFF")
```

Read [W3C contrast minimum](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html) for applicable text sizes and exceptions. Read [use of colour](https://www.w3.org/WAI/WCAG22/Understanding/use-of-color.html) before encoding a status. A passing sample does not certify a page.

## Silk catalogue

Will a deep berry action compete with product photography?

```json
{
  "surface": "#FAF2DD",
  "ink": "#342021",
  "accent": "#A31548",
  "on_accent": "#FFFFFF"
}
```

Actual contrast fields from export_tokens

```json
{
  "contrast": {
    "body": {
      "ratio": 13.684,
      "normal_text_AA": true,
      "large_text_AA": true
    },
    "button": {
      "ratio": 7.6138,
      "normal_text_AA": true,
      "large_text_AA": true
    },
    "accent_on_surface": {
      "ratio": 6.8197,
      "normal_text_AA": true,
      "large_text_AA": true
    }
  },
  "avoid_normal_text": []
}
```

**Decision.** Keep the photograph colour-faithful. Use berry on a small purchase control and compare a neutral variant.

**If the result is ambiguous.** If the fabric appears tinted, remove overlays from the product rather than adjusting product pixels to match the interface.

## Night venue

Can a luminous blue button also serve as a link?

```json
{
  "surface": "#111521",
  "ink": "#F2F5FC",
  "accent": "#9AB4FF",
  "on_accent": "#111521"
}
```

Actual contrast fields from export_tokens

```json
{
  "contrast": {
    "body": {
      "ratio": 16.6878,
      "normal_text_AA": true,
      "large_text_AA": true
    },
    "button": {
      "ratio": 8.9731,
      "normal_text_AA": true,
      "large_text_AA": true
    },
    "accent_on_surface": {
      "ratio": 8.9731,
      "normal_text_AA": true,
      "large_text_AA": true
    }
  },
  "avoid_normal_text": []
}
```

**Decision.** Test the two roles separately and underline links. Preserve dark ink on the luminous control.

**If the result is ambiguous.** When the button sits on a photo, give it a stable solid boundary and inspect the adjacent tone.

## Pale warning

Does a cheerful tint support white text?

```json
{
  "surface": "#FFFFFF",
  "ink": "#1F2937",
  "accent": "#FFDF70",
  "on_accent": "#FFFFFF"
}
```

Actual contrast fields from export_tokens

```json
{
  "contrast": {
    "body": {
      "ratio": 14.6791,
      "normal_text_AA": true,
      "large_text_AA": true
    },
    "button": {
      "ratio": 1.3091,
      "normal_text_AA": false,
      "large_text_AA": false
    },
    "accent_on_surface": {
      "ratio": 1.3091,
      "normal_text_AA": false,
      "large_text_AA": false
    }
  },
  "avoid_normal_text": [
    "button",
    "accent_on_surface"
  ]
}
```

**Decision.** Reserve the pale fill for a warning panel. Put the actual warning in dark ink with a descriptive label.

**If the result is ambiguous.** Retest with on_accent set to the body ink. Check status recognition in monochrome.

## Colour near the threshold

Can one visible grey step reverse the normal text result?

```json
{
  "surface": "#FFFFFF",
  "ink": "#777777",
  "accent": "#767676",
  "on_accent": "#FFFFFF"
}
```

Actual contrast fields from export_tokens

```json
{
  "contrast": {
    "body": {
      "ratio": 4.4781,
      "normal_text_AA": false,
      "large_text_AA": true
    },
    "button": {
      "ratio": 4.5422,
      "normal_text_AA": true,
      "large_text_AA": true
    },
    "accent_on_surface": {
      "ratio": 4.5422,
      "normal_text_AA": true,
      "large_text_AA": true
    }
  },
  "avoid_normal_text": [
    "body"
  ]
}
```

**Decision.** Use the boolean returned for each exact pair. A rounded display is insufficient near a threshold.

**If the result is ambiguous.** Retest the chosen value after export and inspect thin strokes at actual size.

## Botanical packaging

Should leaf green carry ingredients or remain illustrative?

```json
{
  "surface": "#F1F4EB",
  "ink": "#15372B",
  "accent": "#688964",
  "on_accent": "#FFFFFF"
}
```

Actual contrast fields from export_tokens

```json
{
  "contrast": {
    "body": {
      "ratio": 11.7032,
      "normal_text_AA": true,
      "large_text_AA": true
    },
    "button": {
      "ratio": 3.9246,
      "normal_text_AA": false,
      "large_text_AA": true
    },
    "accent_on_surface": {
      "ratio": 3.5284,
      "normal_text_AA": false,
      "large_text_AA": true
    }
  },
  "avoid_normal_text": [
    "button",
    "accent_on_surface"
  ]
}
```

**Decision.** Keep required information in high-contrast ink. A leaf shade can guide illustration without controlling body copy.

**If the result is ambiguous.** Print a physical proof on the intended stock before promising a press match.

## Dense dashboard

Does the selected row remain recognizable without blue?

```json
{
  "surface": "#F8FAFC",
  "ink": "#182230",
  "accent": "#0661BF",
  "on_accent": "#FFFFFF"
}
```

Actual contrast fields from export_tokens

```json
{
  "contrast": {
    "body": {
      "ratio": 15.3177,
      "normal_text_AA": true,
      "large_text_AA": true
    },
    "button": {
      "ratio": 6.052,
      "normal_text_AA": true,
      "large_text_AA": true
    },
    "accent_on_surface": {
      "ratio": 5.7843,
      "normal_text_AA": true,
      "large_text_AA": true
    }
  },
  "avoid_normal_text": []
}
```

**Decision.** Pair the accent with a persistent selection mark and explicit state. Inspect focus independently.

**If the result is ambiguous.** Compare adjacent rows when the table scrolls horizontally and the first column is pinned.

## Neutral prototype

Can a label pass while its container disappears?

```json
{
  "surface": "#EFEFEF",
  "ink": "#171717",
  "accent": "#EFEFEF",
  "on_accent": "#171717"
}
```

Actual contrast fields from export_tokens

```json
{
  "contrast": {
    "body": {
      "ratio": 15.5914,
      "normal_text_AA": true,
      "large_text_AA": true
    },
    "button": {
      "ratio": 15.5914,
      "normal_text_AA": true,
      "large_text_AA": true
    },
    "accent_on_surface": {
      "ratio": 1.0,
      "normal_text_AA": false,
      "large_text_AA": false
    }
  },
  "avoid_normal_text": [
    "accent_on_surface"
  ]
}
```

**Decision.** Text contrast can pass even when the fill and surface coincide. Add a border, shape or underline for the control.

**If the result is ambiguous.** Inspect focus, hover and pressed states under real browser styling.

## Ink on photo

Can a dark editorial overlay use the sampled accent?

```json
{
  "surface": "#20211C",
  "ink": "#F8EDCF",
  "accent": "#EC4826",
  "on_accent": "#000000"
}
```

Actual contrast fields from export_tokens

```json
{
  "contrast": {
    "body": {
      "ratio": 13.8964,
      "normal_text_AA": true,
      "large_text_AA": true
    },
    "button": {
      "ratio": 5.5215,
      "normal_text_AA": true,
      "large_text_AA": true
    },
    "accent_on_surface": {
      "ratio": 4.2613,
      "normal_text_AA": false,
      "large_text_AA": true
    }
  },
  "avoid_normal_text": [
    "accent_on_surface"
  ]
}
```

**Decision.** Use the measured pair only on an opaque plate. Photograph variation invalidates the plate ratio outside its area.

**If the result is ambiguous.** Test the brightest and darkest actual crop under the label at each breakpoint.

## Paper receipt

How can an overdue state survive a monochrome printer?

```json
{
  "surface": "#FFFDF8",
  "ink": "#111111",
  "accent": "#8E291E",
  "on_accent": "#FFFFFF"
}
```

Actual contrast fields from export_tokens

```json
{
  "contrast": {
    "body": {
      "ratio": 18.5752,
      "normal_text_AA": true,
      "large_text_AA": true
    },
    "button": {
      "ratio": 8.447,
      "normal_text_AA": true,
      "large_text_AA": true
    },
    "accent_on_surface": {
      "ratio": 8.3093,
      "normal_text_AA": true,
      "large_text_AA": true
    }
  },
  "avoid_normal_text": []
}
```

**Decision.** Pair red with the word overdue, a separator and a date. Keep line items independent of hue.

**If the result is ambiguous.** Export a grayscale proof and verify decimal alignment alongside the status.

## Dark mode inversion

Will a subdued hierarchy stay readable on charcoal?

```json
{
  "surface": "#18181B",
  "ink": "#71717A",
  "accent": "#6366F1",
  "on_accent": "#FFFFFF"
}
```

Actual contrast fields from export_tokens

```json
{
  "contrast": {
    "body": {
      "ratio": 3.6659,
      "normal_text_AA": false,
      "large_text_AA": true
    },
    "button": {
      "ratio": 4.4669,
      "normal_text_AA": false,
      "large_text_AA": true
    },
    "accent_on_surface": {
      "ratio": 3.9662,
      "normal_text_AA": false,
      "large_text_AA": true
    }
  },
  "avoid_normal_text": [
    "body",
    "button",
    "accent_on_surface"
  ]
}
```

**Decision.** Check secondary labels as actual text. Raise ink luminance when it fails before adjusting the brand colour.

**If the result is ambiguous.** Test a separate neutral for muted copy. Avoid reducing opacity after the contrast check.

## Outdoor notice

Can navigational green work for a low-detail sign?

```json
{
  "surface": "#FFFFDF",
  "ink": "#0B2019",
  "accent": "#006142",
  "on_accent": "#FFFFFF"
}
```

Actual contrast fields from export_tokens

```json
{
  "contrast": {
    "body": {
      "ratio": 16.6993,
      "normal_text_AA": true,
      "large_text_AA": true
    },
    "button": {
      "ratio": 7.5308,
      "normal_text_AA": true,
      "large_text_AA": true
    },
    "accent_on_surface": {
      "ratio": 7.3951,
      "normal_text_AA": true,
      "large_text_AA": true
    }
  },
  "avoid_normal_text": []
}
```

**Decision.** Use arrows and place names alongside colour. Check recognition at the intended viewing distance.

**If the result is ambiguous.** A screen ratio cannot predict sunlight or reflective printing. Inspect a physical sample.

## Two competing reds

Can a red brand action coexist with form errors?

```json
{
  "surface": "#FFF3F0",
  "ink": "#371E1E",
  "accent": "#CA3636",
  "on_accent": "#FFFFFF"
}
```

Actual contrast fields from export_tokens

```json
{
  "contrast": {
    "body": {
      "ratio": 14.1418,
      "normal_text_AA": true,
      "large_text_AA": true
    },
    "button": {
      "ratio": 5.1317,
      "normal_text_AA": true,
      "large_text_AA": true
    },
    "accent_on_surface": {
      "ratio": 4.7237,
      "normal_text_AA": true,
      "large_text_AA": true
    }
  },
  "avoid_normal_text": []
}
```

**Decision.** Use error-specific words and iconography. Keep the main action spatially separate from warnings.

**If the result is ambiguous.** If users still confuse the two, test a neutral action while holding copy constant.

## Investigate a colour association

Collect the audience's own words before suggesting a colour term. Use a real context. A green tag beside a delivery date may imply availability. The same green behind a photograph may be read as foliage. Do not infer intent from the hex code.

1. Define the exact response of interest. “Recognises an available session” can be tested more directly than “likes green”.
2. Prepare two versions using identical copy, hierarchy, spacing and photography. Keep luminance similar when isolating hue. If you cannot do that, label the result a combined hue and brightness comparison.
3. Present one sample at a time. Rotate presentation order across people when practical. Ask what looks interactive before asking for aesthetic opinions.
4. Record task outcomes, preference and interpretation separately. Someone can prefer the less usable option.
5. Check for audience-specific meanings. Avoid assuming a region, age or language guarantees a response.
6. Distinguish observations from predictions. If nobody participated, document the question to test and leave the outcome pending.

## Trace a contrast repair

Use this function for a narrow search among neutral text colours. Choose the passing neutral nearest to the starting grey. Preserve the original as an evidence value and review the proposal in context. This searches integer channel distance. It does not model perceptual distance.

```python
from pinlens import check_contrast

def nearest_grey(channel, surface):
    if not 0 <= channel <= 255:
        raise ValueError("Expected one channel from 0 to 255")
    for value in sorted(range(256), key=lambda v: (abs(channel-v), v)):
        candidate = "#" + f"{value:02X}" * 3
        check = check_contrast(candidate, surface)
        if check["normal_text_AA"]:
            return candidate, check
    raise ValueError("No tested candidate passes")

assert nearest_grey(119, "#FFFFFF")[0] == "#767676"
```

## Decide when to stop adjusting

A token is ready when its role, source and allowed pairings are documented, required states have been tested, the fallback is explicit and the owner can explain why a measured colour was changed. A passing body pair does not resolve a weak focus indicator. Keep untested states on the handoff checklist.

When the customer mandates a low-contrast brand pairing, preserve the identity in an appropriate large graphic, add legible live information on a separate backing and demonstrate the trade-off. Escalate an unresolved conflict rather than silently altering mandatory brand assets.

## Convert a failure into a customer explanation

First show the actual usage. A swatch viewed alone cannot demonstrate text contrast. On two otherwise identical controls, compare the original label with the repaired one. Describe what changed in the buyer's words. For example, “The gold stays on the button. The label uses dark green so the action is easier to distinguish.”

Include an internal ledger with measured sample, selected value, foreground, background, ratio, threshold, result, context and fallback. If the surface changes behind a sticky header, record separate entries for each state. If a translucent panel changes while scrolling, use a stable backing before claiming a constant ratio.

Check that dark mode, selection, focus and disabled states reference their own deliberate roles. If a new surface causes a previously passing pairing to fail, update the relationship in the state table and avoid a global token change that damages other pages.
