# Watchdog Engine

This repo is the dynamic-status layer for your government-scheme platform.

Your friend's platform should remain the source of truth for:

- the full scheme master list across the 5 ministries
- eligibility rules
- documents required
- benefits
- static descriptions imported from myScheme or your own verified data

This Watchdog should remain the source of truth for:

- live ministry notices
- currently visible application portals
- open and close events over time
- the machine-readable feed the website can consume

That split is the right long-term architecture because scraper failures should not take down the user app, and the user app should not need to know how every ministry website behaves.

## What this service does

- reads official targets from `config/targets.json`
- fetches official pages on a schedule
- extracts notice text from configured selectors
- exports structured open-application records to `data/open_applications.json`
- enriches your full scheme registry into `data/enriched_schemes.json`
- records timeline history in `data/timeline_events.json`
- builds a single website-ready feed in `data/platform_export.json`
- hashes and remembers previously seen items in `data/state.json`
- can push notice and open-application payloads to your friend's backend
- can expose the snapshots as HTTP JSON feeds for the website

## Project Layout

```text
.
|-- config/
|   `-- targets.json
|-- data/
|   |-- state.json
|   |-- open_applications.json
|   |-- scheme_registry.json
|   |-- enriched_schemes.json
|   |-- timeline_events.json
|   `-- platform_export.json
|-- docs/
|   `-- friend_platform_contract.md
|-- watchdog_engine/
|   |-- api.py
|   |-- config.py
|   |-- engine.py
|   |-- fetchers.py
|   `-- models.py
|-- .env.example
|-- README.md
|-- requirements.txt
|-- watchdog.py
`-- watchdog_feed_server.py
```

## Quick Start

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python watchdog.py --once --dry-run --silent-bootstrap
```

For continuous monitoring:

```powershell
python watchdog.py --interval-minutes 180
```

To expose the JSON snapshots over HTTP for your friend's website:

```powershell
python watchdog_feed_server.py --host 0.0.0.0 --port 8010
```

## The Correct 5-Ministry Architecture

For your actual product, do not try to make the Watchdog invent the full scheme catalog from ministry notices alone.

Use two layers:

- `data/scheme_registry.json`: full master list of all schemes under your 5 ministries, imported from myScheme or your friend's main platform
- Watchdog live layer: notices, portal activity, and open-close signals from official sites

The Watchdog then produces:

- `data/open_applications.json`: live application-entry signals
- `data/timeline_events.json`: open, close, and notice history
- `data/enriched_schemes.json`: master scheme registry plus current status
- `data/platform_export.json`: one combined feed for the website

This is the only safe way to support:

- `My Schemes`
- `Notify Me`
- later ministry expansion
- later state-scheme expansion

without rewriting the codebase every time.

## Required Registry Shape

Your friend should export the full 5-ministry scheme registry into `data/scheme_registry.json`.

Minimum recommended fields per scheme:

```json
{
  "generated_at": "2026-04-26T00:00:00+00:00",
  "schemes": [
    {
      "scheme_id": "social-justice-top-class-sc",
      "scheme_name": "Central Sector Scholarship of Top Class Education for SC Students",
      "ministry": "Ministry of Social Justice and Empowerment",
      "detail_url": "https://socialjustice.gov.in/schemes",
      "application_url": "https://scholarships.gov.in/ApplicationForm/",
      "aliases": [
        "Top Class Education for SC Students"
      ],
      "eligibility": {
        "states": [
          "all"
        ],
        "caste_categories": [
          "SC"
        ]
      },
      "documents_required": [
        "Caste certificate",
        "Income certificate",
        "Previous marks card"
      ],
      "source": "myscheme-import"
    }
  ]
}
```

Your friend can keep many more fields, but `scheme_id`, `scheme_name`, `ministry`, `application_url`, and `aliases` are the minimum needed for good matching.

## What the Dynamic Outputs Mean

### `data/open_applications.json`

Current public application-entry points, such as:

- `Apply For Scholarship`
- `New Farmer Registration`
- `Login`

This file is about what is visibly open right now on official portals.

### `data/timeline_events.json`

History of:

- `application_opened`
- `application_closed`
- `notice_detected`

This file is what your friend should use for notifications and for showing users whether a scheme reopened later.

### `data/enriched_schemes.json`

Your full registry plus:

- `current_status`
- `current_application_url`
- `status_source_url`
- `status_target_id`
- `status_match_rule`
- `recent_status_events`
- `last_status_event`

