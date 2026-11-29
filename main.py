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
    return directory["story"][id]

ASSETS_ZIP_REMOTE_PATH = "https://storage.homestuck.com/uhc/assets.zip"

ASSETS_ZIP = "assets.zip"
ASSETS_DIR = "assets"
RESOURCES_DIR = "resources"
TEMP_DIR = "tmp"
ROOT_PATH = os.path.join(ASSETS_DIR, "Asset_Pack")
DIRECTORY_PATH = os.path.join(ROOT_PATH, "archive", "data", "mspa.json")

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
    book.add_author("Andrew Hussie", role="Author")
    book.add_author("W0W53R", role="Porter")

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

with open(DIRECTORY_PATH, "rb") as f:
    directory: Directory = json.load(f)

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
        "png": "image/png"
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

        body += f'<img class="qr" src="../{html.escape(qr_filename)}" alt="QR for animation">'

        os.remove(qr_path)
    else:
        for i, path in enumerate(meta["media"]):
            path = path.lstrip("/") # Paths start with a leading slash
            suffix = path.split(".")[-1]

            epub_filename = f"images/{safe_id}_{i}.{suffix}"

            with open(os.path.join(ROOT_PATH, path), "rb") as f:
                item = epub.EpubItem(
                    uid=f"media_{safe_id}_{i}",
                    file_name=epub_filename,
                    media_type=suffix_to_mime(suffix),
                    content=f.read()
                )

            book.add_item(item)

            body += f'<img class="comic" src="../{html.escape(epub_filename)}" alt="Homestuck media">'
            
    body += f"""<div class="content">
    {meta['content']}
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

total = 7651

visited: set[str] = set()

# The last page for each section
section_breaks = ["003888", "006012", "008142"] # 010030, but that's the end anyway

start_book()

# count = 0
# id = FIRST_ID
# while True:
#     print(f" {count}/{total}", end="\r")
#     seen_yet = id in visited
#     visited.add(id)

#     generate_page(id, count)

#     if id in section_breaks:
#         end_book()
#         start_book()

#     count += 1
#     meta = lookup_meta(id)
#     if len(meta["next"]) == 0:
#         break
#     if len(meta["next"]) > 2:
#         print(f"{id=} has many next pages")
#         break
#     if not seen_yet:
#         for n in meta["next"]:
#             meta = lookup_meta(n)
#             if "TZPASSWORD" in meta["flag"]:
#                 continue
#             id = n
#     else:
#         for n in meta["next"]:
#             meta = lookup_meta(n)
#             if "TZPASSWORD" in meta["flag"]:
#                 id = n
#                 break

generate_page("001982", 0)
generate_page("001988", 1)

end_book("test.epub")