---
name: type-direction
description: Build a multilingual typographic hierarchy from visual evidence and stress-test real copy, spacing and fallback fonts.
---

# Type direction

For a short run, request this guide with `section="core"`. Use `section="index"` to choose a worked case. Calibration data is illustrative. Use verified project inputs for client work.

## Read the lettering

Collect the actual title, secondary line, body, numbers and calls to action. Ask which scripts must appear and which fonts are already cleared. Use inspect_reference for the visual sample. Separate lettering baked into a logo from reusable text. Look for repeated letters to distinguish custom drawing from a repeatable font. An isolated word or a compressed thumbnail rarely proves a font identity.

Describe width, stroke contrast, serif treatment, terminals, aperture, x-height, cap proportions, slant and rhythm. Use the shapes of a, g, R, 1 and 0 only if actually visible. Record evidence for each observation. Classify expressive display type separately from supporting type. If text sits on a curved product, flag perspective and distortion before estimating width or tracking.

## Translate into a system

1. Set the body role from reading distance and medium. Choose a fallback with similar apparent height. Compare the same words in both fonts. Equal point sizes can produce different visual weight.
2. Infer relative scale by comparing visible cap heights on similar baselines. Record ratios as ranges. Keep type size, line height and letter spacing independent. Use the smallest number of roles that explains the hierarchy. Test a single family with contrasting weights before pairing families.
3. Define a display role by its job. A condensed face can accommodate a long event name. A wide face may signal calm when the line is short. Search a specimen by observable traits, for example "condensed grotesk narrow counters numerals". Confirm actual font availability and licensing before specifying a production dependency.
4. Test reading order with case, scale and spacing only. Add colour after structure works. Call check_contrast for each text and background pairing. Use at least 4.5 to 1 for ordinary web text and reserve 3 to 1 for qualifying large type.
5. For mixed scripts, use real words and native shaping. Test Devanagari above and below the headline, matras, conjuncts and punctuation. Avoid forcing Latin tracking or uppercase transformations across scripts. Match apparent weight optically. Test native fallback, missing glyphs, line breaks and tall signs at export size.

## Trial specimen

Set "Night Market / रात्रि बाज़ार" above a short date and a location. Start with a 44 px display role on a 360 px mobile canvas and 16 px supporting text. Increase line height if marks clip. If the title wraps awkwardly, change the break at a phrase boundary or reduce width pressure before shrinking all text. Compare proportional and tabular numerals for aligned schedules.

## Return

Provide role, family category, candidate and fallback, weight, size, line height, tracking, maximum line count and evidence confidence. Include the longest tested string, fallback change, unresolved license checks and one rejected choice. Distinguish proposed values from observations. If rendering was unavailable, label all fit checks pending.

## Tool contracts

Read the live MCP schema for the installed version before sending arguments. These fields describe PinLens 2.1.0.

### suggest_regions

| Argument | Accepted shape | Required or default |
|---|---|---|
| `source` | string | required |
| `ocr` | boolean | `false` |
| `language` | string | `"eng"` |

Check ocr.status. A role_hint is only available for sufficiently confident lines with a baseline. Do not feed the whole response back as regions.

### extract_design_dna

| Argument | Accepted shape | Required or default |
|---|---|---|
| `source` | string | required |
| `regions` | list of Region or null | `null` |
| `colors` | integer | `6` |

Look for annotated.regions[].height_per_line_px. Image and decoration roles deliberately omit this field.

## Calibration workshop

Run these controls with extract_design_dna and build_design_blueprint. Each hypothetical 400 × 400 frame uses the blank paper.png from the design-dna calibration workshop. These exercises test arithmetic on caller annotations, not font recognition. Record the actual script and sample words separately after checking the real image.

### Measure the right objects

