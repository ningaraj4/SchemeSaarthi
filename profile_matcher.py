"""Profile matcher — given a user profile, returns schemes they are eligible for
with their current live status from the Watchdog enriched_schemes.json.

Usage:
    python profile_matcher.py --profile examples/user_profile.json
    python profile_matcher.py --state Karnataka --education 12th --caste OBC --income 200000 --gender female --age 18

Output: matched schemes (open first, then closed, then unknown) printed as a table and saved to data/matched_schemes.json.
"""
from __future__ import annotations

import argparse
import json
import logging
from datetime import datetime, timezone
from pathlib import Path

logger = logging.getLogger("profile_matcher")


# ---------------------------------------------------------------------------
# Eligibility matching
# ---------------------------------------------------------------------------

def _text_match(user_val: str | None, allowed: list[str]) -> bool:
    """True if user_val matches any entry in allowed, or allowed contains 'all' / is empty."""
    if not allowed:
        return True
    if "all" in [a.lower() for a in allowed]:
        return True
    if user_val is None:
        return False
    return user_val.strip().lower() in [a.lower() for a in allowed]


def _age_match(user_age: int | None, age_min: int | None, age_max: int | None) -> bool:
    if user_age is None:
        return True  # can't rule out
    if age_min is not None and user_age < age_min:
        return False
    if age_max is not None and user_age > age_max:
        return False
    return True


def _income_match(user_income: int | None, max_income: int | None) -> bool:
    if max_income is None:
        return True
    if user_income is None:
        return True  # can't rule out
    return user_income <= max_income


def match_scheme(profile: dict, scheme: dict) -> tuple[bool, list[str]]:
    """Returns (is_eligible, list_of_matching_reasons)."""
    elig = scheme.get("eligibility", {})
    reasons: list[str] = []
    failed: list[str] = []

    # State
    states = elig.get("states", [])
    if not _text_match(profile.get("state"), states):
        failed.append(f"State '{profile.get('state')}' not in {states}")
    else:
        reasons.append(f"State: {profile.get('state', 'any')}")

    # Gender
    gender_val = elig.get("gender", "any")
    allowed_genders = [gender_val] if gender_val and gender_val != "any" else ["all"]
    if not _text_match(profile.get("gender"), allowed_genders):
        failed.append(f"Gender '{profile.get('gender')}' not matched (required: {gender_val})")
    else:
        reasons.append(f"Gender: {gender_val}")

    # Age
    if not _age_match(profile.get("age"), elig.get("age_min"), elig.get("age_max")):
        failed.append(f"Age {profile.get('age')} out of range [{elig.get('age_min')}, {elig.get('age_max')}]")
    else:
        if elig.get("age_min") or elig.get("age_max"):
            reasons.append(f"Age range: {elig.get('age_min', 0)}-{elig.get('age_max', '∞')}")

    # Income
    if not _income_match(profile.get("annual_income"), elig.get("annual_income_max")):
        failed.append(f"Income {profile.get('annual_income')} exceeds limit {elig.get('annual_income_max')}")
    else:
        if elig.get("annual_income_max"):
            reasons.append(f"Income within limit: ≤₹{elig['annual_income_max']:,}")

    # Caste
    caste_cats = elig.get("caste_categories", [])
    if not _text_match(profile.get("caste"), caste_cats):
        failed.append(f"Caste '{profile.get('caste')}' not in {caste_cats}")
    else:
        if caste_cats:
            reasons.append(f"Caste: {profile.get('caste', 'any')}")

    # Occupation
    occ_cats = elig.get("occupation_categories", [])
    if occ_cats and "any" not in [o.lower() for o in occ_cats]:
        if not _text_match(profile.get("occupation"), occ_cats):
            failed.append(f"Occupation '{profile.get('occupation')}' not in {occ_cats}")
        else:
            reasons.append(f"Occupation: {profile.get('occupation')}")

    # Education
    edu_levels = elig.get("education_levels", [])
    if edu_levels:
        if not _text_match(profile.get("education"), edu_levels):
            failed.append(f"Education '{profile.get('education')}' not in {edu_levels}")
        else:
            reasons.append(f"Education: {profile.get('education')}")

    is_eligible = len(failed) == 0
    return is_eligible, reasons if is_eligible else failed


