from __future__ import annotations

import argparse
import logging
import os
import time
from pathlib import Path

from watchdog_engine.api import CoreSyncClient
from watchdog_engine.config import load_state, load_targets
from watchdog_engine.engine import WatchdogEngine


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Government scheme Watchdog Engine")
    parser.add_argument(
        "--config",
        default="config/targets.json",
        help="Path to the targets configuration JSON file.",
    )
    parser.add_argument(
        "--state",
        default="data/state.json",
        help="Path to the local state JSON file.",
    )
    parser.add_argument(
        "--open-applications-output",
        default="data/open_applications.json",
        help="Path to the exported open-applications snapshot JSON file.",
    )
    parser.add_argument(
        "--scheme-registry-input",
        default="data/scheme_registry.json",
        help="Path to the full scheme registry JSON file from your main platform or myScheme import.",
    )
    parser.add_argument(
        "--enriched-schemes-output",
        default="data/enriched_schemes.json",
        help="Path to the enriched all-schemes snapshot JSON file.",
    )
    parser.add_argument(
        "--timeline-events-output",
        default="data/timeline_events.json",
        help="Path to the timeline events JSON file.",
    )
    parser.add_argument(
        "--platform-export-output",
        default="data/platform_export.json",
        help="Path to the combined feed JSON file for your friend's platform.",
    )
    parser.add_argument(
        "--once",
        action="store_true",
        help="Run a single cycle and exit.",
    )
    parser.add_argument(
        "--interval-minutes",
        type=int,
        default=180,
        help="Minutes between cycles when running continuously.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Do not send HTTP updates to the core API.",
    )
    parser.add_argument(
        "--silent-bootstrap",
        action="store_true",
        help="Record the first seen notices in state without sending them to the core API.",
    )
    parser.add_argument(
        "--log-level",
        default="INFO",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        help="Logging verbosity.",
    )
    return parser


def configure_logging(level: str) -> None:
    logging.basicConfig(
        level=getattr(logging, level),
        format="%(asctime)s %(levelname)s %(message)s",
    )


def log_cycle_summary(results: list) -> None:
    logger = logging.getLogger("watchdog")
    for result in results:
        if result.success:
            logger.info(
                "[%s] checked=%s new=%s delivered=%s open_records=%s page_changed=%s",
                result.target_name,
                result.checked_at,
                result.new_notice_count,
                result.delivered_notice_count,
                result.current_open_application_count,
                result.page_changed,
            )
            for warning in result.warnings:
                logger.warning("[%s] %s", result.target_name, warning)
        else:
            logger.error(
                "[%s] failed at %s: %s",
                result.target_name,
                result.checked_at,
                result.error,
            )


def run_once(args: argparse.Namespace) -> None:
    config_path = Path(args.config).resolve()
    state_path = Path(args.state).resolve()

    targets = load_targets(config_path)
    state = load_state(state_path)

    sync_client = CoreSyncClient(
        endpoint=os.getenv("WATCHDOG_CORE_API_URL"),
        api_key=os.getenv("WATCHDOG_API_KEY"),
        open_applications_endpoint=os.getenv("WATCHDOG_OPEN_APPLICATIONS_API_URL"),
    )
    engine = WatchdogEngine(
        targets=targets,
        state=state,
        state_path=state_path,
        open_applications_output_path=Path(args.open_applications_output).resolve(),
        scheme_registry_input_path=Path(args.scheme_registry_input).resolve(),
        enriched_schemes_output_path=Path(args.enriched_schemes_output).resolve(),
        timeline_events_output_path=Path(args.timeline_events_output).resolve(),
        platform_export_output_path=Path(args.platform_export_output).resolve(),
        sync_client=sync_client,
    )

    results = engine.run_cycle(
        dry_run=args.dry_run,
        silent_bootstrap=args.silent_bootstrap,
    )
    log_cycle_summary(results)


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    configure_logging(args.log_level)

    if args.once:
        run_once(args)
        return

    logger = logging.getLogger("watchdog")
    logger.info("Starting Watchdog service with %s minute interval.", args.interval_minutes)

    while True:
        run_once(args)
        time.sleep(args.interval_minutes * 60)


if __name__ == "__main__":
    main()