- Cap height approximations require similar unaccented capitals from the same line. Round shapes can overshoot a flat cap. Measure a range over repeated letters.
- To estimate baseline pitch, measure the same feature on successive lines. Divide the full first-to-last distance by the number of intervals. Three baselines yield two intervals.
- For tracking, compare the printed word to a rendered candidate in the same family and weight. A word-level width difference can arise from width class, shaping or kerning. Do not distribute it blindly across all character pairs.
- Compare actual spaces between inked shapes. A typeface's line box and the visible bounds answer different questions.
- If the image was photographed at an angle, check a horizontal baseline and a vertical edge. If they converge appreciably, avoid precise width and slant claims.
- Never use a hand-marked word as proof that a particular font is available, licensed or present in the target app.

```python
from statistics import median

def baseline_pitch(ys):
    if len(ys) < 2 or any(b <= a for a,b in zip(ys,ys[1:])):
        raise ValueError("Provide successive baselines in reading order")
    distances = [b-a for a,b in zip(ys,ys[1:])]
    return dict(median=median(distances), minimum=min(distances), maximum=max(distances))

assert baseline_pitch([30,54,79,103]) == dict(median=24, minimum=24, maximum=25)
```

## Devanagari marks

Can the line accommodate marks above and below the visible base? Use the specimen “प्रदर्शनी · कला और शिल्प” in a separate render.

```json
{
  "source": "paper.png",
  "regions": [
    {
      "role": "headline",
      "label": "title",
      "box": [
        0.08,
        0.05,
        0.84,
        0.16
      ],
      "lines": 1
    },
    {
      "role": "body",
      "label": "text",
      "box": [
        0.08,
        0.55,
        0.84,
        0.12
      ],
      "lines": 2
    }
  ]
}
```

Compare measured heights to the proposed cap

```json
{
  "heights": [
    {
      "role": "headline",
      "line_count": 1,
      "box_height": 64.0,
      "height_per_line_px": 64.0
    },
    {
      "role": "body",
      "line_count": 2,
      "box_height": 48.0,
      "height_per_line_px": 24.0
    }
  ],
  "type_ratio_observed": 2.666666666666667,
  "display_rem": 2.67
}
```

**Decision.** Compare the whole phrase in both the preferred and fallback font. Expand line height until no marks touch neighbouring lines.

**If the result is ambiguous.** Disable inherited letter spacing and inspect the actual shaped glyph sequence.

## Kannada invitation

Where do the tallest marks land after fallback? Use the specimen “ಕಲಾ ಪ್ರದರ್ಶನ · ಬೆಂಗಳೂರು” in a separate render.

```json
{
  "source": "paper.png",
  "regions": [
    {
      "role": "headline",
      "label": "title",
      "box": [
        0.08,
        0.05,
        0.84,
        0.21
      ],
      "lines": 1
    },
    {
      "role": "body",
      "label": "text",
      "box": [
        0.08,
        0.55,
        0.84,
        0.16
      ],
      "lines": 2
    }
  ]
}
```

Compare measured heights to the proposed cap

```json
{
  "heights": [
    {
      "role": "headline",
      "line_count": 1,
      "box_height": 84.0,
      "height_per_line_px": 84.0
    },
    {
      "role": "body",
      "line_count": 2,
      "box_height": 64.0,
      "height_per_line_px": 32.0
    }
  ],
  "type_ratio_observed": 2.625,
  "display_rem": 2.62
}
```

**Decision.** Set the heading in Kannada at its own optical size. Inspect all lines at phone width and enlarged text.

**If the result is ambiguous.** Check script coverage and the operating system fallback before reducing the display cap.

## Bilingual programme

Is one language visually subordinated by a shared line box? Use the specimen “Night Market / रात्रि बाज़ार” in a separate render.

```json
{
  "source": "paper.png",
  "regions": [
    {
      "role": "headline",
      "label": "title",
      "box": [
        0.08,
        0.05,
        0.84,
        0.28
      ],
      "lines": 2
    },
    {
      "role": "body",
      "label": "text",
      "box": [
        0.08,
        0.55,
        0.84,
        0.1
      ],
      "lines": 2
    }
  ]
}
```

