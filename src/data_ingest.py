from __future__ import annotations

import os
from typing import List, Dict, Tuple
from dataclasses import dataclass

from youtube_transcript_api import YouTubeTranscriptApi, TranscriptsDisabled, NoTranscriptFound
from pypdf import PdfReader
import requests
from bs4 import BeautifulSoup

from .config import CONFIG
from .utils import clean_text, chunk_text, build_metadata


@dataclass
class IngestedChunk:
    text: str
    metadata: Dict[str, str]


def _extract_pdf_text(pdf_path: str) -> List[Tuple[str, int]]:
    reader = PdfReader(pdf_path)
    pages: List[Tuple[str, int]] = []
    for idx, page in enumerate(reader.pages, start=1):
        try:
            txt = page.extract_text() or ""
        except Exception:
            txt = ""
        pages.append((txt, idx))
    return pages


def ingest_pdfs(data_dir: str | None = None) -> List[IngestedChunk]:
    data_dir = data_dir or CONFIG.data_dir
    chunks: List[IngestedChunk] = []
    for name in os.listdir(data_dir):
        if not name.lower().endswith(".pdf"):
            continue
        path = os.path.join(data_dir, name)
        pages = _extract_pdf_text(path)
        for txt, pnum in pages:
            if not txt.strip():
                continue
            cleaned = clean_text(txt)
            for piece in chunk_text(
                cleaned, CONFIG.chunk_tokens_min, CONFIG.chunk_tokens_max
            ):
                md = build_metadata(source=path, kind="pdf", locator=f"page {pnum}")
                chunks.append(IngestedChunk(text=piece, metadata=md))
    return chunks


def _youtube_id_from_url(url: str) -> str | None:
    if "youtu.be/" in url:
        return url.split("youtu.be/")[-1].split("?")[0]
    if "youtube.com/watch" in url and "v=" in url:
        return url.split("v=")[-1].split("&")[0]
    return None


def ingest_youtube(urls: List[str] | None = None) -> List[IngestedChunk]:
    urls = urls or CONFIG.youtube_links
    results: List[IngestedChunk] = []
    for url in urls:
        vid = _youtube_id_from_url(url)
        if not vid:
            continue
        try:
            transcript = YouTubeTranscriptApi.get_transcript(vid)
        except (TranscriptsDisabled, NoTranscriptFound, Exception):
            continue
        # transcript is list of {text, start, duration}
        full_text = " ".join([item.get("text", "") for item in transcript])
        cleaned = clean_text(full_text)
        for piece in chunk_text(cleaned, CONFIG.chunk_tokens_min, CONFIG.chunk_tokens_max):
            md = build_metadata(source=url, kind="youtube")
            results.append(IngestedChunk(text=piece, metadata=md))
    return results


def ingest_webpage(url: str | None = None) -> List[IngestedChunk]:
    url = url or CONFIG.optional_web_url
    if not url:
        return []
    try:
        html = requests.get(url, timeout=20).text
    except Exception:
        return []
    soup = BeautifulSoup(html, "lxml")
    # Remove nav/aside/footer
    for tag in soup(["script", "style", "nav", "footer", "header", "aside"]):
        tag.decompose()
    text = soup.get_text(" ")
    cleaned = clean_text(text)
    pieces = chunk_text(cleaned, CONFIG.chunk_tokens_min, CONFIG.chunk_tokens_max)
    return [IngestedChunk(text=p, metadata=build_metadata(url, "web")) for p in pieces]


def ingest_all() -> List[IngestedChunk]:
    chunks: List[IngestedChunk] = []
    chunks.extend(ingest_pdfs())
    chunks.extend(ingest_youtube())
    if CONFIG.optional_web_url:
        chunks.extend(ingest_webpage())
    return chunks
