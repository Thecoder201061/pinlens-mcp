---
name: client-presentation
description: Turn Studio evidence into a concise customer review, explain design trade-offs in plain language, obtain a version-specific decision and separate external from engineering deliverables.
---

# Present one decision at a time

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
