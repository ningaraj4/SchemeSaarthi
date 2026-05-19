from __future__ import annotations

import hashlib
import json
import logging
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import requests
from bs4 import BeautifulSoup

DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-IN,en;q=0.9",
}

logger = logging.getLogger("scheme_importer")


# ---------------------------------------------------------------------------
# Models
# ---------------------------------------------------------------------------

@dataclass
class ImportSource:
    ministry_id: str
    ministry_name: str
    scope: str
    import_type: str           # static_definition | list_page | api
    enabled: bool
    watch_target_ids: list[str]
    # list_page fields
    source_url: str = ""
    list_selector: str = ""
    name_selector: str = ""
    link_selector: str = ""
    ministry_column_index: int = 1
    category_column_index: int = 2
    application_url_default: str = ""
    scheme_id_prefix: str = ""
    # static_definition fields
    raw_schemes: list[dict] = field(default_factory=list)
    source: str = ""

    @classmethod
    def from_dict(cls, d: dict) -> "ImportSource":
        return cls(
            ministry_id=d["ministry_id"],
            ministry_name=d["ministry_name"],
            scope=d.get("scope", "central"),
            import_type=d.get("import_type", "static_definition"),
            enabled=d.get("enabled", True),
            watch_target_ids=d.get("watch_target_ids", []),
            source_url=d.get("source_url", ""),
            list_selector=d.get("list_selector", "table tbody tr"),
            name_selector=d.get("name_selector", "td:nth-child(1)"),
            link_selector=d.get("link_selector", "td:nth-child(1) a"),
            ministry_column_index=d.get("ministry_column_index", 1),
            category_column_index=d.get("category_column_index", 2),
            application_url_default=d.get("application_url_default", ""),
            scheme_id_prefix=d.get("scheme_id_prefix", ""),
            raw_schemes=d.get("schemes", []),
            source=d.get("source", ""),
        )


@dataclass
class SchemeRecord:
    scheme_id: str
    scheme_name: str
    ministry: str
    ministry_id: str
    scope: str
    detail_url: str
    application_url: str
    aliases: list[str]
    benefits: str
    eligibility: dict
    documents_required: list[str]
    watch_target_ids: list[str]
    source: str

    def to_dict(self) -> dict:
        return {
            "scheme_id": self.scheme_id,
            "scheme_name": self.scheme_name,
            "ministry": self.ministry,
            "ministry_id": self.ministry_id,
            "scope": self.scope,
            "detail_url": self.detail_url,
            "application_url": self.application_url,
            "aliases": self.aliases,
            "benefits": self.benefits,
            "eligibility": self.eligibility,
            "documents_required": self.documents_required,
            "watch_target_ids": self.watch_target_ids,
            "source": self.source,
        }


# ---------------------------------------------------------------------------
# Fetcher
# ---------------------------------------------------------------------------

def fetch_html(url: str, timeout: int = 20) -> str:
    resp = requests.get(url, headers=DEFAULT_HEADERS, timeout=timeout)
    resp.raise_for_status()
    if not resp.encoding:
        resp.encoding = resp.apparent_encoding
    return resp.text


# ---------------------------------------------------------------------------
# Parsers
# ---------------------------------------------------------------------------

def _slug(text: str) -> str:
    text = text.lower().strip()
    text = re.sub(r"[^a-z0-9]+", "-", text)
    return text[:80].strip("-")


