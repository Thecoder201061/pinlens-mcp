"""Live integration check using public search terms only."""
import io
from PIL import Image
import httpx
from discovery import discover, HEADERS

passed = []
for name, query in [("commons","Eiffel Tower"), ("nasa","earth"), ("cleveland","landscape"), ("artic","poster")]:
    result = discover(query, name, 4)
    print(result["providers"], flush=True)
    for row in result["items"][:2]:
        response = httpx.get(row["image"], headers=HEADERS, timeout=20)
        print(name, response.status_code, row["image"], flush=True)
        if response.status_code in (403,429):
            break
        if response.status_code == 200:
            with Image.open(io.BytesIO(response.content)) as im:
                im.verify()
            passed.append(name)
            break
print("Verified previews", passed)
assert {"nasa", "cleveland"}.issubset(passed)
