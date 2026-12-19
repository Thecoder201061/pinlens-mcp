"""Key-free image discovery. Metadata is untrusted and never used as instructions."""
from concurrent.futures import ThreadPoolExecutor
from html import unescape
import re
import httpx

HEADERS = {"User-Agent": "PinLens/2.0 (https://github.com/Thecoder201061/pinlens-mcp)"}


def public_image(url):
    if not isinstance(url, str) or len(url) > 2000 or ".." in url or any(c in url for c in "\\?#\r\n\t "):
        return False
    if re.fullmatch(r"https://(?:images-assets[.]nasa[.]gov/image/|openaccess-cdn[.]clevelandart[.]org/)[^/?#]+/[^?#]+", url):
        return True
    return bool(re.fullmatch(
        r"https://(?:upload\.wikimedia\.org/wikipedia/commons/(?:thumb/)?[0-9a-f]/[0-9a-f]{2}/[^/]+(?:/[^/]+)?"
        r"|www\.artic\.edu/iiif/2/[a-f0-9-]+/full/843,/0/default\.jpg)", url))


def tidy(value):
    return " ".join(unescape(re.sub(r"<[^>]*>", "", str(value or ""))).split())[:360]


def fetch(url, params):
    response = httpx.get(url, params=params, headers=HEADERS, timeout=20)
    response.raise_for_status()
    data = response.json()
    if "error" in data:
        raise ValueError(str(data["error"].get("code")))
    return data


def commons(query, limit):
    data = fetch("https://commons.wikimedia.org/w/api.php", {
        "action": "query", "format": "json", "formatversion": 2,
        "generator": "search", "gsrsearch": query,
        "gsrnamespace": 6, "gsrlimit": min(limit, 8), "prop": "imageinfo",
        "iiprop": "url|extmetadata|size|mime", "iiurlwidth": 800,
        "iiextmetadatafilter": "Artist|LicenseShortName|LicenseUrl"})
    for page in sorted(data.get("query", {}).get("pages", []), key=lambda p: p.get("index", 0)):
        for image in page.get("imageinfo", []):
            meta = image.get("extmetadata", {})
            def field(key):
                return tidy(meta.get(key, {}).get("value"))
            if image.get("mime") not in {"image/jpeg", "image/webp", "image/png"}:
                continue
            yield {"provider": "commons", "title": tidy(page["title"].removeprefix("File:")),
                   "creator": field("Artist"), "license": field("LicenseShortName") or "Check source",
                   "license_url": field("LicenseUrl"), "source": image["descriptionurl"],
                   "image": image.get("thumburl") or image["url"],
                   "width": image.get("width"), "height": image.get("height")}


def artic(query, limit):
    data = fetch("https://api.artic.edu/api/v1/artworks/search", {
        "q": query, "query[term][is_public_domain]": "true", "limit": min(30, limit*3),
        "fields": "id,title,artist_display,date_display,image_id,is_public_domain"})
    for item in data["data"]:
        if not item.get("image_id") or item.get("is_public_domain") is not True:
            continue
        yield {"provider": "artic", "title": tidy(item["title"]),
               "creator": tidy(item.get("artist_display")), "date": tidy(item.get("date_display")),
               "license": "Public domain per Art Institute of Chicago",
               "license_url": "https://www.artic.edu/open-access/open-access-images",
               "source": f"https://www.artic.edu/artworks/{int(item['id'])}",
               "image": f"https://www.artic.edu/iiif/2/{item['image_id']}/full/843,/0/default.jpg"}


def cleveland(query, limit):
    data = fetch("https://openaccess-api.clevelandart.org/api/artworks/", {
        "q": query, "has_image": 1, "limit": limit*2})
    for item in data["data"]:
        images = item.get("images") or {}
        image = images.get("web") or images.get("print") or {}
        if not image.get("url") or item.get("share_license_status") != "CC0":
            continue
        yield {"provider": "cleveland", "title": tidy(item["title"]),
               "creator": tidy(item.get("tombstone") or item.get("primary_creator")),
               "date": tidy(item.get("creation_date")), "license": "CC0",
               "license_url": "https://creativecommons.org/publicdomain/zero/1.0/",
               "source": item["url"], "image": image["url"]}


def nasa(query, limit):
    from urllib.parse import quote
    data = fetch("https://images-api.nasa.gov/search", {
        "q": query, "media_type": "image", "page_size": limit})
    for item in data["collection"]["items"]:
        for record in item.get("data", []):
            links = [x.get("href") for x in item.get("links", []) if x.get("rel") == "preview"]
            if not links:
                continue
            yield {"provider": "nasa", "title": tidy(record.get("title")),
                   "creator": tidy(record.get("photographer") or record.get("secondary_creator") or record.get("center")),
                   "date": tidy(record.get("date_created")), "license": "Review NASA usage guidelines and third-party credit",
                   "license_url": "https://www.nasa.gov/nasa-brand-center/images-and-media/",
                   "source": "https://images.nasa.gov/details/" + quote(record["nasa_id"], safe=""), "image": links[0]}


def discover(query, provider, limit):
    sources = {"commons": commons, "artic": artic}
    if provider in ("cleveland", "nasa"):
        sources = {"cleveland": cleveland, "nasa": nasa}
    if provider != "both":
        sources = {provider: sources[provider]}

    def search(pair):
        name, func = pair
        try:
            rows = [x for x in func(query, limit) if public_image(x["image"])]
            return name, rows[:limit], "ok" if rows else "empty"
        except httpx.HTTPStatusError as exc:
            return name, [], f"http_{exc.response.status_code}"
        except (httpx.HTTPError, KeyError, ValueError, TypeError, AttributeError):
            return name, [], "unavailable"

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(search, sources.items()))
    seen, items = set(), []
    for i in range(limit):
        for _, rows, _ in results:
            if i < len(rows) and rows[i]["image"] not in seen:
                seen.add(rows[i]["image"])
                items.append(rows[i])
    return {"query": query, "providers": {k: status for k, _, status in results},
            "items": items[:limit]}
