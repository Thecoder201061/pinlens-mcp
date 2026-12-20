---
name: evidence-extraction
description: Extract a defensible visual study with accurate bounds, colour roles, typography, uncertainty and client-safe evidence on a PinLens Studio board.
---

# From a reference to a design decision

For a short run, request this guide with `section="core"`. Use `section="index"` to choose a worked case. Calibration data is illustrative. Use verified project inputs for client work.

Run this before developing a direction. Read design-dna for measurement definitions. Use the workflow below to decide which measurements deserve to appear in a customer presentation.

## Set the question

1. Write the medium, target audience, single most important action, viewing size and concrete failure to avoid. Example — a festival visitor scanning a phone must be able to find the next session without confusing its start time with the ticket deadline.
2. Assign one job to each reference. Use one for hierarchy, a second for rhythm and another for a contrasting approach. Treat a repost or crop as the same work. A single supplied reference is enough for an initial study. Label conclusions as provisional.
3. Record creator, original page, crop, access context and usage status separately. Keep confidential material out of shared boards. A usable reference may still be unsuitable for redistribution.
4. Use a working slug specific to the project. Inspect studio_read before writing. Never include credentials, meeting notes, tracking links, raw OCR or personal details in presentation fields.

## Inspect at three scales

- Thumbnail pass. Predict the first two things a viewer may notice. Name a visible cue for each. Compare an alternate explanation. A face may attract attention because of subject matter even when a tool reports stronger contrast elsewhere.
- Whole frame. Identify outer margins, content boundaries, bleed, columns, groups and focal point. Separate design from browser chrome, paper edges and shadows cast by the mockup. Record the crop. Use the identical crop for every subsequent tool.
- Detail pass. Inspect repeated glyphs, edges, colour transitions and joins. Locate one instance where a visual rule breaks. Determine whether that exception identifies a priority, compensates for optical weight or comes from a resized image.

## Measure only what can be supported

1. Call inspect_reference and suggest_regions. Run local OCR only on appropriate text. Compare each overlay with the unmarked image. Discard partial duplicates. Split a decorative container from its label. Mark fuzzy or truncated edges as uncertain and omit them if they would change a decision.
2. Use fractional coordinates measured on the oriented frame. If the visible frame starts at (30,20) inside a viewer, subtract that offset first. For a 1200 × 800 design, title bounds (96,80) through (1056,200) become [0.08,0.1,0.8,0.15]. A two-line body from (96,240) through (696,320) becomes [0.08,0.3,0.5,0.1].
3. Trace the calculation. Title height 120 px divided by body block height per line 40 px gives 3. Both left edges are at 8%. The vertical gap is 40 px. These describe visible bounds. They cannot establish a font file, CSS size, leading or baseline grid.
4. For typography record script, case, width, weight impression, stroke modulation, x-height impression and distinctive glyphs. Avoid confident font names without original files or documentation. Test substitute fonts in the real language. Verify Hindi and Kannada conjuncts, top marks, punctuation and fallback line boxes.
5. For colour, map swatches to visible locations. Distinguish backdrop, body ink, accent, photographic highlights and incidental objects. Compare area share with importance. A small marker can carry the primary action. Recheck flat interiors at high resolution before treating HEX values as brand tokens. Transparency is composited onto white. Never translate RGB directly into press specifications.
6. For structure, separate repeated distances from coincidences. Require at least two comparable gaps before calling spacing a pattern. Review each pair for intervening elements. Overlap invalidates summed area as whitespace. Treat symmetric centre alignment as a competing interpretation of a grid.
7. For materials, identify where the grain stops, the direction of cast shadows and the distribution of highlights. Describe the appearance before proposing a production method. Check if compression could explain a claimed texture.
8. Use design_knowledge with a narrow query such as typography, psychology or composition. Read the limitation alongside each recommendation. Record a test with a failure condition. Treat emotions as hypotheses for particular audiences.

## Publish reviewed evidence

Use studio_extract once per accepted study. It stores a compressed preview and measured data locally. The customer report shows palettes, selected geometric bounds, observation and transfer text. It omits the source image and the original filename. Supply a real public source URL when available.