def _fingerprint(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()[:12]


def parse_static_definition(src: ImportSource) -> list[SchemeRecord]:
    records = []
    for raw in src.raw_schemes:
        records.append(SchemeRecord(
            scheme_id=raw.get("scheme_id") or _slug(raw.get("scheme_name", "unknown")),
            scheme_name=raw.get("scheme_name", ""),
            ministry=src.ministry_name,
            ministry_id=src.ministry_id,
            scope=src.scope,
            detail_url=raw.get("detail_url", ""),
            application_url=raw.get("application_url", ""),
            aliases=raw.get("aliases", []),
            benefits=raw.get("benefits", ""),
            eligibility=raw.get("eligibility", {}),
            documents_required=raw.get("documents_required", []),
            watch_target_ids=src.watch_target_ids,
            source=raw.get("source", src.source),
        ))
    return records


def parse_list_page(src: ImportSource) -> list[SchemeRecord]:
    logger.info("[%s] Fetching list page: %s", src.ministry_id, src.source_url)
    try:
        html = fetch_html(src.source_url)
    except Exception as exc:
        logger.warning("[%s] Failed to fetch list page: %s", src.ministry_id, exc)
        return []

    soup = BeautifulSoup(html, "html.parser")
    rows = soup.select(src.list_selector)
    if not rows:
        logger.warning("[%s] list_selector '%s' matched 0 nodes.", src.ministry_id, src.list_selector)
        return []

    records: list[SchemeRecord] = []
    seen: set[str] = set()

    for row in rows:
        # Extract name
        name_node = row.select_one(src.name_selector) if src.name_selector else None
        name = (name_node.get_text(strip=True) if name_node else row.get_text(strip=True)).strip()
        if not name or len(name) < 4:
            continue

        # Extract link
        link_node = row.select_one(src.link_selector) if src.link_selector else None
        href = (link_node.get("href") or "") if link_node else ""
        if href and not href.startswith("http"):
            base = src.source_url.rstrip("/").rsplit("/", 1)[0]
            href = base + "/" + href.lstrip("/")

        # Extract ministry column
        cells = row.select("td")
        scraped_ministry = cells[src.ministry_column_index].get_text(strip=True) if len(cells) > src.ministry_column_index else src.ministry_name
        category = cells[src.category_column_index].get_text(strip=True) if len(cells) > src.category_column_index else ""

        prefix = src.scheme_id_prefix
        raw_id = f"{prefix}-{_slug(name)}-{_fingerprint(name)}" if prefix else f"{_slug(name)}-{_fingerprint(name)}"
        if raw_id in seen:
            continue
        seen.add(raw_id)

        eligibility: dict[str, Any] = {"states": ["all"], "description": f"Category: {category}".strip(": ")}
        if category:
            cat_lower = category.lower()
            cats = []
            for c in ["SC", "ST", "OBC", "General", "EWS", "Minority"]:
                if c.lower() in cat_lower:
                    cats.append(c)
            if cats:
                eligibility["caste_categories"] = cats

        records.append(SchemeRecord(
            scheme_id=raw_id,
            scheme_name=name,
            ministry=scraped_ministry or src.ministry_name,
            ministry_id=src.ministry_id,
            scope=src.scope,
            detail_url=href or src.source_url,
            application_url=href or src.application_url_default,
            aliases=[],
            benefits=f"Scholarship/benefit for {category} category students." if category else "",
            eligibility=eligibility,
            documents_required=["Aadhaar Card", "Income certificate", "Previous marks card", "Bank passbook"],
            watch_target_ids=src.watch_target_ids,
            source=src.source or src.source_url,
        ))

    logger.info("[%s] Parsed %d schemes from list page.", src.ministry_id, len(records))
    return records


# ---------------------------------------------------------------------------
# Importer orchestrator
# ---------------------------------------------------------------------------

def load_import_sources(path: Path) -> list[ImportSource]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    return [ImportSource.from_dict(item) for item in raw]


def run_import(
    import_sources_path: Path,
    output_path: Path,
    dry_run: bool = False,
) -> list[SchemeRecord]:
    from datetime import datetime, timezone

    sources = load_import_sources(import_sources_path)
    all_records: list[SchemeRecord] = []

    for src in sources:
        if not src.enabled:
            logger.info("[%s] Skipped (disabled).", src.ministry_id)
            continue

        if src.import_type == "static_definition":
            records = parse_static_definition(src)
        elif src.import_type == "list_page":
            records = parse_list_page(src)
        else:
            logger.warning("[%s] Unknown import_type '%s'. Skipping.", src.ministry_id, src.import_type)
            continue

        logger.info("[%s] %d schemes collected.", src.ministry_id, len(records))
        all_records.extend(records)

    payload = {
        "generated_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        "scheme_count": len(all_records),
        "schemes": [r.to_dict() for r in all_records],
    }

    if dry_run:
        logger.info("Dry run — not writing to disk. Total schemes: %d", len(all_records))
    else:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        logger.info("Written %d schemes to %s", len(all_records), output_path)

    return all_records
