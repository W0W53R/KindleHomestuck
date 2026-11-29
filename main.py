import os
from ebooklib import epub
import html
import qrcode
import json
from typing import TypedDict

class PageMetadata(TypedDict):
    title: str
    pageId: str
    timestamp: str
    flag: list[str]
    media: list[str]
    content: str
    next: list[str]
    previous: str
    theme: str

class Directory(TypedDict):
    story: dict[str, PageMetadata]
    ryanquest: dict[str, PageMetadata]
    psExtras: dict[str, PageMetadata]
    wv: dict[str, PageMetadata]
    faqs: dict[str, PageMetadata]
    damara: dict[str, PageMetadata]
    oilRetcon: str

def lookup_meta(id: str) -> PageMetadata:
    if id not in patches:
        return directory["story"][id]
    else:
        data = directory["story"][id]
        patch = patches[id]

        for k, v in patch.items():
            data[k] = v
        return data

ASSETS_ZIP_REMOTE_PATH = "https://storage.homestuck.com/uhc/assets.zip"

ASSETS_ZIP = "assets.zip"
ASSETS_DIR = "assets"
RESOURCES_DIR = "resources"
TEMP_DIR = "tmp"
ROOT_PATH = os.path.join(ASSETS_DIR, "Asset_Pack")
DIRECTORY_PATH = os.path.join(ROOT_PATH, "archive", "data", "mspa.json")
PATCHES_PATH = os.path.join(RESOURCES_DIR, "patches.json")

OUT_EPUB = "homestuck.epub"

os.makedirs(TEMP_DIR, exist_ok=True)

def download_zip():
    import requests

    if input("Download the bundle? (y/n) > ").strip().lower() != "y":
        print("Aborting")
        exit(0)
    
    with requests.get(ASSETS_ZIP_REMOTE_PATH, stream=True) as resp:
        resp.raise_for_status()

        total = int(resp.headers["Content-Length"])
        count = 0

        print(" 0%\t0 bytes", end="\r")

        with open(ASSETS_ZIP, "wb") as f:
            for chunk in resp.iter_content(chunk_size=8192):
                f.write(chunk)
                count += 8192
                print(f" {count / total:.2%}\t{count} bytes   ", end="\r")

        print(f" 100%\t{total} bytes")

def extract_zip():
    import zipfile

    print(f"Extracting {ASSETS_ZIP} to {ASSETS_DIR}...")
    with zipfile.ZipFile(ASSETS_ZIP, "r") as zip_ref:
        zip_ref.extractall(ASSETS_DIR)

# Make sure assets are downloaded
if not os.path.exists(ASSETS_DIR):
    if not os.path.exists(ASSETS_ZIP):
        # download_zip()
        print(f"Couldn't find the assets! Make sure it is downloaded and named \"{ASSETS_ZIP}\"")
        exit(1)
    extract_zip()

FIRST_ID = "001901"

book = epub.EpubBook()
chapters = []

css = """body {
    margin: 5%;
    text-align: center;
}

img {
    max-width: 100%;
    height: auto;
}

.comic {
    display: block;
    margin: 1em auto;
}

.qr {
    width: 40%;
    margin: 1em auto;
}

.content {
    text-align: left;
}

h1 {
    font-size: 1.4em;
}"""
style = epub.EpubItem(
    uid="style",
    file_name="styles/style.css",
    media_type="text/css",
    content=css
)

phase_number = 1
def start_book():
    global book, phase_number, chapters
    book = epub.EpubBook()

    chapters = []

    book.set_identifier(f"homestuck-offline-{phase_number}")
    book.set_title(f"Homestuck - Part {phase_number}")
    book.set_language("en")
    book.add_author("Andrew Hussie")

    book.add_metadata(
        "OPF", "meta", "Homestuck",
        {"property": "belongs-to-collection", "id": "series"}
    )

    book.add_metadata(
        "OPF", "meta", "series",
        {"refines": "#series", "property": "collection-type"}
    )

    book.add_metadata(
        "OPF", "meta", str(phase_number),
        {"refines": "#series", "property": "group-position"}
    )

    cover_path = os.path.join(RESOURCES_DIR, f"cover-{phase_number}.jpg")

    if os.path.exists(cover_path):
        with open(cover_path, "rb") as f:
            book.set_cover(
                file_name="cover.jpg",
                content=f.read()
            )

    clear_image_cache()

    book.add_item(style)

def end_book(name: str | None=None):
    global phase_number
    book.add_item(epub.EpubNav())
    book.add_item(epub.EpubNcx())

    book.spine = ["nav"] + chapters

    out = name or f"Homestuck - Part {phase_number}.epub"

    print("\nWriting...")

    if not epub.write_epub(out, book):
        print("Failed to write book!")
        exit(1)

    print(f"Wrote {out}")

    phase_number += 1

class ImageData(TypedDict):
    item: epub.EpubItem
    path: str

