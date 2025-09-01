from __future__ import annotations

import re
from typing import Iterable, List, Dict


def clean_text(text: str) -> str:
    # Remove repeated whitespace, page numbers like "- 12 -" and headers/footers candidates
    text = re.sub(r"\r\n", "\n", text)
    text = re.sub(r"\n{2,}", "\n\n", text)
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"\s*-\s*\d+\s*-\s*", " ", text)
    return text.strip()


def simple_token_count(text: str) -> int:
    return max(1, len(text.split()))


def chunk_text(
    text: str,
    min_tokens: int,
    max_tokens: int,
    overlap_tokens: int = 50,
) -> List[str]:
    words = text.split()
    chunks: List[str] = []
    start = 0
    while start < len(words):
        end = min(start + max_tokens, len(words))
        if end - start < min_tokens and end != len(words):
            end = min(len(words), start + min_tokens)
        chunk = " ".join(words[start:end])
        chunks.append(chunk)
        if end == len(words):
            break
        start = max(0, end - overlap_tokens)
    return chunks


def build_metadata(source: str, kind: str, locator: str | None = None) -> Dict[str, str]:
    md = {"source": source, "type": kind}
    if locator:
        md["locator"] = locator
    return md
