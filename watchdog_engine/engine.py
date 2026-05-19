from __future__ import annotations

import hashlib
import json
import logging
import re
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urljoin

from bs4 import BeautifulSoup

from watchdog_engine.api import CoreSyncClient
from watchdog_engine.config import save_state
from watchdog_engine.fetchers import fetch_html
from watchdog_engine.models import (
    NoticeItem,
    OpenApplicationRecord,
    TargetConfig,
    TargetRunResult,
    TimelineEvent,
)


DATE_PATTERNS = (
    re.compile(r"\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b"),
    re.compile(r"\b\d{1,2}\.\d{1,2}\.\d{2,4}\b"),
    re.compile(
        r"\b\d{1,2}(?:st|nd|rd|th)?\s+"
        r"(?:Jan|January|Feb|February|Mar|March|Apr|April|May|Jun|June|Jul|July|"
        r"Aug|August|Sep|September|Oct|October|Nov|November|Dec|December)"
        r"\s+\d{4}\b",
        re.IGNORECASE,
    ),
    re.compile(
        r"\b(?:Jan|January|Feb|February|Mar|March|Apr|April|May|Jun|June|Jul|July|"
        r"Aug|August|Sep|September|Oct|October|Nov|November|Dec|December)"
        r"\s+\d{1,2},\s+\d{4}\b",
        re.IGNORECASE,
    ),
)


