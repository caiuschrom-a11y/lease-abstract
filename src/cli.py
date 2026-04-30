"""lease-abstract CLI."""

from __future__ import annotations

import json
from pathlib import Path

import click

from .extract import extract_from_pdf


@click.group()
def cli() -> None:
    """Commercial lease abstractor."""


@cli.command()
@click.argument("lease_pdf", type=click.Path(exists=True, path_type=Path))
@click.option("--out", type=click.Path(path_type=Path), required=True)
def abstract(lease_pdf: Path, out: Path) -> None:
    a = extract_from_pdf(lease_pdf)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(a.__dict__, indent=2, default=str), encoding="utf-8")
    click.echo(f"wrote {out}")


if __name__ == "__main__":
    cli()