Compare measured heights to the proposed cap

```json
{
  "heights": [
    {
      "role": "headline",
      "line_count": 2,
      "box_height": 112.0,
      "height_per_line_px": 56.0
    },
    {
      "role": "body",
      "line_count": 2,
      "box_height": 40.0,
      "height_per_line_px": 20.0
    }
  ],
  "type_ratio_observed": 2.8000000000000003,
  "display_rem": 2.8
}
```

**Decision.** Use equivalent translations and compare apparent weight at the same viewing size. Let line counts differ.

**If the result is ambiguous.** Set each script on its own line and retest with an actual native reader.

## Schedule numerals

Do changing digits move the time column? Use the specimen “09:05 · 11:11 · 20:48” in a separate render.

```json
{
  "source": "paper.png",
  "regions": [
    {
      "role": "headline",
      "label": "title",
      "box": [
        0.08,
        0.05,
        0.84,
        0.1
      ],
      "lines": 1
    },
    {
      "role": "body",
      "label": "text",
      "box": [
        0.08,
        0.55,
        0.84,
        0.12
      ],
      "lines": 3
    }
  ]
}
```

Compare measured heights to the proposed cap

```json
{
  "heights": [
    {
      "role": "headline",
      "line_count": 1,
      "box_height": 40.0,
      "height_per_line_px": 40.0
    },
    {
      "role": "body",
      "line_count": 3,
      "box_height": 48.0,
      "height_per_line_px": 16.0
    }
  ],
  "type_ratio_observed": 2.5,
  "display_rem": 2.5
}
```

**Decision.** Try tabular numerals in the selected face and compare the widest real value. Use a grid when the face lacks the feature.

**If the result is ambiguous.** Keep a fixed time measure and test local time formats including AM and PM.

## Price hierarchy

Is the number an editorial headline or a product value? Use the specimen “₹1,799 · inclusive of taxes” in a separate render.

```json
{
  "source": "paper.png",
  "regions": [
    {
      "role": "headline",
      "label": "title",
      "box": [
        0.08,
        0.05,
        0.84,
        0.25
      ],
      "lines": 1
    },
    {
      "role": "body",
      "label": "text",
      "box": [
        0.08,
        0.55,
        0.84,
        0.08
      ],
      "lines": 2
    }
  ]
}
```

Compare measured heights to the proposed cap

```json
{
  "heights": [
    {
      "role": "headline",
      "line_count": 1,
      "box_height": 100.0,
      "height_per_line_px": 100.0
    },
    {
      "role": "body",
      "line_count": 2,
      "box_height": 32.0,
      "height_per_line_px": 16.0
    }
  ],
  "type_ratio_observed": 6.25,
  "display_rem": 5
}
```

**Decision.** Use a dedicated price role in production. Check currency sign coverage and grouping at the actual locale.

**If the result is ambiguous.** If the price dominates the extracted scale, remove it from the headline annotations and record the correction.

## Variable font width

Does a shorter measure require a different typeface? Use the specimen “ARCHITECTURE WEEKEND” in a separate render.

```json
{
  "source": "paper.png",
  "regions": [
    {
      "role": "headline",
      "label": "title",
      "box": [
        0.08,
        0.05,
        0.84,
        0.14
      ],
      "lines": 1
    },
    {
      "role": "body",
      "label": "text",
      "box": [
        0.08,
        0.55,
        0.84,
        0.18
      ],
      "lines": 3
    }
  ]
}
```

Compare measured heights to the proposed cap

```json
{
  "heights": [
    {
      "role": "headline",
      "line_count": 1,
      "box_height": 56.0,
      "height_per_line_px": 56.0
    },
    {
      "role": "body",
      "line_count": 3,
      "box_height": 72.0,
      "height_per_line_px": 24.0
    }
  ],
  "type_ratio_observed": 2.3333333333333335,
  "display_rem": 2.33
}
```