image_cache: dict[str, ImageData] = {}
image_idx = 0
def load_image(path: str) -> ImageData | None:
    global image_cache, image_idx
    if path in image_cache:
        return image_cache[path]

    if path.startswith(RESOURCES_DIR):
        physical_path = path
    else:
        physical_path = os.path.join(ROOT_PATH, path.lstrip("/"))

    if not os.path.exists(physical_path):
        return None

    suffix = path.split(".")[-1]
    mime = suffix_to_mime(suffix)

    file_name = f"images/{image_idx}.{suffix}"
    uid = f"media_{image_idx}"

    image_idx += 1

    with open(physical_path, "rb") as f:
        item = epub.EpubItem(
            uid=uid,
            file_name=file_name,
            media_type=mime,
            content=f.read()
        )

    book.add_item(item)

    data: ImageData = {
        "item": item,
        "path": file_name
    }

    image_cache[path] = data

    return data
def clear_image_cache():
    global image_cache, image_idx

    image_cache = {}
    image_idx = 0

    

def needs_out_link(meta: PageMetadata):
    if "F" in meta["flag"]:
        return True

    for media in meta["media"]:
        if media.endswith(".swf") or media.endswith(".mp4") or media.endswith(".html"):
            return True
    return False

def suffix_to_mime(suffix: str):
    types = {
        "gif": "image/gif",
        "png": "image/png",
        "jpg": "image/jpeg"
    }
    if not suffix in types:
        print(f"Unhandled suffix! {suffix=}")
        exit(1)
    return types[suffix]

def make_qr(url, output_path):
    qr = qrcode.QRCode(
        error_correction=qrcode.ERROR_CORRECT_M,
        box_size=10,
        border=4
    )
    qr.add_data(url)
    qr.make(fit=True)

    img = qr.make_image(
        fill_color="black",
        back_color="white"
    )
    img.save(output_path)

from bs4 import BeautifulSoup
def fix_embeds(content: str) -> str:
    """
    Fixes embeds in content text by replacing <img> tag sources with internal sources
    """
    soup = BeautifulSoup(content, "html.parser")

    images = soup.find_all("img")

    for image in images:
        src = str(image["src"])
        src = src.replace("http://mspaintadventures.com/", "")
        src = src.replace("http://www.mspaintadventures.com/", "")
        src = f"/{src}"

        info = load_image(src)

        if info is None:
            print(f"WARN Couldn't load path={src}")
            image.decompose()
            exit(1)
            continue

        image["src"] = f"../{info["path"]}"

    spans = soup.find_all("span")

    for span in spans:
        if str(span["style"]).strip().lower() == "color: #ffffff":
            span["style"] = "color: #000000"

    return str(soup)

def generate_page(id: str, safe_idx: int):
    meta = lookup_meta(id)
    safe_id = f"p{safe_idx:05d}"

    url = f"https://www.homestuck.com/{id}"

    body = ""

    if needs_out_link(meta): # Flash page
        if len(meta["media"]) > 1:
            print(f"Can't have both flash and other content! {id=}")
            exit(1)
        qr_path = os.path.join(TEMP_DIR, f"{id}_qr.png")
        make_qr(url, qr_path)

        qr_filename = f"images/{id}_qr.png"

        with open(qr_path, "rb") as f:
            qr_item = epub.EpubItem(
                uid=f"images/{id}_qr",
                file_name=qr_filename,
                media_type="image/png",
                content=f.read()
            )

        book.add_item(qr_item)

        body += f'<a href="{html.escape(url)}"><img class="qr" src="../{html.escape(qr_filename)}" alt="QR for animation"></a>'

        os.remove(qr_path)
    else:
        for path in meta["media"]:
            data = load_image(path)

            if data is not None:
                body += f'<img class="comic" src="../{html.escape(data["path"])}" alt="Homestuck media">'
            else:
                print(f"WARN couldn't load {path=}")
            
    body += f"""<div class="content">
    {fix_embeds(meta['content'])}
    </div>"""

    title = html.escape(meta['title'])

    chapter = epub.EpubHtml(
        title=meta["title"],
        file_name=f"pages/{safe_id}.xhtml",
        lang="en"
    )

    chapter.content = f"""<html xmlns="http://www.w3.org/1999/xhtml">
<head>
    <title>{title}</title>
    <link rel="stylesheet"
            type="text/css"
            href="../styles/style.css"/>
</head>
<body>
    <h1>{title}</h1>
    {body}
</body>
</html>"""

    chapter.add_item(style)
    book.add_item(chapter)
    chapters.append(chapter)

with open(DIRECTORY_PATH, "rb") as f:
    directory: Directory = json.load(f)

with open(PATCHES_PATH, "r") as f:
    patches: dict[str, PageMetadata] = json.load(f)

def main():
    total = 7651

    visited: set[str] = set()

    # The last page for each section
    section_breaks = ["003888", "006012", "008142"] # 010030, but that's the end anyway

    start_book()

    count = 0
    id = FIRST_ID
    while True:
        print(f" {count}/{total}", end="\r")
        seen_yet = id in visited
        visited.add(id)

        generate_page(id, count)

        if id in section_breaks:
            end_book()
            start_book()

        count += 1
        meta = lookup_meta(id)
        if len(meta["next"]) == 0:
            break
        if len(meta["next"]) > 2:
            print(f"{id=} has many next pages")
            break
        if not seen_yet:
            for n in meta["next"]:
                meta = lookup_meta(n)
                if "TZPASSWORD" in meta["flag"]:
                    continue
                id = n
        else:
            for n in meta["next"]:
                meta = lookup_meta(n)
                if "TZPASSWORD" in meta["flag"]:
                    id = n
                    break

    end_book()

if __name__ == "__main__":
    main()