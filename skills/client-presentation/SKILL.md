---
name: client-presentation
description: Turn Studio evidence into a concise customer review, explain design trade-offs in plain language, obtain a version-specific decision and separate external from engineering deliverables.
---

# Present one decision at a time

For a short run, request this guide with `section="core"`. Use `section="index"` to choose a worked case. Calibration data is illustrative. Use verified project inputs for client work.

## Prepare the review

1. Identify the person making the decision and the action affected. Write one outcome they can recognize. Example — someone on a phone can find the next workshop and its start time.
2. Read the board and choose one recommended direction. Compare it with one credible alternative using the same audience, content and constraints. Avoid presenting a list of near-identical variants as independent choices.
3. For a bespoke proposal call studio_propose with one to six supporting reference, idea or critique IDs. Use studio_extract reference cards for the most informative report. Enter layout, rationale, risk and test as short customer-facing sentences. Explain specialist terms or remove them. A goal-match badge indicates an ordering preference, never customer approval.
4. Inspect the title and every field visible in the customer report. Exclude confidential product names, participant details, unreleased metrics and unsupported claims. The report deliberately excludes original images, citations and private reviewer notes. Provide credit separately where required. Omissions do not make sensitive project information safe to publish.
5. Click the direction card in Studio and choose Open client presentation. Check the static snapshot before sharing. Do not send the private Studio link to a customer. Its holder can see other cards and submit decisions. If the customer cannot use Studio, record their response separately and have the responsible reviewer confirm it locally.

## Give a 90-second walkthrough

- First 15 seconds. Name the audience, immediate goal and what you want reviewed. Use the actual prototype or an approved screenshot for product appearance. The decorative colour study in the report is illustrative.
- Next 25 seconds. Point to one visible relationship in each of two studies. Name the measurement and why it matters. Example — the title and date begin at the same edge, so a visitor can scan vertically. Describe scanning as a hypothesis until tested.
- Next 20 seconds. Show the palette in roles. Explain which colour is used for reading, which marks an action and why a weak accent should not carry small text. Refer to the actual tested pair. The report's contrast figures describe opaque colours, not the complete page.
- Next 15 seconds. Give one trade-off. For example, the large date reduces available width for venue names. Show the fallback at mobile width and a long name. If that view has not been tested, say so.
- Last 15 seconds. Ask for one decision on the numbered version. Offer approval or a specific change. A useful question is “Should the start time or the workshop name lead on a small screen?” Record the answer without converting silence into approval.

## Before handing over

Check that observations refer to the right study and that layout diagrams match the source orientation. The compiler uses the first cited study with comparable heading and body boxes. If it is the wrong anchor, create a corrected proposal with reordered evidence. When no pair exists, the default cap is a proposal.

Review long text, cropped imagery, contrast and translated copy at least once. Report unverified items clearly. Use the client's own language and preferred units. Avoid synthetic quality scores, claims about conversion rates and statements that a colour creates the same emotion everywhere.

## Record and separate outputs

- Use studio_handoff with the exact target ID. If changes are requested, preserve the old evidence, post a new version, explain the delta and request a new review.
- For approved work, export the ZIP. The customer-facing file is client-review.html. Open and print to PDF if the customer prefers a document. Inspect the print preview for broken sections and suppressed backgrounds. Do not send the whole archive by default.
- Engineers receive design-system.json, components.css, prototype.html, debug.html and the underlying handoff files. The prototype shows a component structure and proposed hierarchy. It does not recreate arbitrary screenshots. Use the approved asset and content inventory to complete production work.
- Record which version, review ID and date were sent. Withdrawal prevents new exports. Earlier copies remain accessible to their holders. Review before sharing and use the existing approved delivery channel.

## Tool contracts

Read the live MCP schema for the installed version before sending arguments. These fields describe PinLens 2.1.0.

### studio_read

| Argument | Accepted shape | Required or default |
|---|---|---|
| `board` | string | required |
| `after` | integer | `0` |

The board is internal. Read cards, more and cursor to locate the latest review. Do not export a whole activity stream.

### studio_handoff

| Argument | Accepted shape | Required or default |
|---|---|---|
| `board` | string | required |
| `target` | integer | required |

Use review.status and review.id to verify an exact target. The approved response includes copy-adjacent notes, sources and CSS that may be internal.

## Calibration workshop