**Decision.** Compare a supported width axis with a narrower column of copy at the same optical weight.

**If the result is ambiguous.** Avoid horizontal CSS scaling. If no width axis exists, compare a real condensed cut or allow wrapping.

## Long translation

Will an unusually long word force horizontal overflow? Use the specimen “Internationales Ausstellungsprogramm” in a separate render.

```json
{
  "source": "paper.png",
  "regions": [
    {
      "role": "headline",
      "label": "title",
      "box": [
        0.08,
        0.05,
        0.84,
        0.27
      ],
      "lines": 3
    },
    {
      "role": "body",
      "label": "text",
      "box": [
        0.08,
        0.55,
        0.84,
        0.2
      ],
      "lines": 4
    }
  ]
}
```

Compare measured heights to the proposed cap

```json
{
  "heights": [
    {
      "role": "headline",
      "line_count": 3,
      "box_height": 108.0,
      "height_per_line_px": 36.0
    },
    {
      "role": "body",
      "line_count": 4,
      "box_height": 80.0,
      "height_per_line_px": 20.0
    }
  ],
  "type_ratio_observed": 1.8,
  "display_rem": 1.8
}
```

**Decision.** Test the target language and its natural break opportunities. Maintain the text in full.

**If the result is ambiguous.** Measure zoom and fallback before permitting emergency word breaks in the component.

## Small uppercase label

Is the uppercase label a section marker rather than the hero? Use the specimen “FIELD NOTES · issue five” in a separate render.

```json
{
  "source": "paper.png",
  "regions": [
    {
      "role": "headline",
      "label": "title",
      "box": [
        0.08,
        0.05,
        0.84,
        0.06
      ],
      "lines": 1
    },
    {
      "role": "body",
      "label": "text",
      "box": [
        0.08,
        0.55,
        0.84,
        0.15
      ],
      "lines": 3
    }
  ]
}
```

Compare measured heights to the proposed cap

```json
{
  "heights": [
    {
      "role": "headline",
      "line_count": 1,
      "box_height": 24.0,
      "height_per_line_px": 24.0
    },
    {
      "role": "body",
      "line_count": 3,
      "box_height": 60.0,
      "height_per_line_px": 20.0
    }
  ],
  "type_ratio_observed": 1.2,
  "display_rem": 1.5
}
```

**Decision.** Check location and semantic importance. If it is a marker, change the role to caption and rerun.

**If the result is ambiguous.** Use the actual primary heading, or leave scale unknown if the crop excludes it.

## Display and body pairing

Does the second family contribute a useful distinction? Use the specimen “Silk & Soil · a study in texture” in a separate render.

```json
{
  "source": "paper.png",
  "regions": [
    {
      "role": "headline",
      "label": "title",
      "box": [
        0.08,
        0.05,
        0.84,
        0.22
      ],
      "lines": 1
    },
    {
      "role": "body",
      "label": "text",
      "box": [
        0.08,
        0.55,
        0.84,
        0.24
      ],
      "lines": 4
    }
  ]
}
```

Compare measured heights to the proposed cap

```json
{
  "heights": [
    {
      "role": "headline",
      "line_count": 1,
      "box_height": 88.0,
      "height_per_line_px": 88.0
    },
    {
      "role": "body",
      "line_count": 4,
      "box_height": 96.0,
      "height_per_line_px": 24.0
    }
  ],
  "type_ratio_observed": 3.666666666666667,
  "display_rem": 3.67
}
```

**Decision.** Compare a single family in two weights against the proposed pair at matching visible height.

**If the result is ambiguous.** Remove the extra family if the hierarchy survives and fallback becomes more stable.

## Editorial line breaks

Which line breaks preserve the meaning? Use the specimen “From seed to skyline” in a separate render.

