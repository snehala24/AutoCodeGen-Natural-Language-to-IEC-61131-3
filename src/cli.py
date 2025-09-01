from __future__ import annotations

import os
import json
import click
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from .data_ingest import ingest_all
from .vector_db import EmbeddingStore
from .rag_pipeline import RAGPipeline
from .config import CONFIG

console = Console()


@click.group()
def cli():
    pass


@cli.command()
def index():
    """Ingest PDFs, YouTube transcripts, and optional webpage, then build vector store."""
    console.print(Panel.fit(f"Indexing data from: {CONFIG.data_dir}", title="Ingest"))
    chunks = ingest_all()
    console.print(f"Total chunks: {len(chunks)}")
    store = EmbeddingStore()
    store.add_chunks(chunks)
    console.print("[green]Index built and persisted.[/green]")


@cli.command()
@click.argument("query", nargs=-1)
@click.option("--top-k", "top_k", default=None, type=int)
def ask(query: tuple[str, ...], top_k: int | None):
    """Ask a question; prints retrieved chunks and LLM response."""
    q = " ".join(query).strip()
    if not q:
        console.print("Provide a query string.")
        return
    pipeline = RAGPipeline()
    result = pipeline.generate(q)

    # Retrieved
    table = Table(title="Top Retrieved Chunks")
    table.add_column("#")
    table.add_column("Score")
    table.add_column("Source")
    table.add_column("Type")
    table.add_column("Locator")
    table.add_column("Text (truncated)")
    for idx, item in enumerate(result["retrieved"], start=1):
        md = item["metadata"]
        text = item["text"][:300].replace("\n", " ") + ("..." if len(item["text"]) > 300 else "")
        table.add_row(
            str(idx), f"{item['score']:.3f}", md.get("source", ""), md.get("type", ""), md.get("locator", ""), text
        )
    console.print(table)

    console.print(Panel.fit(result["iec_validation"], title="IEC Validation"))
    console.print(Panel.fit(result["answer"], title="LLM Answer"))


if __name__ == "__main__":
    cli()