Use this rehearsal library when preparing an actual review. The roles, quotations and outcomes are fictional. The first object is the visible copy model for studio_propose. Supply it as the copy field along with the proposal, never as a separate tool call. The next object is a private facilitator worksheet. Do not send that worksheet to the client.

### Establish the review boundary

- An approval of composition is not approval of final text. Name the scope in the invitation.
- If imagery is unavailable, show an outlined placeholder and identify the crop question. A decorative graphic in the starter is never proof that the final product image fits.
- If the reviewer is unavailable, send an authorized static snapshot only through the requested channel. Do not publish the localhost link. Leave the decision pending.
- Read each number aloud once before using it. Translate 0.08 into eight percent of the frame, and say whether it was annotated or measured. Remove numbers that cannot change a decision.
- Place alternatives side by side at the same scale. Keep screen brightness, content and framing comparable. Label experiments clearly.
- Describe the actual evidence. If a rule is a hypothesis, use “we expect” and “we will check”. If a finding comes from a user test, state who participated, what task they attempted and what was observed without revealing personal data.

### Status routing in Python

```python
def review_action(snapshot, expected_target):
    if snapshot.get("target") != expected_target:
        return "Check the board and target ID"
    review = snapshot.get("review", {})
    status = review.get("status")
    if status == "approved" and review.get("id") and "tokens" in snapshot:
        return "Prepare a versioned handoff"
    if status == "changes_requested":
        return "Record the change and create a new target"
    if status == "withdrawn":
        return "Retire this handoff"
    return "Wait for a verified decision"

assert review_action({"target":3,"review":{"status":"pending"}},3).startswith("Wait")
```

### Answer an objection without guessing

Repeat the issue in functional terms. Point to the cue you think causes it. Name another plausible cause. Prepare a small comparison that can separate them. Record the decision with its exact target. Keep a reviewer’s own comments private unless they explicitly belong in the next visible explanation.

## On a small screen

### Decision

Which workshop should visitors see first?

### Visible copy for a prototype

```json
{
  "headline": "Meet the makers",
  "summary": "Independent print workshops in Bengaluru.",
  "action": "See the first session",
  "section": "10 am · Print room",
  "detail": "Bring a sketchbook. Paper and ink are provided."
}
```

### Customer walkthrough

**What we noticed.** The current cover puts a decorative print above the time.

**Proposed change.** Lead with the time and move the print beside the title on wide screens.

**Trade-off.** The identity may feel quiet on a poster.

### Private rehearsal worksheet

```json
{
  "review_question": "Should the first screen lead with the event time or the festival image?",
  "reported_objection_example": "It feels too plain.",
  "comparison": "Compare a small print mark beside the time with a full background behind it.",
  "verification": "At 320 pixels show the complete date, venue and next action without sideways scrolling."
}
```

### Record the outcome

| Field | Value to confirm |
|---|---|
| Target and revision | Copy the exact card ID visible during this comparison |
| Decision owner | Record the authorized reviewer in the internal log |
| Confirmed outcome | Leave pending until the decision is recorded |
| Artifact to retain | Matching mobile captures showing the first complete session |

## A luxury catalogue

### Decision

How much product detail is enough.

### Visible copy for a prototype

```json
{
  "headline": "Woven in silk",
  "summary": "A closer look at the border and drape.",
  "action": "Explore the weave",
  "section": "Border detail",
  "detail": "The close-up shows the woven edge. See the full length for scale."
}
```

### Customer walkthrough

**What we noticed.** The close crop shows thread texture but hides the overall drape.

**Proposed change.** Keep one whole-garment view and put texture in a second panel.

**Trade-off.** The detail panel may look like a second colour variant.

### Private rehearsal worksheet

```json
{
  "review_question": "Should the first view explain silhouette or finish?",
  "reported_objection_example": "The fabric looks darker than the sample.",
  "comparison": "Compare the same photograph with and without the overlay before changing the brand palette.",
  "verification": "Check against a controlled product image. Reserve colour fidelity claims until the material is verified."
}
```

### Record the outcome

| Field | Value to confirm |
|---|---|
| Target and revision | Copy the exact card ID visible during this comparison |
| Decision owner | Record the authorized reviewer in the internal log |
| Confirmed outcome | Leave pending until the decision is recorded |
| Artifact to retain | Neutral sample beside the proposed campaign crop |

## A multilingual event

### Decision

How equal language prominence will be judged.

### Visible copy for a prototype