```json
{
  "source": "paper.png",
  "regions": [
    {
      "role": "headline",
      "label": "title",
      "box": [
        0.08,
        0.05,
        0.84,
        0.36
      ],
      "lines": 3
    },
    {
      "role": "body",
      "label": "text",
      "box": [
        0.08,
        0.55,
        0.84,
        0.18
      ],
      "lines": 3
    }
  ]
}
```

Compare measured heights to the proposed cap

```json
{
  "heights": [
    {
      "role": "headline",
      "line_count": 3,
      "box_height": 144.0,
      "height_per_line_px": 48.0
    },
    {
      "role": "body",
      "line_count": 3,
      "box_height": 72.0,
      "height_per_line_px": 24.0
    }
  ],
  "type_ratio_observed": 2.0,
  "display_rem": 2.0
}
```

**Decision.** Mark phrase boundaries. Compare balanced and natural wrapping with real words and room for punctuation.

**If the result is ambiguous.** Remove hard breaks from shared data. Keep art-directed breaks local to the tested layout.

## Dense technical text

Can a reader distinguish similarly shaped symbols? Use the specimen “Version 2.10.4 · O0 I1 l” in a separate render.

```json
{
  "source": "paper.png",
  "regions": [
    {
      "role": "headline",
      "label": "title",
      "box": [
        0.08,
        0.05,
        0.84,
        0.09
      ],
      "lines": 1
    },
    {
      "role": "body",
      "label": "text",
      "box": [
        0.08,
        0.55,
        0.84,
        0.32
      ],
      "lines": 8
    }
  ]
}
```

Compare measured heights to the proposed cap

```json
{
  "heights": [
    {
      "role": "headline",
      "line_count": 1,
      "box_height": 36.0,
      "height_per_line_px": 36.0
    },
    {
      "role": "body",
      "line_count": 8,
      "box_height": 128.0,
      "height_per_line_px": 16.0
    }
  ],
  "type_ratio_observed": 2.25,
  "display_rem": 2.25
}
```

**Decision.** Test zero and capital O, one and lower-case l, decimals, hyphens and separators. Check copy and paste.

**If the result is ambiguous.** Use a more distinct numeral design for codes and preserve proportional text in prose.

## Ship a specimen, not just a font list

Return a short proof containing a real headline, an awkward wrap, a date, the widest price, a paragraph and the longest action label. Include the accepted and rejected faces or categories. Name the fallback and state which device actually rendered each sample.

Before approval, verify font availability separately from aesthetic suitability. Recheck when a third-party host blocks remote assets. If a font cannot be used, record an available substitute and note the change in wrapping and visible weight. Never present a guess from a screenshot as the customer's original typeface.

Use [W3C guidance on text spacing](https://www.w3.org/WAI/WCAG22/Understanding/text-spacing.html) for user overrides. Treat the override values as a robustness test. Do not advertise them as the required default settings for every script.

## Inspect missing glyphs and fallback transitions

Before rendering, create a specimen using the exact production strings. Include the longest name, shortest label, one price, one date and punctuation from the target locale. Keep a second copy in a generic system family for comparison. If the supplied font lacks a script, a mixed-family word may change apparent weight even when the computed family name stays constant.

Use this diagnostic function in an authorized test page. It reads only dimensions of the element passed to it. It does not identify a font or prove its licence.

```javascript
async function checkTypeFit(element) {
  const take = () => ({
    width: element.getBoundingClientRect().width,
    height: element.getBoundingClientRect().height,
    overflowX: element.scrollWidth - element.clientWidth,
    overflowY: element.scrollHeight - element.clientHeight
  })
  const initial = take()
  await document.fonts.ready
  const loaded = take()
  return {initial, loaded, heightChange: loaded.height - initial.height}
}
```

A zero height change may mean the font was already loaded. Compare with an explicitly forced fallback to isolate that condition. In a mixed-script paragraph inspect the actual rendered font for each script run in the host browser. Preserve joining behaviour and language metadata when breaking lines.