def run_matcher(
    profile: dict,
    enriched_schemes_path: Path,
    output_path: Path | None = None,
    show_closed: bool = True,
) -> list[dict]:
    if not enriched_schemes_path.exists():
        logger.error("enriched_schemes.json not found at %s. Run 'python watchdog.py --once' first.", enriched_schemes_path)
        return []

    data = json.loads(enriched_schemes_path.read_text(encoding="utf-8"))
    schemes = data.get("schemes", [])
    logger.info("Matching profile against %d schemes...", len(schemes))

    matched = []
    for scheme in schemes:
        eligible, reasons = match_scheme(profile, scheme)
        if not eligible:
            continue

        status = scheme.get("current_status", "unknown")
        if not show_closed and status == "closed":
            continue

        matched.append({
            "scheme_id": scheme.get("scheme_id"),
            "scheme_name": scheme.get("scheme_name"),
            "ministry": scheme.get("ministry"),
            "current_status": status,
            "current_application_url": scheme.get("current_application_url") or scheme.get("application_url"),
            "benefits": scheme.get("benefits", ""),
            "documents_required": scheme.get("documents_required", []),
            "eligibility_match_reasons": reasons,
            "last_status_event": scheme.get("last_status_event"),
        })

    # Sort: open > unknown > closed
    order = {"open": 0, "unknown": 1, "closed": 2}
    matched.sort(key=lambda s: order.get(s["current_status"], 1))

    if output_path:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        result = {
            "matched_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
            "profile": profile,
            "match_count": len(matched),
            "open_count": sum(1 for s in matched if s["current_status"] == "open"),
            "matches": matched,
        }
        output_path.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        logger.info("Written %d matches to %s", len(matched), output_path)

    return matched


def print_results(matched: list[dict]) -> None:
    if not matched:
        print("\nNo schemes matched the given profile.")
        return

    open_schemes  = [s for s in matched if s["current_status"] == "open"]
    closed_schemes = [s for s in matched if s["current_status"] == "closed"]
    unknown_schemes = [s for s in matched if s["current_status"] == "unknown"]

    def _print_group(title: str, items: list[dict]) -> None:
        if not items:
            return
        print(f"\n{'='*60}")
        print(f"  {title}  ({len(items)} schemes)")
        print(f"{'='*60}")
        for s in items:
            print(f"\n  >> {s['scheme_name']}")
            print(f"     Ministry : {s['ministry']}")
            print(f"     Status   : {s['current_status'].upper()}")
            if s.get("current_application_url"):
                print(f"     Apply    : {s['current_application_url']}")
            if s.get("benefits"):
                print(f"     Benefits : {s['benefits'][:120]}...")
            if s.get("documents_required"):
                print(f"     Documents: {', '.join(s['documents_required'][:4])}")
            if s.get("eligibility_match_reasons"):
                print(f"     Why match: {', '.join(s['eligibility_match_reasons'][:4])}")

    _print_group("[OPEN] Apply Now", open_schemes)
    _print_group("[UNKNOWN] Check Portal", unknown_schemes)
    _print_group("[CLOSED] Notify Me When Open", closed_schemes)

    print(f"\n{'='*60}")
    print(f"  Total: {len(matched)} schemes | Open: {len(open_schemes)} | Closed: {len(closed_schemes)}")
    print(f"{'='*60}\n")


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Match a user profile against enriched government schemes")
    parser.add_argument("--profile", help="Path to a user profile JSON file")
    parser.add_argument("--state", default=None, help="User state (e.g. Karnataka)")
    parser.add_argument("--gender", default=None, choices=["male", "female", "other"])
    parser.add_argument("--age", type=int, default=None)
    parser.add_argument("--caste", default=None, help="Caste category: SC / ST / OBC / General / EWS / Minority")
    parser.add_argument("--income", type=int, default=None, help="Annual family income in rupees")
    parser.add_argument("--education", default=None, help="Education level: 10th / 12th / graduate / post-graduate")
    parser.add_argument("--occupation", default=None, help="Occupation: farmer / student / labourer / unemployed / salaried")
    parser.add_argument("--is-disabled", action="store_true")
    parser.add_argument("--is-minority", action="store_true")
    parser.add_argument("--enriched-schemes", default="data/enriched_schemes.json")
    parser.add_argument("--output", default="data/matched_schemes.json")
    parser.add_argument("--no-closed", action="store_true", help="Exclude closed schemes from output")
    parser.add_argument("--log-level", default="WARNING", choices=["DEBUG", "INFO", "WARNING", "ERROR"])
    return parser


def main() -> None:
    import sys
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    args = build_parser().parse_args()
    logging.basicConfig(level=getattr(logging, args.log_level), format="%(asctime)s %(levelname)s %(message)s")

    if args.profile:
        profile = json.loads(Path(args.profile).read_text(encoding="utf-8"))
    else:
        profile = {}
        if args.state:
            profile["state"] = args.state
        if args.gender:
            profile["gender"] = args.gender
        if args.age is not None:
            profile["age"] = args.age
        if args.caste:
            profile["caste"] = args.caste
        if args.income is not None:
            profile["annual_income"] = args.income
        if args.education:
            profile["education"] = args.education
        if args.occupation:
            profile["occupation"] = args.occupation
        if args.is_disabled:
            profile["is_disabled"] = True
        if args.is_minority:
            profile["is_minority"] = True

    if not profile:
        print("ERROR: Provide --profile <file.json> or at least one profile flag like --state Karnataka --caste OBC")
        return

    print(f"\nMatching profile: {json.dumps(profile, ensure_ascii=False)}")

    matched = run_matcher(
        profile=profile,
        enriched_schemes_path=Path(args.enriched_schemes).resolve(),
        output_path=Path(args.output).resolve(),
        show_closed=not args.no_closed,
    )
    print_results(matched)


if __name__ == "__main__":
    main()
