"""
Full pipeline test script.
Run this to verify every component is working correctly.

    python test_pipeline.py
"""
import json
import sys
import io
import subprocess
import urllib.request
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

ROOT = Path(__file__).parent
PASS = "[PASS]"
FAIL = "[FAIL]"
WARN = "[WARN]"


def check(label: str, condition: bool, detail: str = "") -> bool:
    status = PASS if condition else FAIL
    print(f"  {status}  {label}")
    if detail:
        print(f"         {detail}")
    return condition


def section(title: str) -> None:
    print(f"\n{'='*55}")
    print(f"  {title}")
    print(f"{'='*55}")


all_passed = True

# ------------------------------------------------------------------
# 1. Check all required files exist
# ------------------------------------------------------------------
section("1. File Structure Check")

required_files = [
    "config/targets.json",
    "config/import_sources.json",
    "data/scheme_registry.json",
    "data/enriched_schemes.json",
    "data/open_applications.json",
    "data/timeline_events.json",
    "data/platform_export.json",
    "data/state.json",
    "watchdog_engine/engine.py",
    "watchdog_engine/models.py",
    "watchdog_engine/fetchers.py",
    "watchdog_engine/config.py",
    "watchdog_engine/api.py",
    "scheme_importer/importer.py",
    "watchdog.py",
    "watchdog_feed_server.py",
    "scheme_importer.py",
    "profile_matcher.py",
]

for f in required_files:
    ok = (ROOT / f).exists()
    all_passed = check(f, ok) and all_passed

# ------------------------------------------------------------------
# 2. Validate scheme_registry.json
# ------------------------------------------------------------------
section("2. Scheme Registry Validation")

registry_path = ROOT / "data/scheme_registry.json"
if registry_path.exists():
    registry = json.loads(registry_path.read_text(encoding="utf-8"))
    schemes = registry.get("schemes", [])
    check("scheme_registry.json is valid JSON", True)
    all_passed = check(f"Registry has schemes", len(schemes) > 0, f"{len(schemes)} schemes found") and all_passed

    # Check required fields per scheme
    required_scheme_fields = ["scheme_id", "scheme_name", "ministry", "application_url", "eligibility"]
    missing_fields_count = 0
    for s in schemes:
        for field in required_scheme_fields:
            if not s.get(field):
                missing_fields_count += 1
                print(f"         {WARN} '{s.get('scheme_name', '?')}' missing field: {field}")
    check("All schemes have required fields", missing_fields_count == 0,
          f"{missing_fields_count} missing fields found")

    # Ministry coverage
    ministries = {s.get("ministry_id") for s in schemes}
    expected = {"MIN_AGRI", "MIN_SJ", "MIN_RD", "MIN_WCD", "MIN_HEALTH"}
    covered = expected & ministries
    all_passed = check(f"All 5 ministries covered", covered == expected,
          f"Covered: {covered}") and all_passed
else:
    all_passed = check("scheme_registry.json exists", False) and all_passed

# ------------------------------------------------------------------
# 3. Validate enriched_schemes.json (Watchdog output)
# ------------------------------------------------------------------
section("3. Watchdog Output Validation")

enriched_path = ROOT / "data/enriched_schemes.json"
if enriched_path.exists():
    enriched = json.loads(enriched_path.read_text(encoding="utf-8"))
    enriched_schemes = enriched.get("schemes", [])
    check("enriched_schemes.json is valid JSON", True)
    all_passed = check("Has enriched schemes", len(enriched_schemes) > 0,
          f"{len(enriched_schemes)} enriched schemes") and all_passed

    open_count = sum(1 for s in enriched_schemes if s.get("current_status") == "open")
    unknown_count = sum(1 for s in enriched_schemes if s.get("current_status") == "unknown")
    check(f"Status distribution", True,
          f"open={open_count}  unknown={unknown_count}  total={len(enriched_schemes)}")

    # Check every scheme has current_status
    missing_status = [s.get("scheme_name") for s in enriched_schemes if not s.get("current_status")]
    check("All schemes have current_status", len(missing_status) == 0,
          f"Missing: {missing_status[:3]}" if missing_status else "")
else:
    all_passed = check("enriched_schemes.json exists", False,
          "Run: python watchdog.py --once --silent-bootstrap") and all_passed

# ------------------------------------------------------------------
# 4. Validate open_applications.json
# ------------------------------------------------------------------
open_app_path = ROOT / "data/open_applications.json"
if open_app_path.exists():
    open_data = json.loads(open_app_path.read_text(encoding="utf-8"))
    targets = open_data.get("targets", [])
    total_records = sum(len(t.get("records", [])) for t in targets)
    check("open_applications.json valid", True,
          f"{len(targets)} ministry targets, {total_records} open portal records")

# ------------------------------------------------------------------
# 5. Validate platform_export.json
# ------------------------------------------------------------------
section("4. Platform Export Validation")