```json
{
  "board":"festival",
  "agent":"Layout researcher",
  "image":"poster.png",
  "title":"Time and title",
  "observation":"The heading and introduction share a left edge. The heading occupies about three times the visible height of one line of supporting text.",
  "transfer":"Align the session time with the heading. Preserve the hierarchy while allowing the venue to wrap on phones.",
  "regions":[
    {"role":"headline","label":"title","box":[0.08,0.10,0.80,0.15],"lines":1},
    {"role":"body","label":"intro","box":[0.08,0.30,0.50,0.10],"lines":2}
  ]
}
```

Replace every example measurement. If the image cannot be seen, omit regions and state what remains unknown. If no image can be loaded, report a blocker instead of inventing evidence. Review evidence.samples, guides, gaps and boxes against the calculation before citing the returned ID.

## Transfer without copying

Keep one relationship, change one expression and test one outcome. Preserve the alignment, replace the original illustration with cleared artwork, and test the real date at phone width. Record what you explicitly rejected. For a conflicting reference explain which decision takes precedence and why it meets the brief. Route the evidence IDs to studio_propose or studio_directions. Read client-presentation before sending anything externally.

## Tool contracts

Read the live MCP schema for the installed version before sending arguments. These fields describe PinLens 2.1.0.

### studio_extract

| Argument | Accepted shape | Required or default |
|---|---|---|
| `board` | string | required |
| `agent` | string | required |
| `image` | string | required |
| `title` | string | required |
| `observation` | string | required |
| `transfer` | string | required |
| `regions` | list of Region or null | `null` |
| `source` | string | `""` |

Retain id and evidence. A write creates a persistent card. observation and transfer become customer-visible. Only the first twelve pair gaps and guides are retained.

### suggest_regions

| Argument | Accepted shape | Required or default |
|---|---|---|
| `source` | string | required |
| `ocr` | boolean | `false` |
| `language` | string | `"eng"` |

Decode the first JSON text item and view the second image item. layout.candidates and ocr.lines are hypotheses. OCR defaults to off.

## Calibration workshop

The cases below use invented geometry on a 400 × 400 calibration page to separate observations from interpretations. Create a white paper.png using the design-dna calibration workshop. None of the objects is detected automatically. The boxes are supplied as fixtures. Replace the filename, annotations and public wording for each real job. Each studio_extract call persists a card. Use a disposable board for rehearsal.

For each example compare the recorded sizes and gaps with a hand calculation. The output excerpt omits the synthetic background palette and the board-specific ID. The tool saves at most twelve guides and twelve gaps. Retrieve the complete geometry with extract_design_dna when counting more relationships.

## Action versus container

Which box describes the text size?

```json
{
  "board": "evidence-lab",
  "agent": "Evidence reviewer",
  "image": "paper.png",
  "title": "Action versus container",
  "observation": "The label sits inside a larger rectangle.",
  "transfer": "Size the interactive area independently of the lettering.",
  "regions": [
    {
      "role": "decoration",
      "label": "button",
      "box": [
        0.1,
        0.4,
        0.6,
        0.16
      ],
      "lines": 1
    },
    {
      "role": "action",
      "label": "label",
      "box": [
        0.22,
        0.45,
        0.36,
        0.06
      ],
      "lines": 1
    }
  ]
}
```

Geometry check with sizes in original pixels

```json
{
  "sizes": {
    "button": [
      240.0,
      64.0
    ],
    "label": [
      144.0,
      24.0
    ]
  },
  "guides": [
    [
      "button",
      "label",
      "center_x"
    ]
  ],
  "gaps": []
}
```

**Decision.** Size the interactive area independently of the lettering.

**If the result is ambiguous.** The container has no text role. Never use its height as a line-height estimate.

## Caption versus body

Should the credit drive the main body scale?

