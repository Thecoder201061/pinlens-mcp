---
name: evidence-extraction
description: Extract a defensible visual study with accurate bounds, colour roles, typography, uncertainty and client-safe evidence on a PinLens Studio board.
---

# From a reference to a design decision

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
