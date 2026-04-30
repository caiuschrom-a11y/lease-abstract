"""Extract a structured lease abstract from a lease document."""

from __future__ import annotations

import json
import os
from dataclasses import dataclass
from pathlib import Path

import anthropic
from PyPDF2 import PdfReader
from tenacity import retry, stop_after_attempt, wait_exponential

MODEL = "claude-sonnet-4-6"


@dataclass
class LeaseAbstract:
    parties: dict           # {"landlord": "...", "tenant": "..."}
    premises_address: str
    rentable_sqft: int | None
    base_rent_psf: float | None
    base_rent_total_monthly: float | None
    term_start: str | None
    term_end: str | None
    renewal_options: list[str]    # e.g. ["one 5-year option at FMR"]
    escalations: str | None       # "3% annually" / "CPI"
    operating_expense_treatment: str | None  # "NNN", "modified gross", etc.
    free_rent_months: int
    tenant_improvement_allowance_usd: float | None
    exclusive_use_clause: str | None
    co_tenancy_clause: str | None
    early_termination_rights: str | None
    notable_clauses: list[str]


PROMPT = """You abstract commercial leases for a property-management database.

Output STRICT JSON matching the schema (use null for unknown):
{
  "parties": {"landlord": str, "tenant": str},
  "premises_address": str,
  "rentable_sqft": int|null,
  "base_rent_psf": float|null,
  "base_rent_total_monthly": float|null,
  "term_start": "YYYY-MM-DD"|null,
  "term_end": "YYYY-MM-DD"|null,
  "renewal_options": [str],
  "escalations": str|null,
  "operating_expense_treatment": str|null,
  "free_rent_months": int,
  "tenant_improvement_allowance_usd": float|null,
  "exclusive_use_clause": str|null,
  "co_tenancy_clause": str|null,
  "early_termination_rights": str|null,
  "notable_clauses": [str]
}

Rules:
- NEVER guess. Use null when not in the document.
- Preserve dollar amounts and dates verbatim from the document.
- "notable_clauses": flag anything unusual (relocation right, COFR cap,
  radius restriction, kick-out). Keep each note short.
"""


@retry(stop=stop_after_attempt(2), wait=wait_exponential(min=1, max=4))
def extract_from_pdf(pdf_path: Path, *, api_key: str | None = None) -> LeaseAbstract:
    api_key = api_key or os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        raise RuntimeError("ANTHROPIC_API_KEY not set")

    reader = PdfReader(str(pdf_path))
    full_text = "\n".join(p.extract_text() or "" for p in reader.pages)

    client = anthropic.Anthropic(api_key=api_key)
    resp = client.messages.create(
        model=MODEL, max_tokens=2500,
        system=[{"type": "text", "text": PROMPT, "cache_control": {"type": "ephemeral"}}],
        messages=[{"role": "user", "content": full_text[:60_000]}],
    )
    text = resp.content[0].text.strip()
    if text.startswith("```"):
        text = text.strip("`").lstrip("json").strip()
    data = json.loads(text)
    return LeaseAbstract(
        parties=dict(data.get("parties", {}) or {}),
        premises_address=str(data.get("premises_address", "")),
        rentable_sqft=data.get("rentable_sqft"),
        base_rent_psf=data.get("base_rent_psf"),
        base_rent_total_monthly=data.get("base_rent_total_monthly"),
        term_start=data.get("term_start"),
        term_end=data.get("term_end"),
        renewal_options=list(data.get("renewal_options", []) or []),
        escalations=data.get("escalations"),
        operating_expense_treatment=data.get("operating_expense_treatment"),
        free_rent_months=int(data.get("free_rent_months") or 0),
        tenant_improvement_allowance_usd=data.get("tenant_improvement_allowance_usd"),
        exclusive_use_clause=data.get("exclusive_use_clause"),
        co_tenancy_clause=data.get("co_tenancy_clause"),
        early_termination_rights=data.get("early_termination_rights"),
        notable_clauses=list(data.get("notable_clauses", []) or []),
    )