class WatchdogEngine:
    def __init__(
        self,
        *,
        targets: list[TargetConfig],
        state: dict,
        state_path,
        open_applications_output_path,
        scheme_registry_input_path,
        enriched_schemes_output_path,
        timeline_events_output_path,
        platform_export_output_path,
        sync_client: CoreSyncClient,
    ) -> None:
        self.targets = targets
        self.state = state
        self.state_path = state_path
        self.open_applications_output_path = Path(open_applications_output_path)
        self.scheme_registry_input_path = Path(scheme_registry_input_path)
        self.enriched_schemes_output_path = Path(enriched_schemes_output_path)
        self.timeline_events_output_path = Path(timeline_events_output_path)
        self.platform_export_output_path = Path(platform_export_output_path)
        self.sync_client = sync_client
        self.logger = logging.getLogger("watchdog")

    def run_cycle(
        self,
        *,
        dry_run: bool = False,
        silent_bootstrap: bool = False,
    ) -> list[TargetRunResult]:
        results: list[TargetRunResult] = []
        open_application_snapshot: list[dict] = []
        cycle_events: list[dict] = []

        for target in self.targets:
            if not target.is_active:
                continue

            if target.delivery_mode == "open_application":
                result, exported_records, target_events = self._run_open_application_target(
                    target=target,
                    dry_run=dry_run,
                    silent_bootstrap=silent_bootstrap,
                )
                results.append(result)
                open_application_snapshot.append(
                    {
                        "target_id": target.id,
                        "target_name": target.name,
                        "ministry": target.ministry,
                        "source_url": target.url,
                        "records": [serialize_open_record(record) for record in exported_records],
                    }
                )
                cycle_events.extend(target_events)
            else:
                result, target_events = self._run_notice_target(
                    target=target,
                    dry_run=dry_run,
                    silent_bootstrap=silent_bootstrap,
                )
                results.append(result)
                cycle_events.extend(target_events)

        timeline_history = self._save_timeline_history(cycle_events)
        self._save_open_applications_snapshot(open_application_snapshot)
        enriched_snapshot = self._save_enriched_schemes_snapshot(open_application_snapshot, timeline_history)
        self._save_platform_export(enriched_snapshot, open_application_snapshot, timeline_history)
        save_state(self.state_path, self.state)
        return results

    def _run_notice_target(
        self,
        *,
        target: TargetConfig,
        dry_run: bool,
        silent_bootstrap: bool,
    ) -> tuple[TargetRunResult, list[dict]]:
        checked_at = utcnow_iso()
        target_state = self.state.setdefault(target.id, {})

        try:
            html = fetch_html(target)
            page_hash = fingerprint_text(normalize_whitespace(html))
            previous_hash = target_state.get("last_page_hash")
            page_changed = page_hash != previous_hash

            notices, warnings = extract_notices(html, target)

            seen_hashes = list(target_state.get("seen_item_hashes", []))
            seen_set = set(seen_hashes)
            first_observation = not seen_hashes
            new_notices = [notice for notice in notices if notice.fingerprint not in seen_set]
            emitted_notice_hashes = list(target_state.get("emitted_notice_event_hashes", []))
            emitted_notice_set = set(emitted_notice_hashes)

            timeline_events: list[dict] = []
            if not (silent_bootstrap and first_observation):
                for notice in new_notices:
                    if notice.fingerprint in emitted_notice_set:
                        continue
                    timeline_events.append(build_notice_timeline_event(target, notice, checked_at))
                    emitted_notice_hashes.append(notice.fingerprint)
                    emitted_notice_set.add(notice.fingerprint)

            delivered_notice_count = 0

            if silent_bootstrap and first_observation:
                delivered_notices = new_notices
                if new_notices:
                    warnings.append("Bootstrap mode recorded existing notices without syncing them.")
            else:
                delivered_notices = []
                for notice in new_notices:
                    if self.sync_client.publish_notice(
                        target=target,
                        notice=notice,
                        fetched_at=checked_at,
                        page_hash=page_hash,
                        dry_run=dry_run,
                    ):
                        delivered_notices.append(notice)
                delivered_notice_count = len(delivered_notices)
                if delivered_notice_count < len(new_notices):
                    warnings.append("Some notices were not marked as delivered and will be retried next cycle.")

            seen_hashes.extend(notice.fingerprint for notice in delivered_notices)

            target_state.update(
                {
                    "last_checked_at": checked_at,
                    "last_success_at": checked_at,
                    "last_page_hash": page_hash,
                    "last_notice_count": len(notices),
                    "last_error": None,
                    "seen_item_hashes": seen_hashes[-500:],
                    "emitted_notice_event_hashes": emitted_notice_hashes[-500:],
                }
            )

            return (
                TargetRunResult(
                    target_id=target.id,
                    target_name=target.name,
                    checked_at=checked_at,
                    success=True,
                    page_changed=page_changed,
                    new_notice_count=len(new_notices),
                    delivered_notice_count=delivered_notice_count,
                    warnings=warnings,
                ),
                timeline_events,
            )
        except Exception as exc:
            target_state.update(
                {
                    "last_checked_at": checked_at,
                    "last_error": str(exc),
                }
            )
            return (
                TargetRunResult(
                    target_id=target.id,
                    target_name=target.name,
                    checked_at=checked_at,
                    success=False,
                    page_changed=False,
                    new_notice_count=0,
                    delivered_notice_count=0,
                    error=str(exc),
                ),
                [],
            )

    def _run_open_application_target(
        self,
        *,
        target: TargetConfig,
        dry_run: bool,
        silent_bootstrap: bool,
    ) -> tuple[TargetRunResult, list[OpenApplicationRecord], list[dict]]:
        checked_at = utcnow_iso()
        target_state = self.state.setdefault(target.id, {})

        try:
            html = fetch_html(target)
            page_hash = fingerprint_text(normalize_whitespace(html))
            previous_hash = target_state.get("last_page_hash")
            page_changed = page_hash != previous_hash

            records, warnings = extract_open_application_records(html, target)
            snapshot_hash = fingerprint_text(
                json.dumps(
                    [
                        {
                            "title": record.title,
                            "application_url": record.application_url,
                            "status": record.status,
                            "summary": record.summary,
                        }
                        for record in records
                    ],
                    ensure_ascii=False,
                    sort_keys=True,
                )
            )

            first_observation = target_state.get("last_snapshot_hash") is None
            delivered = False

            if silent_bootstrap and first_observation:
                if records:
                    warnings.append("Bootstrap mode recorded existing open-application records without syncing them.")
                delivered = True
            elif snapshot_hash != target_state.get("last_snapshot_hash"):
                delivered = self.sync_client.publish_open_applications(
                    target=target,
                    records=records,
                    fetched_at=checked_at,
                    page_hash=page_hash,
                    dry_run=dry_run,
                )
                if not delivered:
                    warnings.append("Open-application snapshot was not delivered and will be retried next cycle.")
            else:
                delivered = True

            previous_records = target_state.get("last_open_records", {})
            if not isinstance(previous_records, dict):
                previous_records = {}

            current_records = {record.fingerprint: serialize_open_record(record) for record in records}
            timeline_events: list[dict] = []

            if not (silent_bootstrap and first_observation):
                previous_keys = set(previous_records)
                current_keys = set(current_records)

                for fingerprint in sorted(current_keys - previous_keys):
                    timeline_events.append(
                        build_application_timeline_event(
                            event_type="application_opened",
                            target=target,
                            record=current_records[fingerprint],
                            occurred_at=checked_at,
                        )
                    )

                for fingerprint in sorted(previous_keys - current_keys):
                    timeline_events.append(
                        build_application_timeline_event(
                            event_type="application_closed",
                            target=target,
                            record=previous_records[fingerprint],
                            occurred_at=checked_at,
                        )
                    )

            if delivered:
                target_state["last_snapshot_hash"] = snapshot_hash

            target_state.update(
                {
                    "last_checked_at": checked_at,
                    "last_success_at": checked_at,
                    "last_page_hash": page_hash,
                    "last_open_application_count": len(records),
                    "last_error": None,
                    "last_open_records": current_records,
                }
            )

            return (
                TargetRunResult(
                    target_id=target.id,
                    target_name=target.name,
                    checked_at=checked_at,
                    success=True,
                    page_changed=page_changed,
                    new_notice_count=0,
                    delivered_notice_count=0,
                    current_open_application_count=len(records),
                    warnings=warnings,
                ),
                records,
                timeline_events,
            )
        except Exception as exc:
            target_state.update(
                {
                    "last_checked_at": checked_at,
                    "last_error": str(exc),
                }
            )
            return (
                TargetRunResult(
                    target_id=target.id,
                    target_name=target.name,
                    checked_at=checked_at,
                    success=False,
                    page_changed=False,
                    new_notice_count=0,
                    delivered_notice_count=0,
                    current_open_application_count=0,
                    error=str(exc),
                ),
                [],
                [],
            )

    def _save_open_applications_snapshot(self, snapshot: list[dict]) -> None:
        self.open_applications_output_path.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "generated_at": utcnow_iso(),
            "targets": snapshot,
        }
        self.open_applications_output_path.write_text(
            json.dumps(payload, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )

    def _save_timeline_history(self, cycle_events: list[dict]) -> dict:
        existing = load_timeline_history(self.timeline_events_output_path)
        events_by_id = {event["event_id"]: event for event in existing.get("events", [])}

        for event in cycle_events:
            events_by_id[event["event_id"]] = event

        all_events = sorted(
            events_by_id.values(),
            key=lambda item: (item.get("occurred_at", ""), item.get("event_id", "")),
        )[-5000:]

        payload = {
            "generated_at": utcnow_iso(),
            "event_count": len(all_events),
            "events": all_events,
        }
        self.timeline_events_output_path.parent.mkdir(parents=True, exist_ok=True)
        self.timeline_events_output_path.write_text(
            json.dumps(payload, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        return payload

    def _save_enriched_schemes_snapshot(
        self,
        open_application_snapshot: list[dict],
        timeline_history: dict,
    ) -> dict:
        registry = load_scheme_registry(self.scheme_registry_input_path)
        enriched = enrich_scheme_registry(registry, open_application_snapshot, timeline_history)

        self.enriched_schemes_output_path.parent.mkdir(parents=True, exist_ok=True)
        self.enriched_schemes_output_path.write_text(
            json.dumps(enriched, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        return enriched

    def _save_platform_export(
        self,
        enriched_snapshot: dict,
        open_application_snapshot: list[dict],
        timeline_history: dict,
    ) -> None:
        payload = build_platform_export(enriched_snapshot, open_application_snapshot, timeline_history)
        self.platform_export_output_path.parent.mkdir(parents=True, exist_ok=True)
        self.platform_export_output_path.write_text(
            json.dumps(payload, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )


def extract_notices(html: str, target: TargetConfig) -> tuple[list[NoticeItem], list[str]]:
    container, warnings = build_container(html, target)

    if target.item_selector:
        candidate_nodes = container.select(target.item_selector)
        if not candidate_nodes:
            warnings.append(
                f"Selector '{target.item_selector}' returned no child items. Falling back to container text."
            )
    else:
        candidate_nodes = [container]

    notices: list[NoticeItem] = []
    fingerprints_seen: set[str] = set()

    for node in candidate_nodes or [container]:
        text = normalize_whitespace(node.get_text(separator=" ", strip=True))
        if len(text) < target.min_text_length:
            continue

        matched_keywords = match_keywords(text, target.keywords)
        if target.keywords and not matched_keywords:
            continue

        source_url = extract_source_url(node, target)
        fingerprint = fingerprint_text(f"{text}|{source_url}")
        if fingerprint in fingerprints_seen:
            continue

        fingerprints_seen.add(fingerprint)
        notices.append(
            NoticeItem(
                text=text,
                source_url=source_url,
                fingerprint=fingerprint,
                detected_dates=extract_dates(text),
                matched_keywords=matched_keywords,
            )
        )

    if notices:
        return notices, warnings

    fallback_text = normalize_whitespace(container.get_text(separator=" ", strip=True))
    matched_keywords = match_keywords(fallback_text, target.keywords)

    if fallback_text and (not target.keywords or matched_keywords):
        notices.append(
            NoticeItem(
                text=fallback_text,
                source_url=target.url,
                fingerprint=fingerprint_text(f"{fallback_text}|{target.url}"),
                detected_dates=extract_dates(fallback_text),
                matched_keywords=matched_keywords,
            )
        )

    return notices, warnings


def extract_open_application_records(
    html: str,
    target: TargetConfig,
) -> tuple[list[OpenApplicationRecord], list[str]]:
    container, warnings = build_container(html, target)

    if target.item_selector:
        candidate_nodes = container.select(target.item_selector)
        if not candidate_nodes:
            warnings.append(
                f"Selector '{target.item_selector}' returned no child items. Falling back to container text."
            )
    else:
        candidate_nodes = [container]

    records_by_url: dict[str, OpenApplicationRecord] = {}
    fingerprints_seen: set[str] = set()

    for node in candidate_nodes or [container]:
        text = normalize_whitespace(node.get_text(separator=" ", strip=True))
        if len(text) < target.min_text_length:
            continue

        matched_keywords = match_keywords(text, target.keywords)
        if target.keywords and not matched_keywords:
            continue

        title = extract_title(node, text, target)
        summary = extract_summary(node, text, target)
        application_url = extract_application_url(node, target)
        source_url = extract_source_url(node, target)
        status = infer_status(text, target)

        if status != "open":
            continue

        fingerprint = fingerprint_text(f"{title}|{application_url}|{summary}")
        if fingerprint in fingerprints_seen:
            continue

        record = OpenApplicationRecord(
            title=title,
            summary=summary,
            application_url=application_url,
            source_url=source_url,
            fingerprint=fingerprint,
            status=status,
            record_kind=target.record_kind,
            detected_dates=extract_dates(text),
            matched_keywords=matched_keywords,
        )
        fingerprints_seen.add(fingerprint)

        existing = records_by_url.get(application_url)
        if existing is None or record_quality_score(record) > record_quality_score(existing):
            records_by_url[application_url] = record

    return list(records_by_url.values()), warnings


def build_container(html: str, target: TargetConfig):
    soup = BeautifulSoup(html, "html.parser")
    warnings: list[str] = []
    container = soup.select_one(target.container_selector) if target.container_selector else None

    if container is None:
        warnings.append(
            f"Could not find selector '{target.container_selector}'. Falling back to the full page body."
        )
        container = soup.body or soup

    for selector in target.remove_selectors:
        for node in container.select(selector):
            node.decompose()

    return container, warnings


def extract_title(node, text: str, target: TargetConfig) -> str:
    if target.title_selector:
        selected = node.select_one(target.title_selector)
        if selected:
            selected_text = normalize_whitespace(selected.get_text(separator=" ", strip=True))
            if selected_text:
                return selected_text

    primary_link = find_primary_link(node, target)
    if primary_link:
        link_text = normalize_whitespace(primary_link.get_text(separator=" ", strip=True))
        if is_meaningful_link_text(link_text):
            return link_text

    return derive_title(text)


def extract_summary(node, text: str, target: TargetConfig) -> str:
    if target.summary_selector:
        selected = node.select_one(target.summary_selector)
        if selected:
            selected_text = normalize_whitespace(selected.get_text(separator=" ", strip=True))
            if selected_text:
                return selected_text
    return text


def extract_application_url(node, target: TargetConfig) -> str:
    selected = find_primary_link(node, target, target.application_url_selector)
    if selected and selected.get("href"):
        return urljoin(target.url, selected["href"])
    return extract_source_url(node, target)


def extract_source_url(node, target: TargetConfig) -> str:
    link = find_primary_link(node, target, target.link_selector)

    if link and link.get("href"):
        return urljoin(target.url, link["href"])
    return target.url


def find_primary_link(node, target: TargetConfig, selector: str | None = None):
    if getattr(node, "name", None) == "a" and node.get("href"):
        return node

    if selector:
        selected = node.select_one(selector)
        if selected and selected.get("href"):
            return selected

    if target.link_selector:
        selected = node.select_one(target.link_selector)
        if selected and selected.get("href"):
            return selected

    return node.find("a", href=True)


def infer_status(text: str, target: TargetConfig) -> str:
    if target.always_open:
        return "open"

    lowered = text.casefold()
    closed_matches = [keyword for keyword in target.closed_keywords if keyword.casefold() in lowered]
    if closed_matches:
        return "closed"

    open_matches = [keyword for keyword in target.open_keywords if keyword.casefold() in lowered]
    if open_matches:
        return "open"

    if not target.open_keywords and target.delivery_mode == "open_application":
        return "open"

    return "unknown"


def match_keywords(text: str, keywords: list[str]) -> list[str]:
    if not keywords:
        return []

    lowered = text.casefold()
    return [keyword for keyword in keywords if keyword.casefold() in lowered]


def extract_dates(text: str) -> list[str]:
    matches: list[str] = []
    for pattern in DATE_PATTERNS:
        matches.extend(pattern.findall(text))

    deduped: list[str] = []
    seen: set[str] = set()
    for match in matches:
        normalized = match.strip()
        if normalized.casefold() in seen:
            continue
        seen.add(normalized.casefold())
        deduped.append(normalized)
    return deduped


def derive_title(text: str) -> str:
    text = normalize_whitespace(text)
    if not text:
        return "Untitled Application Record"

    for delimiter in (".", ":", "|"):
        if delimiter in text:
            head = text.split(delimiter, 1)[0].strip()
            if 4 <= len(head) <= 140:
                return head

    return text[:140].strip()


def is_meaningful_link_text(text: str) -> bool:
    normalized = normalize_whitespace(text)
    if len(normalized) < 4:
        return False
    return normalized.casefold() not in {"click here", "view more", "login", "home"}


def record_quality_score(record: OpenApplicationRecord) -> int:
    score = len(record.title) + (len(record.matched_keywords) * 10)
    if record.title.casefold() in {"apply now", "apply now!", "login", "click here", "view more"}:
        score -= 20
    if record.application_url == record.source_url:
        score += 5
    return score


def load_scheme_registry(path: Path) -> dict:
    if not path.exists():
        return {"generated_at": None, "schemes": []}

    raw = path.read_text(encoding="utf-8").strip()
    if not raw:
        return {"generated_at": None, "schemes": []}

    data = json.loads(raw)
    if isinstance(data, list):
        return {"generated_at": None, "schemes": data}
    if not isinstance(data, dict):
        return {"generated_at": None, "schemes": []}
    data.setdefault("schemes", [])
    return data


def load_timeline_history(path: Path) -> dict:
    if not path.exists():
        return {"generated_at": None, "event_count": 0, "events": []}

    raw = path.read_text(encoding="utf-8").strip()
    if not raw:
        return {"generated_at": None, "event_count": 0, "events": []}

    data = json.loads(raw)
    if not isinstance(data, dict):
        return {"generated_at": None, "event_count": 0, "events": []}
    data.setdefault("events", [])
    data.setdefault("event_count", len(data["events"]))
    return data


def enrich_scheme_registry(registry: dict, open_application_snapshot: list[dict], timeline_history: dict) -> dict:
    all_open_records = []
    open_by_url: dict[str, dict] = {}
    open_by_title: dict[str, list[dict]] = {}

    for target in open_application_snapshot:
        for record in target.get("records", []):
            enriched_record = dict(record)
            enriched_record["target_id"] = target.get("target_id")
            enriched_record["target_name"] = target.get("target_name")
            enriched_record["ministry"] = target.get("ministry")
            all_open_records.append(enriched_record)
            normalized_url = normalize_url(record.get("application_url", ""))
            if normalized_url:
                open_by_url[normalized_url] = enriched_record
            normalized_title = normalize_text(record.get("title", ""))
            if normalized_title:
                open_by_title.setdefault(normalized_title, []).append(enriched_record)

    timeline_by_url: dict[str, list[dict]] = {}
    timeline_by_title: dict[str, list[dict]] = {}
    for event in timeline_history.get("events", []):
        record = event.get("record", {})
        normalized_url = normalize_url(record.get("application_url", ""))
        if normalized_url:
            timeline_by_url.setdefault(normalized_url, []).append(event)
        normalized_title = normalize_text(record.get("title", ""))
        if normalized_title:
            timeline_by_title.setdefault(normalized_title, []).append(event)

    enriched_schemes = []
    matched_fingerprints: set[str] = set()

    for scheme in registry.get("schemes", []):
        scheme_name = scheme.get("scheme_name") or scheme.get("title") or ""
        aliases = scheme.get("aliases", [])
        if not isinstance(aliases, list):
            aliases = []

        match = None
        application_url = scheme.get("application_url") or ""
        if application_url:
            match = open_by_url.get(normalize_url(application_url))

        status_match_rule = None
        if match:
            status_match_rule = "application_url"

        if match is None:
            possible_titles = [scheme_name, *aliases]
            for title in possible_titles:
                matches = open_by_title.get(normalize_text(title))
                if matches:
                    match = matches[0]
                    status_match_rule = "title_alias"
                    break

        relevant_events = collect_scheme_timeline_events(
            scheme_name=scheme_name,
            aliases=aliases,
            application_url=application_url,
            timeline_by_url=timeline_by_url,
            timeline_by_title=timeline_by_title,
        )
        recent_status_events = serialize_recent_status_events(relevant_events)
        latest_status_event = relevant_events[-1] if relevant_events else None

        enriched_scheme = dict(scheme)
        if match:
            enriched_scheme["current_status"] = "open"
            enriched_scheme["current_application_url"] = match.get("application_url")
            enriched_scheme["status_source_url"] = match.get("source_url")
            enriched_scheme["status_target_id"] = match.get("target_id")
            enriched_scheme["status_match_rule"] = status_match_rule
            enriched_scheme["matched_open_record"] = {
                "title": match.get("title"),
                "summary": match.get("summary"),
                "detected_dates": match.get("detected_dates", []),
            }
            if match.get("fingerprint"):
                matched_fingerprints.add(match["fingerprint"])
        elif latest_status_event and latest_status_event.get("event_type") == "application_closed":
            enriched_scheme["current_status"] = "closed"
            enriched_scheme["current_application_url"] = scheme.get("application_url")
            enriched_scheme["status_source_url"] = (
                latest_status_event.get("record", {}).get("source_url")
                or scheme.get("detail_url")
                or scheme.get("source_url")
            )
            enriched_scheme["status_target_id"] = latest_status_event.get("target_id")
            enriched_scheme["status_match_rule"] = "timeline_event"
        else:
            enriched_scheme["current_status"] = scheme.get("current_status", "unknown")
            enriched_scheme["current_application_url"] = scheme.get("application_url")
            enriched_scheme["status_source_url"] = scheme.get("detail_url") or scheme.get("source_url")
            enriched_scheme["status_target_id"] = None
            enriched_scheme["status_match_rule"] = None

        if recent_status_events:
            enriched_scheme["recent_status_events"] = recent_status_events
            enriched_scheme["last_status_event"] = recent_status_events[-1]

        enriched_schemes.append(enriched_scheme)

    unmatched_open_records = [
        record for record in all_open_records if record.get("fingerprint") not in matched_fingerprints
    ]

    return {
        "generated_at": utcnow_iso(),
        "registry_generated_at": registry.get("generated_at"),
        "scheme_count": len(enriched_schemes),
        "open_scheme_count": sum(1 for scheme in enriched_schemes if scheme.get("current_status") == "open"),
        "closed_scheme_count": sum(1 for scheme in enriched_schemes if scheme.get("current_status") == "closed"),
        "schemes": enriched_schemes,
        "unmatched_open_application_records": unmatched_open_records,
    }


def build_platform_export(
    enriched_snapshot: dict,
    open_application_snapshot: list[dict],
    timeline_history: dict,
) -> dict:
    schemes = enriched_snapshot.get("schemes", [])
    return {
        "generated_at": utcnow_iso(),
        "feed_version": 1,
        "registry_generated_at": enriched_snapshot.get("registry_generated_at"),
        "scheme_count": enriched_snapshot.get("scheme_count", len(schemes)),
        "open_scheme_count": enriched_snapshot.get("open_scheme_count", 0),
        "closed_scheme_count": enriched_snapshot.get("closed_scheme_count", 0),
        "timeline_event_count": timeline_history.get("event_count", 0),
        "ministry_summary": build_ministry_summary(schemes),
        "schemes": schemes,
        "timeline_events": timeline_history.get("events", []),
        "open_application_targets": open_application_snapshot,
        "unmatched_open_application_records": enriched_snapshot.get("unmatched_open_application_records", []),
    }


def build_ministry_summary(schemes: list[dict]) -> list[dict]:
    ministries: dict[str, dict] = {}

    for scheme in schemes:
        ministry = normalize_whitespace(str(scheme.get("ministry") or "Unknown Ministry"))
        bucket = ministries.setdefault(
            ministry,
            {
                "ministry": ministry,
                "scheme_count": 0,
                "open_scheme_count": 0,
                "closed_scheme_count": 0,
            },
        )
        bucket["scheme_count"] += 1
        if scheme.get("current_status") == "open":
            bucket["open_scheme_count"] += 1
        if scheme.get("current_status") == "closed":
            bucket["closed_scheme_count"] += 1

    return sorted(ministries.values(), key=lambda item: item["ministry"].casefold())


def collect_scheme_timeline_events(
    *,
    scheme_name: str,
    aliases: list[str],
    application_url: str,
    timeline_by_url: dict[str, list[dict]],
    timeline_by_title: dict[str, list[dict]],
) -> list[dict]:
    matched: dict[str, dict] = {}

    if application_url:
        for event in timeline_by_url.get(normalize_url(application_url), []):
            matched[event["event_id"]] = event

    for title in [scheme_name, *aliases]:
        normalized_title = normalize_text(title)
        if not normalized_title:
            continue
        for event in timeline_by_title.get(normalized_title, []):
            matched[event["event_id"]] = event

    return sorted(
        matched.values(),
        key=lambda item: (item.get("occurred_at", ""), item.get("event_id", "")),
    )


def serialize_recent_status_events(events: list[dict]) -> list[dict]:
    serialized = []
    for event in events[-10:]:
        record = event.get("record", {})
        serialized.append(
            {
                "event_type": event.get("event_type"),
                "occurred_at": event.get("occurred_at"),
                "target_id": event.get("target_id"),
                "target_name": event.get("target_name"),
                "ministry": event.get("ministry"),
                "title": record.get("title"),
                "application_url": record.get("application_url"),
                "source_url": record.get("source_url"),
                "detected_dates": record.get("detected_dates", []),
            }
        )
    return serialized


def serialize_open_record(record: OpenApplicationRecord) -> dict:
    return {
        "title": record.title,
        "summary": record.summary,
        "application_url": record.application_url,
        "source_url": record.source_url,
        "fingerprint": record.fingerprint,
        "status": record.status,
        "record_kind": record.record_kind,
        "detected_dates": record.detected_dates,
        "matched_keywords": record.matched_keywords,
    }


def build_notice_timeline_event(target: TargetConfig, notice: NoticeItem, occurred_at: str) -> dict:
    record = {
        "title": derive_title(notice.text),
        "summary": notice.text,
        "application_url": None,
        "source_url": notice.source_url,
        "fingerprint": notice.fingerprint,
        "status": None,
        "record_kind": "notice",
        "detected_dates": notice.detected_dates,
        "matched_keywords": notice.matched_keywords,
    }
    event = TimelineEvent(
        event_id=fingerprint_text(f"notice_detected|{target.id}|{notice.fingerprint}|{occurred_at}"),
        event_type="notice_detected",
        occurred_at=occurred_at,
        target_id=target.id,
        target_name=target.name,
        ministry=target.ministry,
        record=record,
    )
    return serialize_timeline_event(event)


def build_application_timeline_event(
    *,
    event_type: str,
    target: TargetConfig,
    record: dict,
    occurred_at: str,
) -> dict:
    event = TimelineEvent(
        event_id=fingerprint_text(
            f"{event_type}|{target.id}|{record.get('fingerprint', '')}|{occurred_at}"
        ),
        event_type=event_type,
        occurred_at=occurred_at,
        target_id=target.id,
        target_name=target.name,
        ministry=target.ministry,
        record=record,
    )
    return serialize_timeline_event(event)


def serialize_timeline_event(event: TimelineEvent) -> dict:
    return {
        "event_id": event.event_id,
        "event_type": event.event_type,
        "occurred_at": event.occurred_at,
        "target_id": event.target_id,
        "target_name": event.target_name,
        "ministry": event.ministry,
        "record": event.record,
    }


def normalize_url(url: str | None) -> str:
    if not url:
        return ""
    normalized = normalize_whitespace(url).rstrip("/")
    return normalized.casefold()


def normalize_text(text: str | None) -> str:
    if not text:
        return ""
    return normalize_whitespace(text).casefold()


def normalize_whitespace(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def fingerprint_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def utcnow_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()
