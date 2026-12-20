---
name: creative-reasoning
description: Invent distinct art directions from evidence, check which creative assumption matters, and justify an original Studio proposal with a falsifiable design test.
---

# Creative reasoning

For a short run, request this guide with `section="core"`. Use `section="index"` to choose a worked case. Calibration data is illustrative. Use verified project inputs for client work.

## Define the conflict

Start when a brief supplies a desired impression but leaves several visual solutions open. End when a reviewer can choose a route or name the missing evidence. Preserve the user's terminology in a private ledger and translate it into a behaviour you can inspect.

1. Identify the person making the decision. Name the person who must use the result separately. A festival director may value recognition while a visitor needs the next start time.
2. Describe the first useful action using a verb and an object. “Find the accessible entrance” is testable. “Feel the energy” needs a second question.
3. Separate non-negotiable content and format from inspiration. If the client requires the venue, preserve the venue even if a reference omits it.
4. Identify two plausible interpretations of each adjective. Premium may mean exceptional material detail or editorial restraint. Test them separately.
5. Write the tension as a question. Can a dramatic crop preserve enough context to identify the product? Can a dense schedule keep related information together?
6. Name a functional invariant. If a one-line date is essential, change the column width or composition before reducing text to an unreadable size.
7. Stop and clarify only when two interpretations would create materially incompatible outcomes and the available evidence cannot resolve them. Otherwise mark a reversible assumption.

## Build an evidence ledger

Use studio_read with the board name. Read through the last cursor. Mark each candidate by ID, role, observation, transfer and uncertainty. Read the actual preview before making a visual claim. A task or an idea can be useful context, but it does not establish what an image contains.

| Field | Festival example | Reject when |
|---|---|---|
| Constraint | Phone visitor needs a date and location | The reviewer never required this and it is being presented as approved |
| Observation | Date aligns with the left edge of each title | The visible date belongs to the browser chrome |
| Mechanism | Repeating the time position may reduce searching | The statement claims to prove attention |
| Translation | Build a fixed time rail on wide layouts | It breaks at the narrowest required size |
| Risk | Long dates crowd translated names | No realistic sample has been selected |
| Test | Use a two-line title and the longest available venue | The two candidates use different copy |

For cues that appear across multiple images, check provenance. A repost does not add independent support. A single expressive example may still justify experimentation. Label its influence explicitly.

## Diverge by changing structure

Make one low-detail prototype per hypothesis. Work in grayscale until the relationships are distinct. Use the same real words, image aspect and required controls in each. Sketch first using rectangles and text roles. Colour changes alone do not demonstrate alternative structures.

### Route A — utility

Lead with the task. Place the action next to the information needed to make the decision. Use alignment and proximity to reduce ambiguity. Remove the illustration temporarily. If meaning disappears, restore a useful cue in the content.

### Route B — recognition

Lead with a distinctive shape or crop. Reserve a readable area for the name. Test the silhouette at a thumbnail size, then put the subject back. If two products look identical in silhouette, shift emphasis to a distinguishing feature.

### Route C — discovery

Use a sequence of overview, detail and payoff. Give each detail a purpose. Make the essential information available without animation. If the sequence adds steps without adding understanding, collapse it.

### Independent route — analogy

1. Name the problem independently of the industry. A crowded programme and a railway timetable both require matching an event to a time.
2. Find an adjacent practice with the same information problem. Record the source and its function.
3. Extract a relationship. A line connects a stop to the correct time. The railway logo, map and exact route colours contribute nothing to the programme.
4. Replace the source vocabulary. A registration mark from printmaking can take the place of a stop symbol.
5. Reverse one convention. A mobile time rail may move above the title instead of shrinking the activity column.
6. Identify where the analogy fails. Timetables suggest one sequence while festival sessions may overlap. Represent simultaneous sessions as separate labelled choices.
7. Test the invariant again. A visually strong result still fails if the visitor cannot distinguish the times.

## Run controlled comparisons

Write the expected effect before looking at a preferred result. Hold content, available width, viewing distance and font readiness constant. Change the smallest meaningful relationship. If the hypothesis depends on several variables, label the test as a comparison of whole concepts.

