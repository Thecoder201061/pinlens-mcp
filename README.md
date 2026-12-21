# PinLens Compare 3.7

Build a small UI prototype from references you choose. Compare two screens, take the headline style from one and the button colour from another, then review the result on a phone-sized or desktop canvas. PinLens writes a design brief and a standalone HTML preview.

**Already have the ZIP?** Extract the entire folder and follow [Start PinLens](#start-pinlens). **Just want to see an example?** Open [preview.html](examples/Prism/preview.html) in your browser and compare it with [design.md](examples/Prism/design.md).

## Start in one command

With [uv](https://docs.astral.sh/uv/getting-started/installation/) and Git installed, run this in PowerShell, Terminal or a Linux shell.

```sh
uv run --no-config --no-project --python 3.12 --with git+https://github.com/Thecoder201061/pinlens-mcp.git@v3.7.0 python -I -m pinroom
```

Keep the terminal open while you use the canvas. Press Ctrl+C to stop it. For the launch scripts, examples and agent setup, [download the 3.7.0 source ZIP](https://github.com/Thecoder201061/pinlens-mcp/archive/refs/tags/v3.7.0.zip) and extract it first. [Release notes and MCP bundle](https://github.com/Thecoder201061/pinlens-mcp/releases/tag/v3.7.0) · [Older 2.1 guide](https://github.com/Thecoder201061/pinlens-mcp/blob/aab07cfdc54996cf084ca31da1bf9f8d574d9661/README.md)

## Where can I use it?

| Goal | Where to use PinLens | What you need |
|---|---|---|
| Explore a moodboard or prototype | Windows, macOS or Linux | A desktop browser and [uv](https://docs.astral.sh/uv/getting-started/installation/) |
| Compare styles from websites | Desktop Chrome | The optional [Chrome sampler](#capture-a-website) included in this folder |
| Study motion and sound | **Live** in the local canvas | A compatible local file, the built-in demo or a desktop browser that supports tab sharing |
| Work with a coding agent | A local MCP client on the same computer | [Agent setup](#connect-a-coding-agent) for Claude Code, Codex, OpenCode, Qwen Code, Goose and other supported clients |
| Show a client the result | A phone, tablet or computer | Send a reviewed copy of `preview.html` and open it in a browser. No server or PinLens installation is needed to view the export. |

The sample project works without an AI subscription, Pinterest login or API key. The local canvas runs on the computer that launched it. The private localhost URL will not open the same board on another device.

## Start PinLens

1. Install [uv](https://docs.astral.sh/uv/getting-started/installation/) and reopen your terminal. Run `uv --version` to check the installation.
2. Extract the whole ZIP to a folder you can keep. Open the folder that contains `pyproject.toml`. The first launch needs internet access to install dependencies.
3. Use the launcher for your computer.

| System | How to start |
|---|---|
| Windows | Double-click `start.cmd` or run `.\start.cmd` in PowerShell from the extracted folder. |
| macOS or Linux | Open Terminal in the extracted folder and run `sh start.sh`. |

Keep the terminal open. If the browser does not open automatically, copy the complete **Private canvas** URL printed in the terminal into a browser on the same computer. Press **Ctrl+C** in the terminal to stop the server. Launch again to reopen the saved `studio` board.

To create a separate board called `portfolio`, run this command from the project folder on any of the three systems.

```sh
uv run --no-config --no-project --python 3.12 --with . python -I -m pinroom portfolio
```

## Try a first project

1. On an empty board click **Try sample board**. You should see three references called Forma, Tide and Index. Drag the background to pan, scroll to zoom and click **Fit** to bring the cards back into view.
2. Click **Design**. Set the project name to **Fieldwork**, the headline to **A field guide to colour in motion** and the action to **Explore studies**. Put each item on its own line.
3. Open **Compare**. Try Tide’s dark green `#152b26` for **Page background**, Forma’s orange `#fc5228` for **Action colour**, Forma’s Georgia headline and Index’s 240 ms reveal. The two selectors at the top compare evidence. The property menus choose what appears in the prototype.
4. Switch between **Default** and **Proposed**, then check **Phone** and **Desktop**. PinLens lists changes and adjusts text colour if needed. Check the action label, headline wrapping and keyboard focus yourself.
5. In **Proposed**, add a short reason for your choices and click **Approve & build**. Open the minimal preview and click an item to expand it. Use the two download buttons to save copies.

For a simpler draft, skip Compare and use **Design → Generate design.md + preview**. To remove previously approved overrides, open Compare, click **Reset**, review the result and approve it.

### Find the result

| File | What it contains |
|---|---|
| `design.md` | References, decisions, measured values, selected tokens, checks and the next iteration |
| `preview.html` | A self-contained responsive prototype with expandable items |

The default output folder is `%USERPROFILE%\.pinlens\ui\studio` on Windows and `~/.pinlens/ui/studio` on macOS or Linux. A named board replaces the last folder. Rebuilding replaces the generated files. Copy any version you want to preserve first.

## Capture a website

1. In Chrome open `chrome://extensions`, enable **Developer mode**, click **Load unpacked** and select the [pinroom/extension](pinroom/extension) folder.
2. On the PinLens canvas choose **Connect Chrome** and copy the pairing link.
3. Open an ordinary website you have permission to inspect. Click the PinLens extension, review the hostname and sampled styles, select the components you want and paste the pairing link.
4. Add a note such as “Keep the heading scale and skip the background.” Click **Send to canvas**. Return to the board and inspect the new card.

The extension samples computed styles when you click it. A style card illustrates those measurements. Use two captures at different widths to compare the same component. Revoke pairing links under **Connect Chrome**.

## Study a video or audio file

Open **Live → Run 16s local demo** to try the timeline. For your own project, choose **Local file** or **Browser tab**. For YouTube, paste the link, open the video, set the starting second and share that specific browser tab. Enable tab audio in the picker if you want sound measurements. The link provides a citation. Capture requires your browser's sharing prompt.

Select a detected moment or click **Mark now**. Add a design observation and choose **Pin to canvas**. Pin two visual moments to compare them. For audio alone, choose **Keep audio note**. Keep at least one visual reference before building.

- Use **Stop** to release the capture and revoke live access. **Save notes** downloads a separate `study.md` only on request.
- You can load SRT or VTT captions before starting. Check any suggested design values against the actual component. Live does not transcribe speech.
- Tab timestamps are approximate. Restart after seeking. Tab audio and capture depend on browser support. Real YouTube capture still needs verification on desktop Chrome.

## Connect a coding agent

The canvas works independently. To add an agent, close your coding clients and keep the source folder in place. On Windows, run `connect.cmd` to configure detected clients. The following commands work in PowerShell or a terminal from the project folder.

**Preview the settings changes** without writing them.

```sh
uv run --no-config --no-project --python 3.12 --with . python setup_pinlens.py --ui-local --dry-run
```

**Configure one client** by choosing its identifier.

```sh
uv run --no-config --no-project --python 3.12 --with . python setup_pinlens.py --ui-local --client codex
```

| Client | Identifier |
|---|---|
| Codex | `codex` |
| Claude Code or Claude Desktop | `claude` or `claude-desktop` |
| OpenCode, Qwen Code or Goose | `opencode`, `qwen` or `goose` |
| Cursor, VS Code or Gemini CLI | `cursor`, `vscode` or `gemini` |

Repeat `--client` for a subset. Omit `--client codex` to configure all detected profiles. The installer backs up changed existing settings and reports conflicts. Keep backups private. To undo the change remove only the PinLens entry or restore the backup if no other settings have changed.

Restart the agent and open the sample board. Paste this into the agent chat, changing `studio` if you chose a different board.

> Use PinLens ui_agent on board studio to read my kept references and the current revision. Call ui_compare to try a warmer button colour. Explain the source and the contrast change in one board reply. Leave the design unchanged until I approve it.

An agent sees the board when it calls the tools. Live measurements and the current frame require separate access in **Live → Coding agent access**. Start with measurements only. The agent provider may receive shared material and charge for use.

## Common problems

| Symptom | What to check |
|---|---|
| `uv` is missing | Install uv and restart the terminal. Run `uv --version`. |
| Windows reports error 4551 | Application Control blocked a file. Use an approved installation or ask the device administrator to review it. Keep security controls enabled. |
| Blank page or connection refused | Keep the launcher running and open the newest complete private link on the same computer. |
| No sample button | The board already contains cards. Start a fresh named board. |
| Compare has an empty choice | Keep a reference that contains the relevant style. A video palette alone cannot identify a font family. |
| The agent has no `ui_compare` tool | Check the installer output for conflicts or an older server path. Run the local setup from this 3.7 folder and restart your client. |
| Tab audio is missing | Select a single tab and enable its audio. Try a permitted local file if the browser cannot share sound. |

## Storage and privacy

Each board keeps up to six visual references, eight sound notes and 40 recent updates. Live retains up to 32 markers in memory and stores measurements when you pin a moment. Screenshot cards may keep a small JPEG. Review notes and source links before sharing exports. Keep private links and backups out of public posts. See [UI-STUDIO.md](UI-STUDIO.md) for storage paths, the WAV analyser, live access limits and verification commands.

## 35 MCP tools

The seven tools below work with the UI canvas. The older `studio_*` tools use a separate board system. Use the `ui_*` tools for the walkthrough above.

| Tool | Use it for | Output |
|---|---|---|
| `ui_room` | Start a board | Private local link |
| `ui_agent` | Read the board or respond to feedback | Messages, references and revision |
| `ui_capture` | Add a permitted screenshot | Reference ID |
| `ui_edit` | Include, exclude, prioritise or annotate a card | Updated revision |
| `ui_compare` | Simulate choices without saving | Sources, changes and contrast checks |
| `ui_live` | Inspect a shared study | Current measurements and an optional frame |
| `ui_build` | Generate from the agreed brief | Paths to the two output files |
| `search_references` | Public collection search | Image links, credits and source status |
| `build_moodboard` | Search and inspect in one request | Numbered board, palettes and attribution |
| `rank_visual_matches` | One anchor and up to eight candidates | Ranked colour and layout matches |
| `plan_search` | A subject, format and visual style | Seven search angles and Pinterest links |
| `search_pins` | A scoped keyword query | Pin metadata, links and pagination when authorised |
| `get_pin` | A numeric Pin ID | Direct Pin link and available API metadata |
| `inspect_reference` | An image and 2–10 colours | Preview, dimensions, HEX samples and estimated shares |
| `compare_references` | 2–6 images | Numbered contact sheet, palettes and possible duplicates |
| `layout_map` | A grid size from 2 to 6 | Cells ordered by grayscale variation |
| `check_contrast` | Two opaque sRGB HEX values | Contrast ratio and AA text checks |
| `audit_palette` | 2–12 distinct colours | Every pair ranked by contrast |
| `export_tokens` | Surface, ink, accent and on-accent | CSS variables, JSON and text contrast warnings |
| `design_knowledge` | Design query | Ranked principles, checks, limitations and sources |
| `studio_extract` | Reviewed image, observation, transfer and optional regions | Evidence card and measurements |
| `compile_design_system` | Approved direction or revision | Responsive starter, CSS, structured spec |
| `audit_rendered_design` | Approved target and optional local app | Viewport flags, trial comparison and optional previews |
| `studio_post` | Share a task, image, idea or milestone | Persistent card ID |
| `studio_claim` | Take an unclaimed task | Atomic assignment |
| `studio_propose` | Original direction with evidence IDs | Reviewable concept and accent contrast |
| `studio_revision` | Screenshot and optional predecessor | Versioned preview and change bounds |
| `studio_handoff` | Direction or revision ID | Review status and approved implementation data |
| `studio_read` | Board slug and cursor | Incremental event feed |
| `studio_research` | Up to four collection searches | Concurrent reports and attributed previews |
| `studio_directions` | Brief, goal and 2–6 image IDs | Three testable art directions |
| `suggest_regions` | Flat layouts and optional local OCR | Numbered preview, normalized blocks, text and hierarchy hints |
| `extract_design_dna` | Image and optional labelled boxes | Colour shares, tonal zones, alignments, gaps and text proportions |
| `build_design_blueprint` | Extraction and optional HEX overrides | Responsive CSS, contrast checks and proposed design rules |
| `design_skill` | Optional name, section or query | Catalogue, instructions, section index or search results |

## Fifteen design skills

Call `design_skill` with no arguments to discover the installed guides. Retrieve one by its exact folder name. Clients with prompt support can also start with `reference_brief`. Each folder includes a standalone SKILL.md for hosts that load skills directly.

### Load only what the agent needs

Pass one of these JSON objects to `design_skill`. Start with the index to find a specific section.

| Task | Arguments |
|---|---|
| Read the core workflow | `{"name":"design-dna","section":"core"}` |
| List headings, section IDs and line counts | `{"name":"design-dna","section":"index"}` |
| Review a design proposal | `{"name":"studio-director","section":"review-a-design-proposal"}` |
| Check an annotated mobile heading | `{"name":"design-dna","section":"mobile-event-heading"}` |
| Find matching sections across guides | `{"query":"contrast"}` |
| Search within one guide | `{"name":"studio-director","query":"revision"}` |
| Read the full manual | `{"name":"client-presentation"}` |

Search matches all words in one section, ignores case and ranks heading matches first. It returns up to 20 locations and the total count. Use the returned name and section in a separate call. Keep queries within 160 characters. Guides without workshops return the full text for `core`.

For offline examples, run `python -m unittest test_skill_guides` with the project dependencies installed.

### Choose a guide

| Guide | Decision it helps make |
|---|---|
| [Evidence extraction](skills/evidence-extraction/SKILL.md) | What can the pixels support, and what is an interpretation? |
| [Client presentation](skills/client-presentation/SKILL.md) | How do I present one decision and separate customer and engineering material? |
| [Visual debugger](skills/visual-debugger/SKILL.md) | How do I test a layout repair and verify it in the actual application? |
| [Creative reasoning](skills/creative-reasoning/SKILL.md) | How do I develop distinct directions and test the riskiest assumption? |
| [Design compilation](skills/design-compilation/SKILL.md) | How do I turn an approved direction into tokens, responsive CSS and acceptance checks? |
| [Design review](skills/design-review/SKILL.md) | How do I compare revisions and build from a specific approval? |
| [Studio director](skills/studio-director/SKILL.md) | How do clients share work, develop alternatives and review evidence? |
| [Design DNA](skills/design-dna/SKILL.md) | How do I turn measured references into a tested original design? |
| [Visual researcher](skills/visual-researcher/SKILL.md) | How do I search across collections and keep attribution with each choice? |
| [Pinterest references](skills/pinterest-references/SKILL.md) | Which search terms reveal useful evidence for the brief? |
| [Board curation](skills/board-curation/SKILL.md) | Which references add a distinct idea and which are reposts? |
| [Palette engineering](skills/palette-engineering/SKILL.md) | Which sampled colours work together as text, surfaces and controls? |
| [Layout reconstruction](skills/layout-reconstruction/SKILL.md) | How can the reading order survive a different screen or aspect ratio? |
| [Type direction](skills/type-direction/SKILL.md) | Which type proportions work for the actual copy, scripts and fallback fonts? |
| [Product art direction](skills/product-art-direction/SKILL.md) | Which lighting and framing tests preserve material and label details? |

## License

PinLens code and documentation are available under the [MIT License](LICENSE). Third-party reference images, fonts, services and dependencies retain their own terms.
