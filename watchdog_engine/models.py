from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(slots=True)
class TargetConfig:
    id: str
    name: str
    url: str
    delivery_mode: str = "notice"
    ministry: str | None = None
    container_selector: str = "body"
    item_selector: str | None = None
    link_selector: str | None = None
    title_selector: str | None = None
    summary_selector: str | None = None
    application_url_selector: str | None = None
    is_active: bool = True
    fetch_mode: str = "static"
    timeout_seconds: int = 20
    keywords: list[str] = field(default_factory=list)
    open_keywords: list[str] = field(default_factory=list)
    closed_keywords: list[str] = field(default_factory=list)
    remove_selectors: list[str] = field(default_factory=list)
    headers: dict[str, str] = field(default_factory=dict)
    min_text_length: int = 24
    wait_for_selector: str | None = None
    extra_wait_ms: int = 0
    always_open: bool = False
    record_kind: str = "scheme"

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "TargetConfig":
        return cls(
            id=data["id"],
            name=data["name"],
            url=data["url"],
            delivery_mode=data.get("delivery_mode", "notice"),
            ministry=data.get("ministry"),
            container_selector=data.get("container_selector", "body"),
            item_selector=data.get("item_selector"),
            link_selector=data.get("link_selector"),
            title_selector=data.get("title_selector"),
            summary_selector=data.get("summary_selector"),
            application_url_selector=data.get("application_url_selector"),
            is_active=data.get("is_active", True),
            fetch_mode=data.get("fetch_mode", "static"),
            timeout_seconds=data.get("timeout_seconds", 20),
            keywords=data.get("keywords", []),
            open_keywords=data.get("open_keywords", []),
            closed_keywords=data.get("closed_keywords", []),
            remove_selectors=data.get("remove_selectors", []),
            headers=data.get("headers", {}),
            min_text_length=data.get("min_text_length", 24),
            wait_for_selector=data.get("wait_for_selector"),
            extra_wait_ms=data.get("extra_wait_ms", 0),
            always_open=data.get("always_open", False),
            record_kind=data.get("record_kind", "scheme"),
        )


@dataclass(slots=True)
class NoticeItem:
    text: str
    source_url: str
    fingerprint: str
    detected_dates: list[str] = field(default_factory=list)
    matched_keywords: list[str] = field(default_factory=list)


@dataclass(slots=True)
class OpenApplicationRecord:
    title: str
    summary: str
    application_url: str
    source_url: str
    fingerprint: str
    status: str
    record_kind: str = "scheme"
    detected_dates: list[str] = field(default_factory=list)
    matched_keywords: list[str] = field(default_factory=list)


@dataclass(slots=True)
class TimelineEvent:
    event_id: str
    event_type: str
    occurred_at: str
    target_id: str
    target_name: str
    ministry: str | None
    record: dict[str, Any]


@dataclass(slots=True)
class TargetRunResult:
    target_id: str
    target_name: str
    checked_at: str
    success: bool
    page_changed: bool
    new_notice_count: int
    delivered_notice_count: int
    current_open_application_count: int = 0
    warnings: list[str] = field(default_factory=list)
    error: str | None = None