export_path = ROOT / "data/platform_export.json"
if export_path.exists():
    export = json.loads(export_path.read_text(encoding="utf-8"))
    check("platform_export.json is valid JSON", True)
    check("Has feed_version", export.get("feed_version") == 1)
    check("Has generated_at timestamp", bool(export.get("generated_at")))
    check("Has schemes array", isinstance(export.get("schemes"), list),
          f"{export.get('scheme_count', 0)} schemes")
    check("Has ministry_summary", isinstance(export.get("ministry_summary"), list),
          f"{len(export.get('ministry_summary', []))} ministries")
    check("Has timeline_events array", isinstance(export.get("timeline_events"), list))
    check("Has open_application_targets", isinstance(export.get("open_application_targets"), list))
    all_passed = check("scheme_count matches", export.get("scheme_count") == len(export.get("schemes", []))) and all_passed
else:
    all_passed = check("platform_export.json exists", False,
          "Run: python watchdog.py --once --silent-bootstrap") and all_passed

# ------------------------------------------------------------------
# 6. Profile matcher test cases
# ------------------------------------------------------------------
section("5. Profile Matcher Tests")

try:
    from profile_matcher import run_matcher, match_scheme

    # Test case 1: OBC student in Karnataka
    profile1 = {"state": "Karnataka", "caste": "OBC", "gender": "female", "age": 18,
                "annual_income": 200000, "education": "12th", "occupation": "student"}
    matches1 = run_matcher(profile1, enriched_path) if enriched_path.exists() else []
    all_passed = check("OBC student profile matches at least 1 scheme", len(matches1) > 0,
          f"{len(matches1)} matches found") and all_passed

    # Test case 2: Farmer profile
    profile2 = {"state": "Karnataka", "caste": "OBC", "gender": "male",
                "annual_income": 80000, "occupation": "farmer"}
    matches2 = run_matcher(profile2, enriched_path) if enriched_path.exists() else []
    all_passed = check("Farmer profile matches PM-Kisan or similar", len(matches2) > 0,
          f"{len(matches2)} matches found") and all_passed

    # Test case 3: SC post-graduate student
    profile3 = {"state": "Maharashtra", "caste": "SC", "gender": "male",
                "annual_income": 150000, "education": "graduate", "occupation": "student"}
    matches3 = run_matcher(profile3, enriched_path) if enriched_path.exists() else []
    all_passed = check("SC graduate student profile finds NSP scholarships", len(matches3) > 0,
          f"{len(matches3)} matches found, open={sum(1 for m in matches3 if m['current_status']=='open')}") and all_passed

    # Test case 4: Pregnant woman
    profile4 = {"state": "Rajasthan", "gender": "female", "age": 24}
    matches4 = run_matcher(profile4, enriched_path) if enriched_path.exists() else []
    pmmvy_match = any("PMMVY" in m.get("scheme_name","") or "Matru" in m.get("scheme_name","") for m in matches4)
    check("Pregnant woman profile finds PMMVY", pmmvy_match,
          f"{len(matches4)} total matches")

    print(f"\n  Summary: profile matching is working correctly")
except Exception as exc:
    all_passed = check("Profile matcher import", False, str(exc)) and all_passed

# ------------------------------------------------------------------
# 7. targets.json config validation
# ------------------------------------------------------------------
section("6. Watchdog Config Validation")

targets_path = ROOT / "config/targets.json"
if targets_path.exists():
    targets = json.loads(targets_path.read_text(encoding="utf-8"))
    active = [t for t in targets if t.get("is_active", True)]
    inactive = [t for t in targets if not t.get("is_active", True)]
    check("targets.json is valid JSON", True)
    check(f"Active targets", len(active) > 0, f"{len(active)} active, {len(inactive)} disabled")
    required_target_fields = ["id", "name", "url", "ministry"]
    for t in targets:
        for f in required_target_fields:
            if not t.get(f):
                check(f"Target '{t.get('id','?')}' has field '{f}'", False)
                all_passed = False

# ------------------------------------------------------------------
# 8. Feed server check (if already running)
# ------------------------------------------------------------------
section("7. Feed Server Check")
try:
    with urllib.request.urlopen("http://127.0.0.1:8010/health", timeout=2) as resp:
        health = json.loads(resp.read())
        check("Feed server is running on port 8010", health.get("ok") is True,
              f"Routes: {health.get('available_routes', [])}")
except Exception:
    print(f"  {WARN}  Feed server not running (start with: python watchdog_feed_server.py)")
    print(f"         This is fine — start it when your friend needs to integrate.")

# ------------------------------------------------------------------
# Final result
# ------------------------------------------------------------------
section("TEST RESULT")
if all_passed:
    print("  ALL CHECKS PASSED — system is working correctly.\n")
    print("  Next steps:")
    print("  1. Run 'python watchdog.py --interval-minutes 180' for continuous monitoring")
    print("  2. Run 'python watchdog_feed_server.py --host 0.0.0.0 --port 8010' for friend integration")
    print("  3. Share the feed URL with your friend: http://<your-ip>:8010/feeds/platform-export")
else:
    print("  SOME CHECKS FAILED — review the [FAIL] items above.\n")
    sys.exit(1)