```json
{
  "board": "evidence-lab",
  "agent": "Evidence reviewer",
  "image": "paper.png",
  "title": "Caption versus body",
  "observation": "The small credit appears below the description.",
  "transfer": "Keep credits attached to their image when content stacks.",
  "regions": [
    {
      "role": "caption",
      "label": "credit",
      "box": [
        0.65,
        0.85,
        0.3,
        0.04
      ],
      "lines": 1
    },
    {
      "role": "body",
      "label": "summary",
      "box": [
        0.05,
        0.5,
        0.65,
        0.2
      ],
      "lines": 4
    }
  ]
}
```

Geometry check with sizes in original pixels

```json
{
  "sizes": {
    "credit": [
      120.0,
      16.0
    ],
    "summary": [
      260.0,
      80.0
    ]
  },
  "guides": [],
  "gaps": [
    {
      "pair": [
        "credit",
        "summary"
      ],
      "axis": "y",
      "pixels": 60.0
    }
  ]
}
```

**Decision.** Keep credits attached to their image when content stacks.

**If the result is ambiguous.** Check the editorial purpose of each line. A legal minimum or a long caption may force a separate layout.

## Mockup border

Is the empty border part of the artwork?

```json
{
  "board": "evidence-lab",
  "agent": "Evidence reviewer",
  "image": "paper.png",
  "title": "Mockup border",
  "observation": "The paper edge is visible inside the photographed frame.",
  "transfer": "Study the print in its own coordinate system before using margins.",
  "regions": [
    {
      "role": "decoration",
      "label": "frame",
      "box": [
        0.0,
        0.0,
        1.0,
        1.0
      ],
      "lines": 1
    },
    {
      "role": "image",
      "label": "print",
      "box": [
        0.15,
        0.08,
        0.7,
        0.84
      ],
      "lines": 1
    }
  ]
}
```

Geometry check with sizes in original pixels

```json
{
  "sizes": {
    "frame": [
      400.0,
      400.0
    ],
    "print": [
      280.0,
      336.0
    ]
  },
  "guides": [
    [
      "frame",
      "print",
      "center_x"
    ]
  ],
  "gaps": []
}
```

**Decision.** Study the print in its own coordinate system before using margins.

**If the result is ambiguous.** Crop the paper once. Record the transform before comparing it to the full photo.

## Occluded headline

Can the visible width prove a complete title measure?

```json
{
  "board": "evidence-lab",
  "agent": "Evidence reviewer",
  "image": "paper.png",
  "title": "Occluded headline",
  "observation": "The product covers the right edge of the title.",
  "transfer": "Reserve an unobstructed title zone on mobile.",
  "regions": [
    {
      "role": "headline",
      "label": "visible",
      "box": [
        0.05,
        0.1,
        0.55,
        0.12
      ],
      "lines": 1
    },
    {
      "role": "image",
      "label": "foreground",
      "box": [
        0.5,
        0.02,
        0.45,
        0.8
      ],
      "lines": 1
    }
  ]
}
```

Geometry check with sizes in original pixels

```json
{
  "sizes": {
    "visible": [
      220.0,
      48.0
    ],
    "foreground": [
      180.0,
      320.0
    ]
  },
  "guides": [],
  "gaps": []
}
```

**Decision.** Reserve an unobstructed title zone on mobile.

**If the result is ambiguous.** Report a lower bound on visible extent. Never extrapolate hidden characters as measured.

## Schedule association

Is top alignment enough to infer a common baseline?

```json
{
  "board": "evidence-lab",
  "agent": "Evidence reviewer",
  "image": "paper.png",
  "title": "Schedule association",
  "observation": "Time and venue share a top edge, while the venue wraps.",
  "transfer": "Use a stable time column and let the venue grow vertically.",
  "regions": [
    {
      "role": "body",
      "label": "time",
      "box": [
        0.05,
        0.25,
        0.16,
        0.06
      ],
      "lines": 1
    },
    {
      "role": "body",
      "label": "venue",
      "box": [
        0.26,
        0.25,
        0.68,
        0.12
      ],
      "lines": 2
    }
  ]
}
```

Geometry check with sizes in original pixels

