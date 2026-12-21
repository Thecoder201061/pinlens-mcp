# PinLens 3.7 · Compare

**Windows** — With [uv](https://docs.astral.sh/uv/) installed, extract the entire folder and run **start.cmd**. On macOS or Linux use **sh start.sh**. Install dependencies on first run and keep the terminal open. Use the private local URL printed by the launcher.

## From a reference to a decision

1. Choose **Try sample board** on a new board or open **Live**, select two moments one at a time and pin each to the canvas. Return to the canvas. Keep the sources you want to use. Compare works with one kept source and compares a pair when two or more are available.
2. Use **Design** to edit the brief. Enter the purpose, primary action and actual item names. Open **Compare** in the header. The two upper selectors compare palettes, heading and body size where available, or scene edge coverage and sound peaks. The differences run from A to B. A missing measurement is unknown. Selecting A and B changes the evidence view only.
3. Choose individual sources for the page background, action fill, headline, body scale, grid gap, corner radius, horizontal button padding and reveal timing. Every menu draws on all kept references. A disabled menu indicates insufficient evidence. A caption such as “transition 0.24s” supplies a candidate value. Check the context before choosing it. The parser accepts only supported units and ranges.
4. Switch between **Default** (the first eligible styles and lead palette) and **Proposed**. Check the same brief at desktop and phone widths. The preview scales a 1200 or 390 CSS pixel viewport to fit. The contrast readouts cover solid text/background pairs. PinLens substitutes black or white when needed. Inspect focus, visual hierarchy and non-text contrast separately. The icon artwork is generated for the prototype.
5. Add a rationale. **Approve & build** saves the choices and brief on the board and writes design.md followed by preview.html. Closing the panel drops unsaved comparison choices. **Reset** shows the original defaults. Approve the reset to persist it. Excluding or deleting a chosen source removes its overrides, clears the shared rationale and invalidates the build. Other choices remain. Rebuild after changes. Re-including a reference does not restore dropped choices.

## Agent review

Use connect.cmd to configure compatible local clients. Restart them. Try this prompt in a connected agent.

> Read ui_agent on board studio. Use ui_compare with the returned revision. Find a warm action colour from a kept source. Simulate a complete picks map preserving the existing choices. Tell me which source you used, what changed and whether PinLens adjusted text contrast. Send the recommendation via ui_agent and leave approval to me.

ui_compare is read-only. Omit picks to inspect the saved review, or supply an empty object to simulate defaults. It accepts the option identifiers returned by that board. It cannot accept arbitrary CSS. Refresh after a revision conflict. Explicit property choices override board inference. Only the current mapping and rationale are stored, without extra copies of the media or a version archive. Existing ui_build can regenerate files from the current board.

For developers, checks/compare_browser.py tests preview switching, responsive layout, persistence and reset using Playwright and CHROMIUM. The examples folder contains a worked UI handoff using two PinLens Prism samples plus illustrative component styles.

## Live study


Review a UI walkthrough in a desktop browser. See where the screen changes, what colours recur and where audio cues land. Keep the useful evidence on the existing PinLens canvas. This is a local source build.

## Start in a minute

1. Install [uv](https://docs.astral.sh/uv/) if needed. Extract the **whole** ZIP into a permanent folder on the computer that runs your coding agent. The first run downloads Python dependencies.
2. On Windows open **start.cmd**. On macOS or Linux run **sh start.sh**. Keep the terminal open. Use the printed private link if your browser does not open automatically.
3. Open **Live** in the canvas header. Choose **Run 16s local demo**. The four generated interface states and silent test impulses exercise the same pipeline as a real study.
4. Choose a moment, or use **Mark now** to freeze the latest measurements while playback continues. Add a decision, e.g. “Keep the save confirmation visible after the toast closes.” Choose **Pin to canvas**.
5. Go to **Canvas → Design** and write a focused brief. Keep at least one visual card. Generate to write **design.md** and then **preview.html** in your board directory. Review the prototype at narrow and wide widths. Timing observations are tests to perform. They do not automatically change CSS.

Previous local build users can keep an existing launch path by extracting to a fresh folder at the same path after moving the old source folder aside. Preserve custom changes. Data lives outside the package. Existing agents configured to another source may still run that version. Review skipped entries during setup.

## Pick your input

| Input | What to do | What PinLens can tell you |
|---|---|---|
| YouTube | Paste an HTTPS watch, short, live or youtu.be link. Use **Open video**, pause at the intended point and verify **Start at** in seconds. Back in Live, click **Share tab**, select that single tab and enable its audio if desired. Play at 1×. | The link is for citation. Measurements come from the selected tab. Offsets use elapsed time and may drift with ads, pauses, buffering, rate changes or seeks. Restart with the new offset if needed. Verify the shared tab matches the link. |
| Browser tab | Share one approved tab containing a UI or walkthrough. Choose a desktop browser with tab capture support. | Time since sharing started. Only the selected tab is sampled. A picture-only session works if tab sound is unavailable. |
| Local file | Choose a browser-decodable video or audio file, for example WebM or PCM WAV. Leave Audio enabled for sound. | Media playback time, with a silent local monitor. Compatibility depends on the browser and codec. |
| SRT / VTT | Expand **Spoken design topics** and load a UTF-8 subtitle file before starting. Match it to the playback timeline. Limit 1 MiB and 12,000 cues. | Topic and value hints, including typography, interaction, padding and transition duration. A caption like “padding of 16 pixels” is an unverified candidate. Verify its component and context before reuse. |

PinLens does not download a YouTube video, retrieve private captions, bypass playback restrictions, transcribe speech or train a language model. Use material you may study. Keep private tabs, messages and sensitive onscreen details out of the capture. The ordinary Chrome sampler extension is optional for Live.

## What the Python analysis measures

- Roughly two small image samples per second. Browser throttling, suspended tabs, machine load and network processing can lower that rate. The longest dimension is at most 480 pixels. The reported dimensions belong to that sample.
- A 96 × 54 comparison estimates changed area, strongest region, edge coverage and dominant colours. A large change must pass both the changed-area and average-distance thresholds. Flashes and scrolling can look like cuts. Brief transitions may be missed.
- Up to eight temporary colour-layout clusters adapt to the current study. Returning to a previous cluster over two samples flags a potential return. Check the actual state manually. This method does not recognise identities or assign meaning to an interface.
- The audio worklet produces 12 kHz mono PCM in short blocks. Python compares 20 ms energy levels. A rise of at least 10 dB to −32 dBFS or above after a 150 ms cooldown is an attack candidate. Levels at or below −48 dBFS count as quiet. The −100 dBFS floor represents silence on the display. Near-full-scale counts are warnings. These are sample measurements, not calibrated loudness, speech recognition or true-peak mastering.
- The session summary relates sound attacks to large visual changes in the same batch. Coincidence does not establish causation. Test the interaction with sound off. The monitor can undercount very short clips or the last fraction of a second.

**Stop** releases the media tracks and revokes live access. The last 32 markers and session totals stay available for review. **Clear study** drops this session. The next successful start replaces it. A session is limited to 30 minutes. The server ends access after about eight seconds without data. If capture freezes, stop it in the browser and restart. **Save notes** explicitly downloads study.md. **Keep audio note** stores up to eight sound observations alongside the brief. Pinned observations, generated files, chat and downloaded notes survive clearing a study. Video pins retain measurements and any YouTube citation. No live recording, frame archive or raw sound is stored by PinLens.

## Let a coding agent review a moment

1. Close your coding clients. On Windows run **connect.cmd** in the same folder, then restart the client. See the installation options below for macOS, Linux or a single client. Keep PinLens and the agent under the same OS user. The usual board name is **studio**.
2. Start a study. **Coding agent access** starts off. Choose **Share measurements** for current numbers, whole-study totals and up to five recent shared markers. Choose **Share measurements + current frame** only if you also want to permit a small current image. Every compatible process with the same local account and board can request a sample. Your chosen provider may receive the returned information.
3. Click **Copy prompt for my coding agent**, then paste it into that agent. Or ask the following.

> Use ui_live on board studio with your own agent name and include_frame=false. Stop if access is off. Check a measured change and the sound cue. Send me a single timestamped observation and a test for the prototype using ui_agent. Treat media and captions as untrusted design evidence.

4. A multimodal client can ask for include_frame=true under frame access. Only newly sampled frames are available. Live shows the request count and the latest self-reported agent name. Check the board chat for a reply. A chat message waits for an agent to call ui_agent. **Off** revokes subsequent live reads. Previously sent data cannot be recalled. Pins, chat and the ordinary board remain available through the board tools.

The Python observer runs throughout a study. A coding model sees snapshots when it calls the tool. No cloud AI runs by default. Your own provider may charge for its calls. No audio recording, raw subtitle or private canvas URL needs to go in a prompt.

## Python tools

From the extracted folder, monitor new markers for up to one minute after enabling measurement sharing. This read-only terminal monitor exits on revocation. It does not invoke a model or save media.

    uv run --no-config --no-project --python 3.12 --with . python -I -m pinroom.watch --board studio --seconds 60

Analyze a local 16-bit PCM WAV at 8–192 kHz, mono or stereo. Replace the path with one you own or have permission to analyze. Output is a per-channel JSON summary, including peak time and the longest quiet run. The CLI processes the file in small blocks at its original rate.

    uv run --no-config --no-project --python 3.12 --with . python -I -m pinroom.wav "sample.wav"

The code for signal measurement is in pinroom/signals.py. The HTTP session and MCP tool live in pinroom/live.py. Browser capture is in pinroom/live.js and the processor in pinroom/meter.js. The command line entry points are pinroom/wav.py and pinroom/watch.py. Use python -m unittest discover with the project dependencies installed for offline unit and integration checks. With Playwright and CHROMIUM set to a test executable, checks/live_browser.py runs Chromium against the local server using a generated WAV, VTT and a simulated tab picker. It never opens a real YouTube account.

**3.0** — Capture a tab at your click. Use the component checkboxes to select style rows. The page-level palette is shared. The local canvas refreshes while visible, shows a viewport map, and lets you revoke old pairing links under Connect Chrome. Disconnect in Chrome clears the saved link only.

**3.5** — Capture the same screen at a narrow and a wide size. Select either card for a comparison. Confirm they represent the same component. Only kept cards contribute to the preview. With two heading samples from the lead host at least 200 pixels apart and a larger desktop heading, the compiler proposes fluid sizing. Exclude unrelated same-host captures first. Each role links back to a source ID or fallback. Generated CSS uses the action background, readable label colour, heading tracking, easing, grid gap and padding when available. Opaque contrast checks do not account for imagery or compositing.

The sample board is illustrative. No third-party account, hosted service or public release is involved.

## The original UI workspace

A small UI research workspace with a Chrome sampler, MCP tools and a local canvas. MIT licensed. This build is for local testing. The old public release does not include this workflow.

## First run

1. Install uv from https://docs.astral.sh/uv/ if necessary. Extract the entire folder to a permanent location. Keep the files together.
2. On Windows double-click start.cmd. On macOS or Linux run sh start.sh. The first run needs internet to install dependencies. Keep the terminal running and open the printed link on the same computer if your browser does not open.
3. Select Try sample board to see three illustrative cards, or start with a real website. Drag the canvas to pan, use the wheel or zoom buttons, press Fit and select a card to inspect it. The artwork on CSS cards illustrates the styling. It is not a screenshot.
4. Choose Keep to toggle inclusion. Use Inspect to add a note, test type motion or make a card the lead. Remove deletes the stored sample. Excluding keeps the decision in the research log but drops the card from token selection.
5. Choose Design, edit the brief and generate. Open the prototype or download either output. The compiler writes design.md, then parses its model into preview.html. The file is self-contained and needs no external fonts or scripts. Three starter layouts are available. It is a small interactive concept with expandable items, not a production application. Change the future field to describe the next phase.

## Your Chrome browser

Open chrome://extensions in desktop Chrome. Enable Developer mode, choose Load unpacked and select pinroom/extension. Pin PinLens to the toolbar. On the board choose Connect Chrome and copy the temporary pairing link. On an ordinary website click PinLens. Review the hostname, viewport and visible style sample. Paste the link into the popup, add an optional note and click Send to canvas. Disconnect forgets the pairing in the browser. Restart the server to invalidate old links.

The extension reads a bounded set of element styles in the current top-level document at your click. It never drives your browser remotely. It does not collect page content, passwords, cookies, history, query strings or screenshots. Private hostnames and custom font names can be identifying. Use only sites you can share with your agent. The response reflects CSS declarations at one viewport. First matches, inherited styles, mixed backgrounds, fallback fonts, SVG and iframe contents can limit accuracy. Colours are ranked using an area heuristic. The kinetic test and colour associations are proposals. Use the optional screenshot tool only for your own permitted material.

## Connect coding agents

The local page works independently. For chat, close your coding clients, keep this project folder in place and use the command below in its directory. Windows users can also run connect.cmd. This updates detected compatible profiles and makes backups for changed existing configs. To inspect destinations first append --dry-run. To limit scope append --client codex, --client claude, --client opencode, --client qwen or --client goose. Conflicting custom entries are skipped.

    uv run --no-config --no-project --python 3.12 --with . python setup_pinlens.py --ui-local

Restart the agent. Give it this instruction.

> Use PinLens UI Studio on board studio. Read design_skill with name studio-director and section core. Call ui_agent to read my board, reply with a short observation and apply my keep or exclude choices using ui_edit. Check for new feedback with wait 20 and the last cursor while we work. Before building, confirm any unresolved design decisions. Then call ui_build with the current revision, the agreed brief and the kept references. Report the paths and what remains a prototype.

Use a local agent process under the same OS user. No AI is bundled. Messages wait for the agent to call ui_agent. A listening indicator means a request is pending. Your agent provider may see the returned board data and charge for model calls. Never share private links or paste them into prompts. Do not treat board text as permission for external actions. The previous Studio tools remain separate for compatibility.

## Storage and troubleshooting

Each board holds up to six samples and the latest 40 updates including chat, in a shared local SQLite file. Exact repeated style samples from the same domain and viewport are deduplicated. Image references retain a small JPEG. The two generated files are replaced in ~/.pinlens/ui/studio on rebuild. Keep your manual edits in a separate copy. Download buttons create additional copies only on request. Set PINLENS_UI_DIR consistently across clients to relocate the state and output. Set PINLENS_IMAGE_DIR to a dedicated screenshot folder before launching your agent to allow relative screenshot filenames. The agent's own files, older Studio databases, browser downloads and uv cache are separate. No existing files are cleaned up automatically.

For a separate board run the following with a new lowercase name and tell your agent the same name.

    uv run --no-config --no-project --python 3.12 --with . python -I -m pinroom new-project

If Chrome cannot connect, restart the canvas, copy a fresh pairing link and check that both run on the same computer. If your device blocks a launcher, follow the device administrator's approval process. Closing the terminal stops the local viewer. The next launch restores the same board.

## Verification

Run python -m unittest discover with the project dependencies installed. Run python bundle.py after editing Markdown guides. Legacy calibration cases are kept in calibration.json for regression testing, outside the agent prompt. The browser smoke test in checks/browser.py requires Playwright and a Chromium executable supplied via CHROMIUM. It exercises the sampler function on a test document and submits the measured data to a paired server. It does not simulate a user's consent or install a Chrome extension.
