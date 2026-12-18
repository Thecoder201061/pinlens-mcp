# PinLens MCP

Give your design agent a Pinterest search plan, real image previews and measurable colour data.

> Find references for a 4:5 running shoe poster. Use one reference for the grid, one for type and one for lighting. Show me which colours you sampled, test the headline contrast, then propose an original layout.

[Design research](RESEARCH.md) · [Agent Skill](skills/pinterest-references/SKILL.md) · [Pinterest search API](https://github.com/pinterest/pinterest-python-generated-api-client/blob/main/docs/SearchApi.md)

## What works

| Tool | Input example | Result |
|---|---|---|
| `plan_search` | subject “running shoe”, format “poster”, style “Swiss”, adjacent “motorsport” | Seven queries and clickable Pinterest searches, offline |
| `search_pins` | query “Swiss poster grid”, scope “partner”, country “IN” | Pin links, available metadata, image URLs and pagination with authorised API access |
| `inspect_reference` | source “poster.png”, colors 5 | JPEG preview for vision clients, dimensions, HEX colours and estimated pixel shares |
| `check_contrast` | foreground “#FFFFFF”, background “#000000” | 21:1, passes normal and large web text AA thresholds |

**Search access matters.** Without a token, search returns a link and an empty list with status `link_only`. Open the link or use your agent’s own web search for indexed public Pins. The server does not scrape Pinterest. A standard account token only searches the connected account’s Pins with `scope="mine"` and appropriate permissions. Pinterest restricts general keyword search (`partner`) to approved apps. There is no automatic fallback to private account data.

## Connect a client

For a private repository, authenticate Git with a GitHub account that has read access. Install [uv](https://docs.astral.sh/uv/getting-started/installation/) and Git. Use Python 3.11 or newer. Add this entry to a local MCP client that supports stdio and restart the client.

```json
{
  "mcpServers": {
    "pinlens": {
      "command": "uvx",
      "args": ["--from", "git+https://github.com/Thecoder201061/pinlens-mcp.git", "pinlens"]
    }
  }
}
```

For a local checkout, run `python -m pip install .` in a virtual environment and use the absolute path to its `pinlens` executable as the command with empty args. The process waits for MCP messages on stdin.

Copy [pinterest-references](skills/pinterest-references) into your agent’s skills directory or attach its SKILL.md as project instructions. The server works independently. The skill guides a vision-capable agent through composition, type, lighting, selection and attribution.

### Optional inputs

Set these in the server environment through your client. Restart after changes.

- `PINTEREST_ACCESS_TOKEN` — obtain an OAuth token from your [Pinterest developer app](https://developers.pinterest.com/apps/) with Pin read access. Use your client’s secret manager. Never commit a token or paste it into a prompt. Refresh expired tokens outside PinLens.
- `PINLENS_IMAGE_DIR` — absolute path to a dedicated folder of approved reference images. Anyone with tool access can inspect supported images there. Leave unset to disable local reads.

## Try it

1. Ask the agent to call `plan_search` for a tea carton with engraved botanical type. Pick a layout query and a material query.
2. Call `search_pins` per query. For account search set scope to mine. For approved partner search set a two-letter country code (default US). Pass the returned bookmark with the same query for another page. A 403 can indicate missing app access. Wait after a 429.
3. Use the returned image field with `inspect_reference`. A Pin page is not an image URL. If the image is missing, supply a permitted local file. Direct HTTPS images on i.pinimg.com need no OAuth token. Redirects are disabled.
4. Inspect the preview before assigning colour roles. For example, a 75% black and 25% white test image yields #000000 and #FFFFFF. Those shares describe pixels, not recommended design proportions. Use `check_contrast` for the proposed text and surface.
5. Ask for an evidence table and production brief. Keep source links. Check permission before reusing any artwork.

Images are capped at 8 MiB and 16 MP (JPEG, PNG, WebP). The first frame is sampled on white at up to 200 px per side. The preview is up to 900 px. Embedded colour profiles are not converted. The server does not identify fonts or license images. Your MCP client may forward previews to its model provider.

## Development

Run `python -m unittest -v` after installing dependencies. Tests exercise an actual stdio session and synthetic local pixels. Pinterest HTTP responses are mocked. Live API access depends on your app and has not been verified in this release.

Independent project. No affiliation with Pinterest.
