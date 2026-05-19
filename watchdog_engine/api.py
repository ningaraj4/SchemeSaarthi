from __future__ import annotations

import logging

import requests

from watchdog_engine.models import NoticeItem, OpenApplicationRecord, TargetConfig


class CoreSyncClient:
    def __init__(
        self,
        endpoint: str | None,
        api_key: str | None = None,
        open_applications_endpoint: str | None = None,
        timeout_seconds: int = 15,
    ) -> None:
        self.endpoint = endpoint
        self.api_key = api_key
        self.open_applications_endpoint = open_applications_endpoint
        self.timeout_seconds = timeout_seconds
        self.logger = logging.getLogger("watchdog")

    def publish_notice(
        self,
        *,
        target: TargetConfig,
        notice: NoticeItem,
        fetched_at: str,
        page_hash: str,
        dry_run: bool,
    ) -> bool:
        payload = {
            "target_id": target.id,
            "target_name": target.name,
            "source_url": target.url,
            "fetched_at": fetched_at,
            "page_hash": page_hash,
            "notice": {
                "fingerprint": notice.fingerprint,
                "text": notice.text,
                "source_url": notice.source_url,
                "detected_dates": notice.detected_dates,
                "matched_keywords": notice.matched_keywords,
            },
        }

        if dry_run or not self.endpoint:
            self.logger.info(
                "[%s] prepared notice payload for %s",
                target.name,
                notice.fingerprint[:12],
            )
            return True

        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"

        try:
            response = requests.post(
                self.endpoint,
                json=payload,
                headers=headers,
                timeout=self.timeout_seconds,
            )
            response.raise_for_status()
            return True
        except requests.RequestException as exc:
            self.logger.warning(
                "[%s] failed to sync notice %s: %s",
                target.name,
                notice.fingerprint[:12],
                exc,
            )
            return False

    def publish_open_applications(
        self,
        *,
        target: TargetConfig,
        records: list[OpenApplicationRecord],
        fetched_at: str,
        page_hash: str,
        dry_run: bool,
    ) -> bool:
        payload = {
            "target_id": target.id,
            "target_name": target.name,
            "source_url": target.url,
            "fetched_at": fetched_at,
            "page_hash": page_hash,
            "record_type": "open_application_snapshot",
            "records": [
                {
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
                for record in records
            ],
        }

        if dry_run or not self.open_applications_endpoint:
            self.logger.info(
                "[%s] prepared open-applications snapshot with %s records",
                target.name,
                len(records),
            )
            return True

        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"

        try:
            response = requests.post(
                self.open_applications_endpoint,
                json=payload,
                headers=headers,
                timeout=self.timeout_seconds,
            )
            response.raise_for_status()
            return True
        except requests.RequestException as exc:
            self.logger.warning(
                "[%s] failed to sync open-applications snapshot: %s",
                target.name,
                exc,
            )
            return False
