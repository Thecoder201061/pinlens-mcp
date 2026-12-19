"""Live integration check using public search terms only."""
import io
from PIL import Image
import httpx
from discovery import discover, HEADERS

result = discover("landscape", "both", 6)
print(result["providers"], flush=True)
for name in result["providers"]:
    for row in result["items"]:
        if row["provider"] != name:
            continue
        response = httpx.get(row["image"], headers=HEADERS, timeout=20)
        print(name, response.status_code, row["source"], flush=True)
        if response.status_code == 200:
            with Image.open(io.BytesIO(response.content)) as im:
                im.verify()
            break
    else:
        raise RuntimeError(f"No usable {name} preview")
