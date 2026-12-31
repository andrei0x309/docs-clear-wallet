import glob
import json
import os
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET


def main():
    site_url = os.environ["SITE_URL"].rstrip("/")
    key = os.environ["INDEXNOW_KEY"]
    host = urllib.parse.urlparse(site_url).netloc
    ns = {"ns": "http://www.sitemaps.org/schemas/sitemap/0.9"}

    candidates = []
    if os.path.exists("_site/sitemap.xml"):
        candidates.append("_site/sitemap.xml")
    candidates.extend(glob.glob("_site/sitemap-*.xml"))

    urls = []
    for sitemap_file in candidates:
        if sitemap_file.endswith("sitemap-index.xml"):
            continue
        root = ET.parse(sitemap_file).getroot()
        for loc in root.findall(".//ns:loc", ns):
            if loc.text:
                urls.append(loc.text.strip())

    if not urls:
        print("No URLs found in _site/sitemap.xml or _site/sitemap-*.xml")
        return

    payload = json.dumps({
        "host": host,
        "key": key,
        "keyLocation": f"{site_url}/{key}.txt",
        "urlList": urls,
    }).encode("utf-8")

    post_req = urllib.request.Request(
        "https://api.indexnow.org/indexnow",
        data=payload,
        headers={
            "Content-Type": "application/json; charset=utf-8",
            "User-Agent": "Mozilla/5.0 (compatible; IndexNowSubmitter/1.0)",
        },
    )

    with urllib.request.urlopen(post_req) as resp:
        print(f"IndexNow status: {resp.status}, submitted {len(urls)} URLs")


if __name__ == "__main__":
    main()