```json
{
  "sizes": {
    "time": [
      64.0,
      24.0
    ],
    "venue": [
      272.0,
      48.0
    ]
  },
  "guides": [
    [
      "time",
      "venue",
      "top"
    ]
  ],
  "gaps": [
    {
      "pair": [
        "time",
        "venue"
      ],
      "axis": "x",
      "pixels": 20.0
    }
  ]
}
```

**Decision.** Use a stable time column and let the venue grow vertically.

**If the result is ambiguous.** Inspect ascenders and actual baseline positions. Different fonts can share a box top.

## Text baked into imagery

Can the product label become interface copy by scaling the image?

```json
{
  "board": "evidence-lab",
  "agent": "Evidence reviewer",
  "image": "paper.png",
  "title": "Text baked into imagery",
  "observation": "The label is inside the photographed pack.",
  "transfer": "Provide important specifications as live text beside the photo.",
  "regions": [
    {
      "role": "image",
      "label": "pack",
      "box": [
        0.15,
        0.08,
        0.7,
        0.84
      ],
      "lines": 1
    },
    {
      "role": "caption",
      "label": "printed",
      "box": [
        0.3,
        0.4,
        0.4,
        0.08
      ],
      "lines": 2
    }
  ]
}
```

Geometry check with sizes in original pixels

```json
{
  "sizes": {
    "pack": [
      280.0,
      336.0
    ],
    "printed": [
      160.0,
      32.0
    ]
  },
  "guides": [
    [
      "pack",
      "printed",
      "center_x"
    ]
  ],
  "gaps": []
}
```

**Decision.** Provide important specifications as live text beside the photo.

**If the result is ambiguous.** Treat packaging and interface typography separately. Check curvature and perspective before measuring.

## Paired actions

Does equal size imply equal importance?

```json
{
  "board": "evidence-lab",
  "agent": "Evidence reviewer",
  "image": "paper.png",
  "title": "Paired actions",
  "observation": "Two actions have equal visible footprints.",
  "transfer": "Give the main action a clearer label and isolate it from the alternative.",
  "regions": [
    {
      "role": "action",
      "label": "primary",
      "box": [
        0.05,
        0.55,
        0.44,
        0.12
      ],
      "lines": 1
    },
    {
      "role": "action",
      "label": "secondary",
      "box": [
        0.51,
        0.55,
        0.44,
        0.12
      ],
      "lines": 1
    }
  ]
}
```

Geometry check with sizes in original pixels

```json
{
  "sizes": {
    "primary": [
      176.0,
      48.0
    ],
    "secondary": [
      176.0,
      48.0
    ]
  },
  "guides": [
    [
      "primary",
      "secondary",
      "top"
    ],
    [
      "primary",
      "secondary",
      "bottom"
    ]
  ],
  "gaps": [
    {
      "pair": [
        "primary",
        "secondary"
      ],
      "axis": "x",
      "pixels": 8.0
    }
  ]
}
```

**Decision.** Give the main action a clearer label and isolate it from the alternative.

**If the result is ambiguous.** Review background, border and wording in the full frame. Check actual click targets independently.

## Reused ornament

Does repeated size establish a reusable component?

```json
{
  "board": "evidence-lab",
  "agent": "Evidence reviewer",
  "image": "paper.png",
  "title": "Reused ornament",
  "observation": "Two accents occupy equal areas near opposite corners.",
  "transfer": "Preserve framing with original geometric details.",
  "regions": [
    {
      "role": "decoration",
      "label": "star",
      "box": [
        0.1,
        0.1,
        0.08,
        0.08
      ],
      "lines": 1
    },
    {
      "role": "decoration",
      "label": "seal",
      "box": [
        0.82,
        0.1,
        0.08,
        0.08
      ],
      "lines": 1
    }
  ]
}
```

Geometry check with sizes in original pixels

```json
{
  "sizes": {
    "star": [
      32.0,
      32.0
    ],
    "seal": [
      32.0,
      32.0
    ]
  },
  "guides": [
    [
      "star",
      "seal",
      "top"
    ],
    [
      "star",
      "seal",
      "bottom"
    ]
  ],
  "gaps": [
    {
      "pair": [
        "star",
        "seal"
      ],
      "axis": "x",
      "pixels": 256.0
    }
  ]
}
```