```json
{
  "headline": "ಕಲಾ ಪ್ರದರ್ಶನ",
  "summary": "An exhibition of local printmaking.",
  "action": "View visiting hours",
  "section": "ಶನಿವಾರ · Saturday",
  "detail": "Doors open at ten in the morning."
}
```

### Customer walkthrough

**What we noticed.** An English-only mockup does not reveal the tallest Kannada marks.

**Proposed change.** Give each language enough room and compare optical size with native readers.

**Trade-off.** One language may appear secondary when the lines wrap.

### Private rehearsal worksheet

```json
{
  "review_question": "Do both names need equal first-read prominence?",
  "reported_objection_example": "Make both exactly the same pixel size.",
  "comparison": "Compare equal CSS size with similar visible height, using the final fonts.",
  "verification": "Check the longest heading, marks and fallback in a real browser. Record language review separately."
}
```

### Record the outcome

| Field | Value to confirm |
|---|---|
| Target and revision | Copy the exact card ID visible during this comparison |
| Decision owner | Record the authorized reviewer in the internal log |
| Confirmed outcome | Leave pending until the decision is recorded |
| Artifact to retain | Approved bilingual specimen and fallback screenshot |

## A brand colour conflict

### Decision

Where to retain the required accent.

### Visible copy for a prototype

```json
{
  "headline": "Field equipment",
  "summary": "Choose the right size before ordering.",
  "action": "See fit information",
  "section": "Fit guide",
  "detail": "Measure the garment flat and compare the listed dimensions."
}
```

### Customer walkthrough

**What we noticed.** The brand yellow is difficult to read on white at label size.

**Proposed change.** Use yellow as the button background and put the label in dark ink.

**Trade-off.** A neighbouring yellow badge could compete with the button.

### Private rehearsal worksheet

```json
{
  "review_question": "Is preserving the exact yellow more important than using it for every label?",
  "reported_objection_example": "The brand guide says all buttons are yellow.",
  "comparison": "Keep the yellow button. Change only its foreground and show the measured contrast.",
  "verification": "Test button, hover and focus on every actual background."
}
```

### Record the outcome

| Field | Value to confirm |
|---|---|
| Target and revision | Copy the exact card ID visible during this comparison |
| Decision owner | Record the authorized reviewer in the internal log |
| Confirmed outcome | Leave pending until the decision is recorded |
| Artifact to retain | Foreground and background values for each button state |

## A home page with missing assets

### Decision

What can be approved without the final photograph.

### Visible copy for a prototype

```json
{
  "headline": "Objects for daily use",
  "summary": "A preview of the upcoming collection.",
  "action": "Review dimensions",
  "section": "Size and scale",
  "detail": "Measurements will be confirmed after the sample arrives."
}
```

### Customer walkthrough

**What we noticed.** The supplied sketch shows placement but does not establish texture or light.

**Proposed change.** Approve grouping and the image frame separately from final photography.

**Trade-off.** A taller final object may be clipped.

### Private rehearsal worksheet

```json
{
  "review_question": "Can we approve structure while leaving image treatment open?",
  "reported_objection_example": "The placeholder looks cheap.",
  "comparison": "Show a neutral silhouette and a labelled box side by side, never a fake production photograph.",
  "verification": "Repeat the crop check when the actual asset arrives."
}
```

### Record the outcome

| Field | Value to confirm |
|---|---|
| Target and revision | Copy the exact card ID visible during this comparison |
| Decision owner | Record the authorized reviewer in the internal log |
| Confirmed outcome | Leave pending until the decision is recorded |
| Artifact to retain | Layout-only approval and a list of outstanding assets |

## A checkout review

### Decision

Whether the action describes the correct step.

### Visible copy for a prototype

```json
{
  "headline": "Review your order",
  "summary": "Confirm the quantity and delivery details.",
  "action": "Read the summary",
  "section": "Order summary",
  "detail": "This demonstration does not submit a payment."
}
```

### Customer walkthrough

**What we noticed.** The draft label could imply that payment happens immediately.

**Proposed change.** Use an explicit review label until the final confirmation step.

**Trade-off.** A customer may expect an actual checkout from this prototype.

### Private rehearsal worksheet

```json
{
  "review_question": "Does the label accurately describe the destination?",
  "reported_objection_example": "Can you make the button complete the purchase now?",
  "comparison": "Show the static anchor and explain which backend integration is still outside this design review.",
  "verification": "Verify the destination and the disabled state in a test environment before claiming implementation."
}
```

### Record the outcome