Use hard constraints first. Missing content, broken controls or unapproved asset use block selection regardless of weighted preferences. Score each remaining requirement from observed evidence. Leave unmeasured dimensions unknown.

```python
def compare_routes(scores, weights):
    if set(scores) != set(weights) or not weights:
        raise ValueError("Match one score to each criterion")
    if any(w <= 0 for w in weights.values()):
        raise ValueError("Use positive weights")
    if None in scores.values():
        return None
    if not all(v in (0, 1, 2) for v in scores.values()):
        raise ValueError("Use 0, 1 or 2")
    return sum(scores[k] * weights[k] for k in scores) / (2 * sum(weights.values()))

criteria = dict(scan=4, identity=2, effort=1)
assert compare_routes(dict(scan=2, identity=1, effort=2), criteria) == 12 / 14
assert compare_routes(dict(scan=None, identity=2, effort=2), criteria) is None
```

These numbers describe a local decision rule. They do not measure creativity. Recalculate with the reviewer’s second priority first. If the recommendation changes, present both routes and explain the value judgement behind the tie.

## Publish a proposal

Use studio_directions when the input is a set of two to six image cards. Each direction is a starting hypothesis. The algorithm picks colours and image cues. It does not see meaning, audience or visual originality. Treat each selected swatch as a candidate.

For the independent route, use studio_propose. Select one to six distinct reference, idea or critique cards. When supplying visible copy, send all five fields. The CTA links to a section on the starter page. Do not promise checkout or network behaviour based on a static link.

Before writing a proposal, use check_contrast for the intended body pair. If the brand accent fails on the background, use a separate readable text colour. Confirm the reference source is suitable for the stated contribution.

Give the reviewer a concise statement with four parts. State the decision, cite the supporting card, describe the trade-off and specify the next test. Keep private drafts and internal discussion out of public copy.

## Handle disagreement

If a reviewer says the layout feels expensive but cold, ask which visible cue created distance only if necessary. Compare a warmer neutral against the exact same structure. If the concern persists, adjust photography, content tone or density in a separate trial. Avoid changing all variables at once.

If two reviewers disagree, preserve the controlling requirement, record each perspective and identify who owns the final decision. A majority vote among agents cannot substitute for a reviewer.

If the client likes a reference for one attribute, isolate it. Replace the rest. Explain which choices were carried forward and which would conflict with the project. Obtain a new review for material revisions.

## Reading and transfer