**Decision.** Preserve framing with original geometric details.

**If the result is ambiguous.** Confirm identical purpose and states before merging into a design token.

## Multilingual stack

Can visible height be compared as if both scripts share metrics?

```json
{
  "board": "evidence-lab",
  "agent": "Evidence reviewer",
  "image": "paper.png",
  "title": "Multilingual stack",
  "observation": "One script uses more vertical space than the translation.",
  "transfer": "Give each language its own tested line box.",
  "regions": [
    {
      "role": "headline",
      "label": "local",
      "box": [
        0.08,
        0.15,
        0.84,
        0.18
      ],
      "lines": 1
    },
    {
      "role": "body",
      "label": "translation",
      "box": [
        0.08,
        0.37,
        0.84,
        0.12
      ],
      "lines": 2
    }
  ]
}
```

Geometry check with sizes in original pixels

```json
{
  "sizes": {
    "local": [
      336.0,
      72.0
    ],
    "translation": [
      336.0,
      48.0
    ]
  },
  "guides": [
    [
      "local",
      "translation",
      "left"
    ],
    [
      "local",
      "translation",
      "right"
    ],
    [
      "local",
      "translation",
      "center_x"
    ]
  ],
  "gaps": [
    {
      "pair": [
        "local",
        "translation"
      ],
      "axis": "y",
      "pixels": 16.0
    }
  ]
}
```

**Decision.** Give each language its own tested line box.

**If the result is ambiguous.** Compare equivalent phrases in the same script before accepting a scale ratio.

## Product breathing room

Is the margin product whitespace or a file boundary?

```json
{
  "board": "evidence-lab",
  "agent": "Evidence reviewer",
  "image": "paper.png",
  "title": "Product breathing room",
  "observation": "The object and copy share two edges.",
  "transfer": "Try one shared width with a flexible vertical gap.",
  "regions": [
    {
      "role": "image",
      "label": "product",
      "box": [
        0.12,
        0.08,
        0.76,
        0.53
      ],
      "lines": 1
    },
    {
      "role": "body",
      "label": "copy",
      "box": [
        0.12,
        0.7,
        0.76,
        0.15
      ],
      "lines": 3
    }
  ]
}
```

Geometry check with sizes in original pixels

```json
{
  "sizes": {
    "product": [
      304.0,
      212.0
    ],
    "copy": [
      304.0,
      60.0
    ]
  },
  "guides": [
    [
      "product",
      "copy",
      "left"
    ],
    [
      "product",
      "copy",
      "right"
    ],
    [
      "product",
      "copy",
      "center_x"
    ]
  ],
  "gaps": [
    {
      "pair": [
        "product",
        "copy"
      ],
      "axis": "y",
      "pixels": 36.0
    }
  ]
}
```

**Decision.** Try one shared width with a flexible vertical gap.

**If the result is ambiguous.** Check the silhouette and transparent padding in the source image.

## Reject false precision

Do not quote two decimal places merely because the tool returns them. If a 320-pixel preview gives an edge uncertainty of two pixels, the normalized uncertainty is about 0.00625. Two such independent edge estimates can shift a gap by four preview pixels. On a 1280-pixel original that is sixteen original pixels.

```python
def gap_interval(gap, preview_width, source_width, edge_error):
    if preview_width <= 0 or source_width <= 0 or edge_error < 0:
        raise ValueError("Invalid measurement scale")
    scale = source_width / preview_width
    return ((gap - 2 * edge_error)*scale, (gap + 2 * edge_error)*scale)

assert gap_interval(12,320,1280,2) == (32,64)
```

This is a conservative range under the stated error model. A range crossing zero means even the direction of the gap is uncertain. Ask for a clearer view if that would change the layout decision. Describe the relationship qualitatively when precise transfer is unnecessary.

Keep separate fields for a measurement that is unknown, a feature that is absent and a feature that is irrelevant to the medium. For example, an image containing no text cannot establish a type scale. A print-only board has no demonstrated hover state. These cases need different follow-up work.
