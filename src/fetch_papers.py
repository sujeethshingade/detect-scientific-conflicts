import argparse
import json
import re
import time
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

GOLD_DIR = Path("data/gold")
ABSTRACTS_DIR = Path("data/abstracts")
PDFS_DIR = Path("data/pdfs")
ARXIV_NS = {"atom": "http://www.w3.org/2005/Atom"}


def extract_arxiv_id(url: str) -> str:
    match = re.search(r"arxiv\.org/(?:abs|pdf)/([0-9]+\.[0-9]+)", url)
    if not match:
        raise ValueError(f"Could not extract arXiv ID from URL: {url}")
    return match.group(1)


def fetch_abstract(arxiv_id: str) -> str:
    api_url = f"https://export.arxiv.org/api/query?id_list={arxiv_id}"
    req = urllib.request.Request(api_url, headers={"User-Agent": "RPTU-GenAI-Course/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        xml_data = resp.read()
    root = ET.fromstring(xml_data)
    summary = root.find("atom:entry/atom:summary", ARXIV_NS)
    if summary is None or not summary.text:
        raise RuntimeError(f"Abstract not found for arXiv:{arxiv_id}")
    return " ".join(summary.text.strip().split())


def download_pdf(arxiv_id: str, out_path: Path) -> None:
    pdf_url = f"https://arxiv.org/pdf/{arxiv_id}.pdf"
    req = urllib.request.Request(pdf_url, headers={"User-Agent": "RPTU-GenAI-Course/1.0"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        out_path.write_bytes(resp.read())


def main() -> None:
    parser = argparse.ArgumentParser(description="Fetch arXiv abstracts and optional PDFs.")
    parser.add_argument("--pdfs", action="store_true", help="Also download full-text PDFs.")
    args = parser.parse_args()

    ABSTRACTS_DIR.mkdir(parents=True, exist_ok=True)
    if args.pdfs:
        PDFS_DIR.mkdir(parents=True, exist_ok=True)

    for gold_file in sorted(GOLD_DIR.glob("*.json")):
        gold = json.loads(gold_file.read_text(encoding="utf-8"))
        pair_id = gold["pair_id"]
        id_a = extract_arxiv_id(gold["paper_a"]["doi_or_url"])
        id_b = extract_arxiv_id(gold["paper_b"]["doi_or_url"])

        print(f"[{pair_id}] Fetching abstracts for {id_a} and {id_b}...")
        abstract_a = fetch_abstract(id_a)
        time.sleep(1.0) 
        abstract_b = fetch_abstract(id_b)
        time.sleep(1.0)

        payload = {
            "pair_id": pair_id,
            "paper_a": {
                "title": gold["paper_a"]["title"],
                "year": gold["paper_a"]["year"],
                "arxiv_id": id_a,
                "abstract": abstract_a,
            },
            "paper_b": {
                "title": gold["paper_b"]["title"],
                "year": gold["paper_b"]["year"],
                "arxiv_id": id_b,
                "abstract": abstract_b,
            },
        }
        out_file = ABSTRACTS_DIR / f"{pair_id}.json"
        out_file.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")

        if args.pdfs:
            for tag, aid in [("A", id_a), ("B", id_b)]:
                pdf_path = PDFS_DIR / f"{pair_id}_paper_{tag}_{aid}.pdf"
                if not pdf_path.exists():
                    print(f"  Downloading PDF: {pdf_path.name}")
                    download_pdf(aid, pdf_path)
                    time.sleep(1.5)

    print("Done. Abstracts saved to data/abstracts/")


if __name__ == "__main__":
    main()