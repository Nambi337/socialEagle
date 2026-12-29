import re
from pathlib import Path
import requests
import urllib3
from bs4 import BeautifulSoup
import html2text

# Suppress SSL warning since we use verify=False for academic portals
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

URL = "https://agritech.tnau.ac.in/expert_system/paddy/Schemes.html"
OUTPUT_PATH = Path("data/tn_paddy_schemes.md")


def fetch_html(url: str) -> str:
    """Fetch raw HTML from TNAU portal with browser-like headers."""
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        )
    }
    print(f"Fetching {url} ...")
    response = requests.get(url, headers=headers, verify=False, timeout=20)
    response.raise_for_status()
    # Respect the page encoding (older portals sometimes use ISO-8859-1)
    response.encoding = response.apparent_encoding or "utf-8"
    return response.text


def clean_soup(html: str) -> BeautifulSoup:
    """Remove scripts, styles, navbars, footers, images, and empty tables."""
    soup = BeautifulSoup(html, "html.parser")

    # 1. Remove noisy tags entirely
    for tag in soup.find_all(["script", "style", "noscript", "iframe", "header", "footer", "nav", "img"]):
        tag.decompose()

    # 2. Remove HTML comments
    for comment in soup.find_all(string=lambda text: isinstance(text, str) and text.strip().startswith("<!--")):
        comment.extract()

    # 3. Remove common layout/navigation noise by class or id if present
    for el in soup.find_all(attrs={"class": re.compile(r"(nav|menu|footer|header|sidebar|breadcrumb)", re.I)}):
        el.decompose()
    for el in soup.find_all(attrs={"id": re.compile(r"(nav|menu|footer|header|sidebar|breadcrumb)", re.I)}):
        el.decompose()

    # 4. Remove empty tables (tables with no visible text)
    for table in soup.find_all("table"):
        if not table.get_text(strip=True):
            table.decompose()

    # 5. Strip inline style/align/width attributes so html2text stays clean
    for tag in soup.find_all(True):
        for attr in ["style", "align", "valign", "width", "height", "bgcolor", "border", "cellpadding", "cellspacing"]:
            if attr in tag.attrs:
                del tag.attrs[attr]

    return soup


def html_to_clean_markdown(soup: BeautifulSoup) -> str:
    """Convert cleaned HTML into structured Markdown preserving headings & tables."""
    converter = html2text.HTML2Text()
    converter.ignore_links = False
    converter.ignore_images = True
    converter.ignore_emphasis = False
    converter.body_width = 0          # Do not wrap long table rows across lines
    converter.protect_links = True
    converter.mark_code = False

    # Prefer the main body content if available
    target = soup.body if soup.body else soup
    raw_md = converter.handle(str(target))

    # Post-processing cleanup
    lines = []
    for line in raw_md.splitlines():
        # Clean trailing spaces
        cleaned = line.rstrip()
        # Normalize non-breaking spaces
        cleaned = cleaned.replace("\xa0", " ")
        lines.append(cleaned)

    md_text = "\n".join(lines)

    # Collapse 3+ consecutive blank lines into 2
    md_text = re.sub(r"\n{3,}", "\n\n", md_text)

    # Add a clear top-level document header for your MarkdownHeaderTextSplitter
    header = (
        "# Tamil Nadu Paddy Schemes (TNAU Agritech Portal)\n\n"
        f"> Source: {URL}\n\n"
        "---\n\n"
    )
    return header + md_text.strip() + "\n"


def main():
    html = fetch_html(URL)
    soup = clean_soup(html)
    markdown_content = html_to_clean_markdown(soup)

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(markdown_content, encoding="utf-8")

    print(f"Saved cleaned Markdown to {OUTPUT_PATH} ({len(markdown_content):,} characters).")
    print("\n--- Preview (first 500 chars) ---")
    print(markdown_content[:500])


if __name__ == "__main__":
    main()