| Field | Value to confirm |
|---|---|
| Target and revision | Copy the exact card ID visible during this comparison |
| Decision owner | Record the authorized reviewer in the internal log |
| Confirmed outcome | Leave pending until the decision is recorded |
| Artifact to retain | Recorded link destination and test checkout status |

## A dashboard with dense data

### Decision

Which summary deserves the first read.

### Visible copy for a prototype

```json
{
  "headline": "Weekly activity",
  "summary": "Compare the current week with the previous one.",
  "action": "Read the breakdown",
  "section": "By team",
  "detail": "Use the date selector in the full application to change the period."
}
```

### Customer walkthrough

**What we noticed.** Several values have identical size and emphasis.

**Proposed change.** Lead with the change that triggers a decision, keeping the comparison visible.

**Trade-off.** A single large metric can hide the relevant denominator.

### Private rehearsal worksheet

```json
{
  "review_question": "Which value changes what you would do next?",
  "reported_objection_example": "Make every metric larger.",
  "comparison": "Compare a single emphasized value with the current grid at the same screen size.",
  "verification": "Ask a representative user to locate the change and explain the comparison period."
}
```

### Record the outcome

| Field | Value to confirm |
|---|---|
| Target and revision | Copy the exact card ID visible during this comparison |
| Decision owner | Record the authorized reviewer in the internal log |
| Confirmed outcome | Leave pending until the decision is recorded |
| Artifact to retain | Comparison with the period and denominator visible |

## A motion-heavy concept

### Decision

How to retain meaning without animation.

### Visible copy for a prototype

```json
{
  "headline": "Inside the mechanism",
  "summary": "Follow the hinge from closed to open.",
  "action": "Read the steps",
  "section": "Three positions",
  "detail": "Fold, pause and unfold. Labels remain visible without motion."
}
```

### Customer walkthrough

**What we noticed.** A still board shows the starting and ending poses only.

**Proposed change.** Use labelled stages and optional motion between them.

**Trade-off.** The movement can obscure the hinge rather than explain it.

### Private rehearsal worksheet

```json
{
  "review_question": "Which change must remain understandable when animation is disabled?",
  "reported_objection_example": "The motion feels too slow.",
  "comparison": "Test a shorter transition and a static sequence while keeping the explanatory labels identical.",
  "verification": "Review reduced motion, keyboard access and the final resting state. Do not approve timing from a screenshot."
}
```

### Record the outcome

| Field | Value to confirm |
|---|---|
| Target and revision | Copy the exact card ID visible during this comparison |
| Decision owner | Record the authorized reviewer in the internal log |
| Confirmed outcome | Leave pending until the decision is recorded |
| Artifact to retain | Still sequence and reduced-motion test record |

## Conflicting reviewers

### Decision

Who resolves a conflict between identity and speed.

### Visible copy for a prototype

```json
{
  "headline": "Find a class",
  "summary": "Compare session times and available spaces.",
  "action": "Browse sessions",
  "section": "This Saturday",
  "detail": "The full programme lists each room next to its class."
}
```

### Customer walkthrough

**What we noticed.** The event team wants a campaign image while the booking team wants the timetable first.

**Proposed change.** Present two versions with the same title and actual number of sessions.

**Trade-off.** A compromise may put both tasks below the fold.

### Private rehearsal worksheet

```json
{
  "review_question": "Which outcome has priority for first-time mobile visitors?",
  "reported_objection_example": "Both should be equally prominent.",
  "comparison": "Use the same viewport and compare the first useful action in each version.",
  "verification": "Document the person responsible for the decision. Keep both alternatives pending until a choice is recorded."
}
```

### Record the outcome

| Field | Value to confirm |
|---|---|
| Target and revision | Copy the exact card ID visible during this comparison |
| Decision owner | Record the authorized reviewer in the internal log |
| Confirmed outcome | Leave pending until the decision is recorded |
| Artifact to retain | Two same-content alternatives and the selected priority |

## A revision after approval

### Decision

What changed since the approved version.

### Visible copy for a prototype

```json
{
  "headline": "A new date for the workshop",
  "summary": "Review the revised start time before travelling.",
  "action": "See the updated time",
  "section": "11 am · Main studio",
  "detail": "The earlier mockup showed 10 am."
}
```

### Customer walkthrough

**What we noticed.** The headline layout is unchanged but the start time moved.

**Proposed change.** Request approval for the exact revised card and preserve the original decision.

**Trade-off.** An older PDF can still circulate after a withdrawal.

### Private rehearsal worksheet

