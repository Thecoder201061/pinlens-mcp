---
name: palette-engineering
description: Turn image samples into a semantic colour system with contrast evidence, CSS and dark-mode decisions.
---

# Palette engineering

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
