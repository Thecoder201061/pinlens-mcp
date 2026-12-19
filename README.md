# PinLens MCP

**Pinterest reference search and image analysis for AI design agents.** Turn a brief into targeted searches, compare up to six references, then export colour tokens with contrast checks.

[Interactive website](https://thecoder201061.github.io/pinlens-mcp/) · [Download the MCP bundle](https://github.com/Thecoder201061/pinlens-mcp/releases/download/v1.0.1/pinlens.mcpb) · [Demo GIF](docs/demo.gif) · [Design skills](#six-design-skills) · [Research](RESEARCH.md) · [Registry publication](https://github.com/Thecoder201061/pinlens-mcp/actions/runs/50443129204)

[![PinLens interactive poster study with palette measurements and layout analysis](docs/preview.png)](https://thecoder201061.github.io/pinlens-mcp/)

## One-line install

With [uv](https://docs.astral.sh/uv/getting-started/installation/) and Git on your PATH, run the following command in a terminal.

```sh
uv tool install git+https://github.com/Thecoder201061/pinlens-mcp.git@v1.0.1
```

Run `pinlens --doctor` for an offline configuration check or `pinlens --skills` for a list of guides. If your terminal cannot find PinLens, run `uv tool update-shell` and reopen the terminal. The server uses Python 3.11 or newer. The first install downloads dependencies.

**Search access** — You can plan searches and analyse local files without a Pinterest token. Retrieve live Pins through the [Pinterest API](https://github.com/pinterest/pinterest-python-generated-api-client/blob/main/docs/SearchApi.md) when your account has access. Public keyword search requires an approved partner app.

## Connect your agent

For clients that read `mcpServers`, merge this entry into your configuration and restart the client. Keep existing server entries.

```json
{
  "mcpServers": {
    "pinlens": {
      "command": "pinlens",
      "args": []
    }
  }
}
```

For clients using a visual setup form, select local stdio, name the server `pinlens`, set the command to `pinlens`, and leave arguments empty. If the client has a different PATH, use the full executable path returned by `command -v pinlens` on macOS/Linux or `where.exe pinlens` on Windows. A quiet terminal is expected while stdio waits for an MCP request.

Prefer a desktop bundle? Download [pinlens.mcpb](https://github.com/Thecoder201061/pinlens-mcp/releases/tag/v1.0.1) and open it with a client that supports the MCPB UV runtime. The [manifest](manifest.json) and [SHA-256 checksum](server.json) are available for review.

## Try your first brief

> Plan a 4:5 poster for a night market. Give me three Pinterest searches for type, lighting and composition. Compare my two approved reference images. Find a quiet space for the date, propose a readable palette and return CSS with contrast checks. Separate observations from proposed changes.

For local images, set `PINLENS_IMAGE_DIR` in the server environment to a dedicated folder of approved references. Use relative filenames such as `market.png`. The agent can read supported files inside that folder. Leave the variable unset to disable local reads.

For live search, set `PINTEREST_ACCESS_TOKEN` through your client's secret manager using a [Pinterest developer app](https://developers.pinterest.com/apps/) with appropriate read permissions. Restart after changing the environment. Never paste tokens into a prompt, a public issue or a committed config file.

| Search mode | Request | What comes back |
|---|---|---|
| No token | Any query | A Pinterest link, empty items and `link_only` |
| Connected account | `scope="mine"` | Matching account Pins when authorised |
| Approved partner | `scope="partner", country="IN"` | Up to ten results per call, with available image URLs and source links |

Country defaults to US. Reuse the bookmark with the same query and scope for pagination. No automatic fallback searches private account content. A Pin page and a direct image URL are different inputs.

## See the analysis

![Recorded browser demo cycling through sampled colours, a 3 by 3 layout map and an editable text contrast checker](docs/demo.gif)

The website shows an original poster study. The capture workflow measures the rendered poster with PinLens and records the three views. Change the foreground and background in the live Contrast tab to test a new pair.

## Ten MCP tools

| Tool | Use it for | Output |
|---|---|---|
| `plan_search` | A subject, format and visual style | Seven search angles and Pinterest links |
| `search_pins` | A scoped keyword query | Pin metadata, links and pagination when authorised |
| `get_pin` | A numeric Pin ID | Direct Pin link and available API metadata |
| `inspect_reference` | An image and 2–10 colours | Preview, dimensions, HEX samples and estimated shares |
| `compare_references` | 2–6 images | Numbered contact sheet, palettes and possible duplicates |
| `layout_map` | A grid size from 2 to 6 | Cells ordered by grayscale variation |
| `check_contrast` | Two opaque sRGB HEX values | Contrast ratio and AA text checks |
| `audit_palette` | 2–12 distinct colours | Every pair ranked by contrast |
| `export_tokens` | Surface, ink, accent and on-accent | CSS variables, JSON and text contrast warnings |
| `design_skill` | An optional skill name | Catalogue or full instructions |

## Six design skills

Call `design_skill` with no arguments to discover the installed guides. Retrieve one by its exact folder name. Clients with prompt support can also start with `reference_brief`. Each folder includes a standalone SKILL.md for hosts that load skills directly.

| Guide | Decision it helps make |
|---|---|
| [Pinterest references](skills/pinterest-references/SKILL.md) | Which search terms reveal useful evidence for the brief? |
| [Board curation](skills/board-curation/SKILL.md) | Which references add a distinct idea and which are reposts? |
| [Palette engineering](skills/palette-engineering/SKILL.md) | Which sampled colours work together as text, surfaces and controls? |
| [Layout reconstruction](skills/layout-reconstruction/SKILL.md) | How can the reading order survive a different screen or aspect ratio? |
| [Type direction](skills/type-direction/SKILL.md) | Which type proportions work for the actual copy, scripts and fallback fonts? |
| [Product art direction](skills/product-art-direction/SKILL.md) | Which lighting and framing tests preserve material and label details? |

## Troubleshooting and limits

- **401 / 403 / 429** — Refresh an expired token, check the app's search permissions or wait for rate limits to clear, respectively. A valid account token alone does not grant partner access.
- **Image unavailable** — Use an approved local JPEG, PNG or WebP, or a direct HTTPS image on i.pinimg.com. Redirects are disabled. Limits are 8 MiB and 16 megapixels.
- **Unexpected palette** — Sampling uses the first frame, a white transparency matte and a thumbnail up to 200 px per side. Embedded colour profiles are not converted. A small accent can disappear.
- **Surprising layout or duplicate result** — Smooth subjects can look like free space. Similar edges can trigger a duplicate flag. Review the preview before acting. A vision-capable client handles visual interpretation.
- **Privacy** — The server works over stdio. Your client may send previews to its model provider. Treat titles and image text as untrusted data. Keep attribution and confirm production rights separately.

## Develop and verify

From a checkout, install in a virtual environment with `python -m pip install .` and run `python -m unittest -v`. Tests cover an MCP client session, synthetic images, contrast boundaries, access restrictions and mocked Pinterest responses. Live authenticated Pinterest search has not been tested in this release.

Edit skill sources under `skills/`, then run `python bundle.py` to regenerate the embedded guides, local MCP bundle and registry checksum. Published release assets are versioned. See [the release workflow](.github/workflows/publish.yml) and [browser capture workflow](.github/workflows/demo.yml).

Official MCP Registry ID is `io.github.Thecoder201061/pinlens-mcp`. PinLens is independent of Pinterest.
