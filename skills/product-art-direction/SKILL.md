---
name: product-art-direction
description: Translate product references into a shoot brief, lighting tests, material-specific treatments and crop variants.
---

# Product art direction

## Establish what must stay true

Record the approved product, label version, colour reference, material, target placement, exclusions and required views. Identify immutable details such as packaging geometry, seam placement, logo spacing and quantity. Separate the actual product reference from mood references. Use inspect_reference to view each. If only a title is available, return a proposed shot list and list the missing visual evidence.

## Reverse the light

1. Locate the brightest diffuse area, the deepest contact shadow and the cast-shadow direction. Compare more than one object before inferring a key direction. A bright reflection can show a reflector or nearby window. Label competing explanations.
2. Estimate relative softness by following shadow transitions near and far from the subject. Distinguish a soft shadow edge from motion blur or focus falloff. Describe the apparent size and position of the source. Avoid unsupported wattage, lens or aperture claims.
3. Study vertical convergence, the visible top plane, apparent front-to-side ratio, horizon and scale cues. Specify an initial camera height and rotation in relation to the item. Change camera distance to adjust perspective, then reframe. Keep the label readable and do not stretch the silhouette.
4. Use layout_map on a candidate backing to identify possible copy space. Cross-check the proposed text area against specular reflections, the hero silhouette and shadow. Use an overlay guide for each requested crop. A square centre crop can remove a portrait headline or the edge of a handle.

## Choose a material test

- For polished metal, move a long diffuser until a clean gradient explains curvature. Introduce a narrow dark reflection for edge separation. Check for reflected crew and equipment.
- For clear glass, compare bright and dark backgrounds. Move edge cards until both sides remain readable. Inspect the neck and base for lost contours.
- For woven fabric, try a grazing key to expose texture and a softer frontal setup for accurate print reproduction. Check moiré at final resolution.
- For matte paper, compare a broad key with a shallow side light. Keep the printed colour sample separate from shadow and white balance effects.

## Build the shot list

Example for a tea tin — front-on ID shot on neutral stock, three-quarter hero with long left reflection, close detail of the lid seam, then a wide crop with copy on the right. Hold camera and product fixed during the lighting comparison. Record the changed variable, the observed difference and which setup survives thumbnail viewing.

## Deliver

For each shot provide purpose, framing, light position, fill or flag, surface, intended crop, negative space and a rejection criterion. Include an asset checklist and unknowns. Compare final frames to the approved product, including spelling, proportions and colour. Never invent a certification, ingredient, benefit or logo to fill an empty area.

## Diagnose the material before writing a shot brief

| Surface | Cue to inspect | Alternate explanation | Controlled reshoot |
|---|---|---|---|
| Polished metal | Long sharp light bands | Reflected window frame | Change one large reflection card while fixing the object |
| Silk | Directional highlights along folds | Local colour adjustment | Rotate fabric under the same diffuse source |
| Matte paper | Soft falloff and local fibre | JPEG grain | Photograph a flat sample and a folded one |
| Clear glass | Double edges, refraction | Duplicate retouching layer | Move a background stripe and check displacement |
| Rubber | Repeating tread detail | Post-production sharpening | Compare a direct view to grazing illumination |
| Printed foil | Highlight limited to letterforms | Screen gradient | Tilt a physical proof and check how highlights travel |

Start with an ungraded reference view if one exists. Record the intended use of the finished image. A product accuracy frame requires different handling from an expressive launch image. Maintain one neutral comparison view whenever the theme changes product colour.

## Define a crop-safe shoot

Measure the left, top, right and bottom of the required subject in fractions. List features that must survive every crop. Put a face, label or fastener on the critical list only if its role warrants protection. Compute the largest centred crop and inspect it before choosing a breakpoint-specific focal point.

```python
def centred_crop(width,height,target_ratio):
    if min(width,height,target_ratio) <= 0:
        raise ValueError("Expected positive dimensions")
    w = min(width,height*target_ratio)
    h = min(height,width/target_ratio)
    x,y = (width-w)/2,(height-h)/2
    return (x,y,x+w,y+h)

assert centred_crop(1600,900,1) == (350,0,1250,900)
```

Plot the protected bounds against the crop. If any feature falls outside, shift the crop within the original. When no shift works, use an alternative shot or a contained image with a deliberate background. Do not invent missing product features.

## Brief the photographer

State subject, purpose, angle, required label visibility, background, proposed light direction, reflection control, negative space, crop variants and acceptance check. Separate observable cues from speculative lens settings. Include a failure example such as foil falling into glare or a label being cut on mobile. Ask for a neutral comparison shot alongside the creative treatment.

## Tool contracts

Read the live MCP schema for the installed version before sending arguments. These fields describe PinLens 2.1.0.

### inspect_reference

| Argument | Accepted shape | Required or default |
|---|---|---|
| `source` | string | required |
| `colors` | integer | `5` |

Use the preview to check clipping and the palette only to identify sampling candidates. Preserve the original aspect ratio.

### layout_map

| Argument | Accepted shape | Required or default |
|---|---|---|
| `source` | string | required |
| `grid` | integer | `3` |

Use the gray variation order to identify candidates for labels. Inspect the actual scene for protected product features.