```json
{
  "review_question": "Can the previous revision be retired and this time be confirmed?",
  "reported_objection_example": "We already approved this.",
  "comparison": "Show the two dates side by side with the corresponding card IDs.",
  "verification": "Check the new review ID and date across every destination before sending the revision."
}
```

### Record the outcome

| Field | Value to confirm |
|---|---|
| Target and revision | Copy the exact card ID visible during this comparison |
| Decision owner | Record the authorized reviewer in the internal log |
| Confirmed outcome | Leave pending until the decision is recorded |
| Artifact to retain | Old and new target numbers plus the corrected time |

## A print handoff

### Decision

Which reproduction properties can be approved on screen.

### Visible copy for a prototype

```json
{
  "headline": "Field journal",
  "summary": "An illustrated guide to neighbourhood trees.",
  "action": "Inspect the specimen",
  "section": "Leaf shapes",
  "detail": "The final cover will be tested on uncoated stock."
}
```

### Customer walkthrough

**What we noticed.** The screen proof shows relative colour placement and hierarchy.

**Proposed change.** Separate design approval from physical print approval.

**Trade-off.** Absorbent paper may mute dark detail.

### Private rehearsal worksheet

```json
{
  "review_question": "May we approve the layout while reserving colour for the physical proof?",
  "reported_objection_example": "The colour looked brighter on my phone.",
  "comparison": "Compare the same file on the target proof under agreed lighting before choosing an adjustment.",
  "verification": "Record stock, trim, proof date and printer feedback. Keep unverified press settings out of the handoff."
}
```

### Record the outcome

| Field | Value to confirm |
|---|---|
| Target and revision | Copy the exact card ID visible during this comparison |
| Decision owner | Record the authorized reviewer in the internal log |
| Confirmed outcome | Leave pending until the decision is recorded |
| Artifact to retain | Printer proof reference and separate screen approval |

## Privacy-sensitive review

### Decision

Which information may leave the internal board.

### Visible copy for a prototype

```json
{
  "headline": "Service directory",
  "summary": "Find public contact information by category.",
  "action": "Explore services",
  "section": "Opening times",
  "detail": "All names and contact details in this mockup are fictional."
}
```

### Customer walkthrough

**What we noticed.** The reference contains a real person's contact information.

**Proposed change.** Use anonymized sample records and a sanitized static presentation.

**Trade-off.** The public narrative could accidentally repeat private identifiers.

### Private rehearsal worksheet

```json
{
  "review_question": "Does the reviewed copy contain anything outside the agreed public scope?",
  "reported_objection_example": "Can I forward the entire archive to a partner?",
  "comparison": "Separate the static presentation from the source ledger and confirm the authorized audience.",
  "verification": "Search visible text, document title, links and exported files for sensitive values. Do not send internal materials by default."
}
```

### Record the outcome

| Field | Value to confirm |
|---|---|
| Target and revision | Copy the exact card ID visible during this comparison |
| Decision owner | Record the authorized reviewer in the internal log |
| Confirmed outcome | Leave pending until the decision is recorded |
| Artifact to retain | Sanitized snapshot and authorized recipient list |

## Privacy pass on a real export

The standalone customer file includes direction title, design rationale, visible copy, risk, validation plan, sampled colours and marked geometry where available. It excludes the reviewer note, agent name, raw screenshot and private image path as separate fields. Text you typed into a visible field can still reveal private information.

Use this check as a reminder to inspect the actual page. It cannot guarantee absence of sensitive information.

```python
from html import unescape
from zipfile import ZipFile

def check_client_file(path, private_markers):
    with ZipFile(path) as z:
        body = unescape(z.read("client-review.html").decode()).casefold()
    return [n for n,marker in enumerate(private_markers,1)
            if marker.strip() and marker.casefold() in body]
```

Keep markers local. Report only the field to correct. Review the browser title, printed header and footer, translated strings, project identifiers, sample email addresses and image credits separately. Regenerate after editing the source. Do not deliver a link containing the Studio access token.

## After the review

Record the exact target ID, the review ID, customer-visible change and unresolved production evidence. Separate a statement of preference from a statement of task performance. When a customer selects route A but requests the typography of B, create a new proposal and retest the combined hierarchy. The hybrid has not yet been approved.

If a static copy was sent and later superseded, mark its status in the internal distribution record. The software cannot withdraw files that have left the workspace. When asked to prepare a revised delivery, identify the replacement and the changed decision without disclosing private reviewer notes.
