"""CLI entry point for the scheme importer.

Usage:
    python scheme_importer.py
    python scheme_importer.py --dry-run
    python scheme_importer.py --config config/import_sources.json --output data/scheme_registry.json
"""
from __future__ import annotations

import argparse
import logging
from pathlib import Path

from scheme_importer.importer import run_import


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Import scheme metadata from ministry websites into scheme_registry.json")
    parser.add_argument("--config", default="config/import_sources.json", help="Path to import_sources.json")
    parser.add_argument("--output", default="data/scheme_registry.json", help="Output scheme_registry.json path")
    parser.add_argument("--dry-run", action="store_true", help="Parse but do not write output file")
    parser.add_argument("--log-level", default="INFO", choices=["DEBUG", "INFO", "WARNING", "ERROR"])
    return parser


def main() -> None:
    args = build_parser().parse_args()
    logging.basicConfig(level=getattr(logging, args.log_level), format="%(asctime)s %(levelname)s %(message)s")
    records = run_import(
        import_sources_path=Path(args.config).resolve(),
        output_path=Path(args.output).resolve(),
        dry_run=args.dry_run,
    )
    print(f"\nDone. {len(records)} schemes collected across all ministries.")
    print("Next step: run 'python watchdog.py --once --dry-run' to test the full pipeline.")


if __name__ == "__main__":
    main()