Use the [Nielsen Norman Group visual design principles](https://media.nngroup.com/media/articles/attachments/Principles_Visual_Design-A4.pdf) to frame a comparison of scale, contrast and grouping. Use [Milanote's brand strategy guide](https://milanote.com/guide/brand-strategy) when feedback needs to cover a brand system. These are starting points for tests. Neither validates a specific customer's preference.

## Tool contracts

Read the live MCP schema for the installed version before sending arguments. These fields describe PinLens 2.1.0.

### studio_directions

| Argument | Accepted shape | Required or default |
|---|---|---|
| `board` | string | required |
| `brief` | string | required |
| `ids` | list of integers | required |
| `goal` | clarity, impact, discovery | `"clarity"` |

Pass two to six different image IDs. preferred follows the given goal. Check anchor and cue by inspecting the source.

### studio_propose

| Argument | Accepted shape | Required or default |
|---|---|---|
| `board` | string | required |
| `agent` | string | required |
| `title` | string | required |
| `inputs` | list of integers | required |
| `layout` | string | required |
| `rationale` | string | required |
| `risk` | string | required |
| `test` | string | required |
| `surface` | string | required |
| `ink` | string | required |
| `accent` | string | required |
| `copy` | PageCopy or null | `null` |

Use id as the new target. Inspect accent_contrast. Poor body contrast raises an error. Presentation copy must contain all five visible fields.

### design_knowledge

| Argument | Accepted shape | Required or default |
|---|---|---|
| `query` | string | `""` |

Retrieve rules and review the action, test, boundary and source for each. Empty query lists all topics.

## Calibration workshop

The exercises use a fresh demo board named atlas. Its two reference cards are geometric controls. In each exercise, the new subject and analogy are hypotheses supplied by the brief. They are not discoveries about the demo images. Use real evidence IDs when advising a customer. The examples show studio_propose arguments and actual contrast results. Publishing creates a new direction, so avoid replaying training data on a shared board.

### Mechanism for generating a fourth route

State an invariant, select an unrelated practice solving a similar constraint, borrow a relationship and test the point at which the analogy fails. A useful move changes ordering, grouping, scale, cropping or sequence. A new style adjective alone does not address the underlying question.

## Tidal index

### Brief and invariant

Design for a coastal visitor guide. A visitor needs a departure window before choosing a walk.

### Analogy under test

Study the structure of a tide chart. Identify which relationship could transfer before viewing decorative details. Use the original two studies only for geometric cues.

### Proposed studio_propose call

```json
{
  "board": "atlas",
  "agent": "Concept lead",
  "title": "Tidal index",
  "inputs": [
    1,
    2
  ],
  "layout": "Place the safe time beside the walk name and move scenery below the practical information.",
  "rationale": "A repeated marker provides a predictable place to look for the next departure.",
  "risk": "A continuous line might suggest that every walk is connected.",
  "test": "Show two overlapping departures and verify that each has its own meeting point.",
  "surface": "#FFF9EA",
  "ink": "#153538",
  "accent": "#E48938"
}
```

### Independent checks

The accent fields come from the proposal. The body fields come from check_contrast. The tool checks opacity and foreground assumptions through the supplied HEX pairs only.

```json
{
  "accent_contrast": {
    "ratio": 2.5195,
    "normal_text_AA": false,
    "large_text_AA": false
  },
  "body_check": {
    "ratio": 12.5078,
    "normal_text_AA": true,
    "large_text_AA": true
  }
}
```

### Counterproposal

Compare time-first with place-first while keeping both labels visible.

### Evidence needed before selection

Show two overlapping departures and verify that each has its own meeting point.

**Reject the analogy** if the timeline suggests a guaranteed departure when the safe window depends on local conditions.

## Stitch map

### Brief and invariant

Design for a apparel collection. A shopper must understand where the seam changes the garment.

### Analogy under test

Study the structure of a topographic contour map. Identify which relationship could transfer before viewing decorative details. Use the original two studies only for geometric cues.

### Proposed studio_propose call

```json
{
  "board": "atlas",
  "agent": "Concept lead",
  "title": "Stitch map",
  "inputs": [
    1,
    2
  ],
  "layout": "Use one large silhouette beside a narrow strip of numbered construction details.",
  "rationale": "Connect each callout to a visible seam. Translate the repetition of the second study into an index.",
  "risk": "Fine lines may disappear on a dark fabric.",
  "test": "At phone width inspect every callout on the lightest and darkest product.",
  "surface": "#F6F2EB",
  "ink": "#232724",
  "accent": "#446D58"
}
```

### Independent checks

The accent fields come from the proposal. The body fields come from check_contrast. The tool checks opacity and foreground assumptions through the supplied HEX pairs only.

```json
{
  "accent_contrast": {
    "ratio": 5.2653,
    "normal_text_AA": true,
    "large_text_AA": true
  },
  "body_check": {
    "ratio": 13.5667,
    "normal_text_AA": true,
    "large_text_AA": true
  }
}
```

### Counterproposal

If labels disappear, replace leaders with a separate numbered detail row.

### Evidence needed before selection

At phone width inspect every callout on the lightest and darkest product.

**Check the cue** with a garment that lacks the emphasized seam. Remove the callout instead of inventing a feature.

## Ink register

### Brief and invariant

Design for a print festival. Dates must remain associated with parallel workshops.

### Analogy under test

Study the structure of a registration marks. Identify which relationship could transfer before viewing decorative details. Use the original two studies only for geometric cues.

### Proposed studio_propose call

```json
{
  "board": "atlas",
  "agent": "Concept lead",
  "title": "Ink register",
  "inputs": [
    1,
    2
  ],
  "layout": "Anchor each date in a narrow rail. Use one filled circle to distinguish a featured session.",
  "rationale": "The isolated disc in study one provides a shape independent of brand lettering.",
  "risk": "Circles can look like selectable controls.",
  "test": "Ask whether the mark seems clickable and check the real action label.",
  "surface": "#F5EAD4",
  "ink": "#133D35",
  "accent": "#EC5934"
}
```

### Independent checks

The accent fields come from the proposal. The body fields come from check_contrast. The tool checks opacity and foreground assumptions through the supplied HEX pairs only.

```json
{
  "accent_contrast": {
    "ratio": 2.9118,
    "normal_text_AA": false,
    "large_text_AA": false
  },
  "body_check": {
    "ratio": 10.0781,
    "normal_text_AA": true,
    "large_text_AA": true
  }
}
```

### Counterproposal

Replace the circle with a printed index if it competes with navigation.

### Evidence needed before selection

Ask whether the mark seems clickable and check the real action label.

**Check the symbol** beside a real radio button. Reuse would confuse a printed mark with a choice.

## Quiet orbit

### Brief and invariant

Design for a planetary science lesson. Learners need an overview before examining details.

### Analogy under test

Study the structure of a museum specimen drawers. Identify which relationship could transfer before viewing decorative details. Use the original two studies only for geometric cues.

### Proposed studio_propose call

```json
{
  "board": "atlas",
  "agent": "Concept lead",
  "title": "Quiet orbit",
  "inputs": [
    1,
    2
  ],
  "layout": "Use one large diagram followed by three captioned detail crops with explicit scale notes.",
  "rationale": "The shift from a single mass to repeated details creates a clear change in viewing scale.",
  "risk": "Separate crops can imply the bodies are equally large.",
  "test": "Check that each diagram has a scale or a clear statement that it is illustrative.",
  "surface": "#101C34",
  "ink": "#F4F8FC",
  "accent": "#9AC7F2"
}
```

### Independent checks

The accent fields come from the proposal. The body fields come from check_contrast. The tool checks opacity and foreground assumptions through the supplied HEX pairs only.

```json
{
  "accent_contrast": {
    "ratio": 9.5543,
    "normal_text_AA": true,
    "large_text_AA": true
  },
  "body_check": {
    "ratio": 15.8996,
    "normal_text_AA": true,
    "large_text_AA": true
  }
}
```

### Counterproposal

If scale becomes misleading, replace crops with a single annotated overview.

### Evidence needed before selection

Check that each diagram has a scale or a clear statement that it is illustrative.

**Check the scale** with one large body and one small satellite. Ask what comparison the viewer believes the diagram supports.

## Folded route

### Brief and invariant

Design for a transit directions. A traveller must act one step at a time without losing the destination.

### Analogy under test

Study the structure of a paper folding instructions. Identify which relationship could transfer before viewing decorative details. Use the original two studies only for geometric cues.

### Proposed studio_propose call

```json
{
  "board": "atlas",
  "agent": "Concept lead",
  "title": "Folded route",
  "inputs": [
    1,
    2
  ],
  "layout": "Keep the destination fixed above a vertical sequence. Give each turn one verb and landmark.",
  "rationale": "Ordered repetition can make the next step predictable without needing a map legend.",
  "risk": "Repeating identical blocks can hide a missed turn.",
  "test": "Start in the middle of the list and locate the next landmark without earlier context.",
  "surface": "#FFFFFF",
  "ink": "#102B38",
  "accent": "#006DA4"
}
```

### Independent checks

The accent fields come from the proposal. The body fields come from check_contrast. The tool checks opacity and foreground assumptions through the supplied HEX pairs only.

```json
{
  "accent_contrast": {
    "ratio": 5.6398,
    "normal_text_AA": true,
    "large_text_AA": true
  },
  "body_check": {
    "ratio": 14.7401,
    "normal_text_AA": true,
    "large_text_AA": true
  }
}
```

### Counterproposal

Repeat the landmark at the start of each step if navigation depends on memory.

### Evidence needed before selection

Start in the middle of the list and locate the next landmark without earlier context.

**Check the sequence** for a person entering after the first turn. A missing starting context can break the story.

## Changing light

### Brief and invariant

Design for a furniture catalogue. The surface finish must stay credible under multiple lighting conditions.

### Analogy under test

Study the structure of a architectural daylight study. Identify which relationship could transfer before viewing decorative details. Use the original two studies only for geometric cues.

### Proposed studio_propose call

```json
{
  "board": "atlas",
  "agent": "Concept lead",
  "title": "Changing light",
  "inputs": [
    1,
    2
  ],
  "layout": "Pair one neutral overview with separately labelled lighting studies in a horizontal strip.",
  "rationale": "Hold scale and viewpoint constant so the viewer can compare material behaviour.",
  "risk": "Changing light may look like changing product colour.",
  "test": "Ask a reviewer whether the two views show one finish or two variants.",
  "surface": "#F5F0E7",
  "ink": "#352D26",
  "accent": "#A17B55"
}
```

### Independent checks

The accent fields come from the proposal. The body fields come from check_contrast. The tool checks opacity and foreground assumptions through the supplied HEX pairs only.

```json
{
  "accent_contrast": {
    "ratio": 3.3761,
    "normal_text_AA": false,
    "large_text_AA": true
  },
  "body_check": {
    "ratio": 11.8995,
    "normal_text_AA": true,
    "large_text_AA": true
  }
}
```

### Counterproposal

Remove ambient colour from the main image and keep environmental context separate.

### Evidence needed before selection

Ask a reviewer whether the two views show one finish or two variants.

**Check colour constancy** on a calibrated sample when product accuracy is required. Keep colour differences qualified until reviewed.

## Opening frame

### Brief and invariant

Design for a independent cinema listings. A viewer must compare showtimes without losing the film title.

### Analogy under test

Study the structure of a contact sheet. Identify which relationship could transfer before viewing decorative details. Use the original two studies only for geometric cues.

### Proposed studio_propose call

```json
{
  "board": "atlas",
  "agent": "Concept lead",
  "title": "Opening frame",
  "inputs": [
    1,
    2
  ],
  "layout": "Use a wide frame for the selected film and a plain list of showtimes directly below.",
  "rationale": "Moving from one isolated shape to a sequence gives imagery and choices separate roles.",
  "risk": "A wide frame might push all times off a phone screen.",
  "test": "Check a short landscape phone and a long translated title.",
  "surface": "#201C25",
  "ink": "#F6EDE6",
  "accent": "#FFA665"
}
```

### Independent checks

The accent fields come from the proposal. The body fields come from check_contrast. The tool checks opacity and foreground assumptions through the supplied HEX pairs only.

```json
{
  "accent_contrast": {
    "ratio": 8.6861,
    "normal_text_AA": true,
    "large_text_AA": true
  },
  "body_check": {
    "ratio": 14.4909,
    "normal_text_AA": true,
    "large_text_AA": true
  }
}
```

### Counterproposal

Replace the wide frame with a small key still when the first time would be hidden.

### Evidence needed before selection

Check a short landscape phone and a long translated title.

**Check the crop** with a portrait film poster. A wide still may be missing for some listings.

## Two voices

### Brief and invariant

Design for a bilingual literature festival. Both scripts need comparable status even when translations differ in length.

### Analogy under test

Study the structure of a parallel translation edition. Identify which relationship could transfer before viewing decorative details. Use the original two studies only for geometric cues.

### Proposed studio_propose call

```json
{
  "board": "atlas",
  "agent": "Concept lead",
  "title": "Two voices",
  "inputs": [
    1,
    2
  ],
  "layout": "Stack languages on phones and align by paragraph group on large screens.",
  "rationale": "Consistent entry points help readers choose a script without forcing glyphs into identical heights.",
  "risk": "Alternating languages inside a paragraph may disrupt reading order.",
  "test": "Read the page with each language selected and verify native shaping and heading order.",
  "surface": "#FCF7EE",
  "ink": "#2B233D",
  "accent": "#69437C"
}
```

### Independent checks

The accent fields come from the proposal. The body fields come from check_contrast. The tool checks opacity and foreground assumptions through the supplied HEX pairs only.

```json
{
  "accent_contrast": {
    "ratio": 7.3029,
    "normal_text_AA": true,
    "large_text_AA": true
  },
  "body_check": {
    "ratio": 13.9509,
    "normal_text_AA": true,
    "large_text_AA": true
  }
}
```

### Counterproposal

Use a language switch and preserve the reader's section when changing languages.

### Evidence needed before selection

Read the page with each language selected and verify native shaping and heading order.

**Check the reading experience** by following only one language from top to bottom. Keep translated equivalents linked.

## Open inventory

### Brief and invariant

Design for a small parts supplier. Every part must remain linked to its identifier.

### Analogy under test

Study the structure of a repair manual exploded view. Identify which relationship could transfer before viewing decorative details. Use the original two studies only for geometric cues.

### Proposed studio_propose call

```json
{
  "board": "atlas",
  "agent": "Concept lead",
  "title": "Open inventory",
  "inputs": [
    1,
    2
  ],
  "layout": "Use a diagram at the top and a numbered parts list below. Keep labels outside the artwork.",
  "rationale": "The geometric studies suggest a distinction between one whole and several repeatable parts.",
  "risk": "Numbers can become ambiguous when the list is filtered.",
  "test": "Filter the parts list and verify that the surviving identifiers still match the diagram.",
  "surface": "#EFF4F5",
  "ink": "#142629",
  "accent": "#007468"
}
```

### Independent checks

The accent fields come from the proposal. The body fields come from check_contrast. The tool checks opacity and foreground assumptions through the supplied HEX pairs only.

```json
{
  "accent_contrast": {
    "ratio": 5.1186,
    "normal_text_AA": true,
    "large_text_AA": true
  },
  "body_check": {
    "ratio": 14.1365,
    "normal_text_AA": true,
    "large_text_AA": true
  }
}
```

### Counterproposal

Use stable printed IDs rather than assigning new row positions after each filter.

### Evidence needed before selection

Filter the parts list and verify that the surviving identifiers still match the diagram.

**Check the identifier** after deleting one row. Preserve the printed part number when the display order changes.

## Rain window

### Brief and invariant

Design for a local weather display. The next likely rain period needs a textual alternative to colour.

### Analogy under test

Study the structure of a woven thread samples. Identify which relationship could transfer before viewing decorative details. Use the original two studies only for geometric cues.

### Proposed studio_propose call

```json
{
  "board": "atlas",
  "agent": "Concept lead",
  "title": "Rain window",
  "inputs": [
    1,
    2
  ],
  "layout": "Use labelled time bands with a separate plain-language summary above the chart.",
  "rationale": "Repeated narrow bands can compress a long day while a single marker indicates now.",
  "risk": "The marker can be mistaken for the highest reading.",
  "test": "Remove colour and ask the reviewer to identify now and the next rain window separately.",
  "surface": "#EDF2FB",
  "ink": "#142F55",
  "accent": "#435DBF"
}
```

### Independent checks

The accent fields come from the proposal. The body fields come from check_contrast. The tool checks opacity and foreground assumptions through the supplied HEX pairs only.

```json
{
  "accent_contrast": {
    "ratio": 5.2562,
    "normal_text_AA": true,
    "large_text_AA": true
  },
  "body_check": {
    "ratio": 11.9263,
    "normal_text_AA": true,
    "large_text_AA": true
  }
}
```

### Counterproposal

Add direct labels and remove the peak treatment if the two marks compete.

### Evidence needed before selection

Remove colour and ask the reviewer to identify now and the next rain window separately.

**Check uncertainty** when the forecast is missing. The absence of a sample is not evidence of dry weather.

## Open shelf

### Brief and invariant

Design for a community book exchange. A reader needs to distinguish an available title from a waiting list.

### Analogy under test

Study the structure of a library shelf tabs. Identify which relationship could transfer before viewing decorative details. Use the original two studies only for geometric cues.

### Proposed studio_propose call

```json
{
  "board": "atlas",
  "agent": "Concept lead",
  "title": "Open shelf",
  "inputs": [
    1,
    2
  ],
  "layout": "Group by availability using named dividers. Keep book covers subordinate to titles.",
  "rationale": "A sequence interrupted by a clear boundary helps separate choices with different next actions.",
  "risk": "A title may appear twice if multiple copies are in different states.",
  "test": "Try a book with one available copy and two checked out copies.",
  "surface": "#F3F4E8",
  "ink": "#253925",
  "accent": "#D3EB70"
}
```

### Independent checks

The accent fields come from the proposal. The body fields come from check_contrast. The tool checks opacity and foreground assumptions through the supplied HEX pairs only.

```json
{
  "accent_contrast": {
    "ratio": 1.1907,
    "normal_text_AA": false,
    "large_text_AA": false
  },
  "body_check": {
    "ratio": 11.189,
    "normal_text_AA": true,
    "large_text_AA": true
  }
}
```

### Counterproposal

Group copies inside the title record and expose the count explicitly.

### Evidence needed before selection

Try a book with one available copy and two checked out copies.

**Check the state** with a newly returned copy. Combine title-level and inventory-level signals coherently.

## Soundless sequence

### Brief and invariant

Design for a instructional product demo. The central gesture must remain understandable with motion disabled.

### Analogy under test

Study the structure of a stop-motion exposure sheet. Identify which relationship could transfer before viewing decorative details. Use the original two studies only for geometric cues.

### Proposed studio_propose call

```json
{
  "board": "atlas",
  "agent": "Concept lead",
  "title": "Soundless sequence",
  "inputs": [
    1,
    2
  ],
  "layout": "Show the rest state, the midpoint and the result as a labelled strip.",
  "rationale": "Using repeated frames makes the change explicit without requiring playback.",
  "risk": "Three frames may omit the exact point where direction changes.",
  "test": "Ask a reviewer to describe the movement from the still strip alone.",
  "surface": "#161719",
  "ink": "#F5F6FA",
  "accent": "#E3B4FA"
}
```

### Independent checks

The accent fields come from the proposal. The body fields come from check_contrast. The tool checks opacity and foreground assumptions through the supplied HEX pairs only.

```json
{
  "accent_contrast": {
    "ratio": 10.3998,
    "normal_text_AA": true,
    "large_text_AA": true
  },
  "body_check": {
    "ratio": 16.6098,
    "normal_text_AA": true,
    "large_text_AA": true
  }
}
```

### Counterproposal

Add the missing transition frame before experimenting with animation speed.

### Evidence needed before selection

Ask a reviewer to describe the movement from the still strip alone.

**Check the gesture** with the still sequence in reverse. Add arrows if the direction remains ambiguous.

## Orbit and root

### Brief and invariant

Design for a Cosmic Culture collection. A visitor must understand the garment before encountering the space theme.

### Analogy under test

Study the structure of a botanical classification card. Identify which relationship could transfer before viewing decorative details. Use the original two studies only for geometric cues.

### Proposed studio_propose call

```json
{
  "board": "atlas",
  "agent": "Concept lead",
  "title": "Orbit and root",
  "inputs": [
    1,
    2
  ],
  "layout": "Show a clean garment first. Place one orbit-like seam detail beside the material description.",
  "rationale": "The round mark becomes a locator for a fabric feature, tying the theme to the product.",
  "risk": "A decorative orbit might imply a feature the garment does not have.",
  "test": "Remove the motif and check whether the material explanation remains complete.",
  "surface": "#11161B",
  "ink": "#EFF3E9",
  "accent": "#B8EE6F"
}
```

### Independent checks

The accent fields come from the proposal. The body fields come from check_contrast. The tool checks opacity and foreground assumptions through the supplied HEX pairs only.

```json
{
  "accent_contrast": {
    "ratio": 13.4244,
    "normal_text_AA": true,
    "large_text_AA": true
  },
  "body_check": {
    "ratio": 16.17,
    "normal_text_AA": true,
    "large_text_AA": true
  }
}
```

### Counterproposal

If the story disappears, rewrite the product copy before restoring any graphic.

### Evidence needed before selection

Remove the motif and check whether the material explanation remains complete.

**Check the garment** in a simple catalogue view. A collection should still feel coherent when the campaign treatment is removed.