### `data/platform_export.json`

This is the easiest single feed for the website. It combines:

- all enriched schemes
- ministry summary counts
- timeline events
- live application targets
- unmatched live records that still need mapping

## Website Integration

The easiest integration for your friend is pull-based.

Run:

```powershell
python watchdog_feed_server.py --host 0.0.0.0 --port 8010
```

Then the website can call:

- `GET /feeds/platform-export`
- `GET /feeds/enriched-schemes`
- `GET /feeds/timeline-events`
- `GET /feeds/open-applications`
- `GET /health`

If your friend prefers push-based integration, the existing environment variables still work:

- `WATCHDOG_CORE_API_URL`
- `WATCHDOG_API_KEY`
- `WATCHDOG_OPEN_APPLICATIONS_API_URL`

## How the Friend Platform Should Match Users

The main platform should match users in two passes.

### Pass 1: Static eligibility

Use the master registry fields:

- state
- gender
- age
- caste
- income
- occupation
- education
- disability
- minority

This decides whether the user is eligible for the scheme at all.

### Pass 2: Dynamic status

Use the Watchdog feed:

- if eligible and `current_status` is `open`, show it in `My Schemes`
- if eligible and `current_status` is `closed`, keep it visible but marked closed
- if the user follows the scheme, send alerts when `application_opened` appears later

That means:

- myScheme data answers `who is this scheme for`
- Watchdog data answers `is it open right now`

## Important Truth About "All Schemes"

There is no single reliable public API that gives complete live application windows for every scheme under all 5 ministries.

So for production:

1. your friend's platform must hold the full static 5-ministry registry
2. this Watchdog must monitor official dynamic signals
3. the platform must merge both

That is the correct design for your current 5 ministries and for future state-government expansion.

## Phase 1 Verified Sources

I re-checked the phase-1 public sources on April 26, 2026 and the active config reflects what was reachable from this environment:

- PM-Kisan home page exposed installment and eKYC information on the main page: [pmkisan.gov.in](https://pmkisan.gov.in/)
- NSP exposed announcement content in the static HTML fetch from the current home page structure: [scholarships.gov.in](https://scholarships.gov.in/)
- MNREGA circulars were reachable from the current circular page: [nregaplus.nic.in/netnrega/circular_new.aspx](https://nregaplus.nic.in/netnrega/circular_new.aspx)
- PMMVY current site was reachable and exposed visible application/login routes and update markers: [pmmvy.wcd.gov.in](https://pmmvy.wcd.gov.in/)
- PM-JAY remained blocked to automated requests from this environment, so it is still kept as a disabled browser target template: [pmjay.gov.in](https://pmjay.gov.in/)

Because ministry HTML changes often, treat the current selectors in `config/targets.json` as a working draft that should be refined during live testing.

## Recommended Team Boundary

Keep this Watchdog separate from the user-facing app:

- same product
- separate service
- shared contract
- shared scheme IDs

That gives you a clean path from 5 ministries to central plus state schemes without mixing scraper code into the main platform.

For the exact website handoff contract, read `docs/friend_platform_contract.md`.

## Multimodal Assistant Setup

This repo now also contains the prototype user app pieces:

- `api_server/` for auth, profile storage, chat, document upload, and AI fallback orchestration
- `demo-website/` for the React frontend
- `schemes_structured.json` plus `chroma_db/` for local scheme retrieval

### Backend setup

Copy `api_server/.env.example` to `api_server/.env` and fill whichever providers you want:

- `GROQ_API_KEY` for first priority chat and vision
- `GEMINI_API_KEY` for second priority chat and PDF/image fallback
- `OLLAMA_URL` for the local unlimited fallback

The assistant uses this order automatically:

1. Groq
2. Gemini
3. Ollama

Free-tier reality:

- Groq and Gemini both have daily quota limits.
- Ollama does not have a daily cloud quota, but it must be installed locally and depends on your machine capacity.

Install backend dependencies:

```powershell
pip install -r api_server/requirements.txt
uvicorn api_server.main:app --reload
```

### Frontend setup

```powershell
cd demo-website
npm install
npm run dev
```

Optional frontend env:

- `VITE_API_URL=http://localhost:8000`

### Ollama setup

```powershell
ollama pull llama3
ollama pull llava
```

That gives you:

- text fallback with `llama3`
- image fallback with `llava`
- document extraction support for images, PDFs, and plain-text uploads
