# YojanaTracker Research Notes

## Status

No existing `papers/` folder or research-paper source files were present in this repository when this review started on 2026-05-08. This folder was created to begin the paper-writing workflow from the actual codebase state.

## Codebase Summary

YojanaTracker is a hybrid welfare-discovery platform for Indian government schemes. The repository currently combines four technical layers:

1. `watchdog_engine/`
   A dynamic monitoring layer that fetches ministry pages, extracts notices and application-entry records, fingerprints content changes, and exports machine-readable status snapshots.

2. `scheme_importer/`
   A registry-building layer that imports the static scheme master list from configured sources and writes normalized scheme records to `data/scheme_registry.json`.

3. `profile_matcher.py` plus frontend matcher utilities
   A deterministic eligibility engine that compares user attributes such as state, caste, age, income, occupation, and education against scheme eligibility rules.

4. `api_server/` plus `demo-website/`
   A user-facing application layer that supports authentication, profile storage, conversational guidance, document upload, AI fallback orchestration, and personalized scheme browsing.

## Architecture Observed In Code

### 1. Dynamic monitoring and feed generation

The watchdog layer reads targets from `config/targets.json`, fetches HTML in either static or browser mode, and extracts:

- notice items
- open application records
- detected dates
- open and close events over time

It then writes:

- `data/open_applications.json`
- `data/timeline_events.json`
- `data/enriched_schemes.json`
- `data/platform_export.json`

The main architectural idea is to keep dynamic signals separate from the static registry so that scraper failures do not break the full scheme-discovery product.

### 2. Static registry normalization

The importer supports at least two source styles:

- static definitions
- list-page scraping

Each imported scheme is normalized into a common structure with fields such as:

- `scheme_id`
- `scheme_name`
- `ministry`
- `application_url`
- `detail_url`
- `eligibility`
- `documents_required`

This registry becomes the stable base layer for profile matching.

### 3. Deterministic eligibility matching

The matching logic is mostly rule-based rather than fully generative. It checks:

- state
- gender
- age range
- income ceiling
- caste category
- occupation category
- education level

This is useful for a paper because it gives the system a transparent and explainable decision path before any LLM is used.

### 4. AI-assisted interaction

The assistant stack adds two capabilities on top of the rule engine:

- retrieval-augmented question answering over a local ChromaDB knowledge base
- document understanding for PDFs and images to extract profile information

The LLM stack uses fallback order:

1. Groq
2. Gemini
3. Ollama

This design suggests a practical research angle around reliability under quota or connectivity constraints.

## Current Local Snapshot

The local data files currently indicate:

- `26` schemes in `data/scheme_registry.json`
- coverage across `5` ministries
- `8` total targets in `config/targets.json`
- `7` active targets
- `3` open-application targets
- `12` schemes currently marked `open`
- `14` schemes currently marked `unknown`
- `0` schemes currently marked `closed`
- `7` live open-application records in the latest snapshot
- `4` unmatched open-application records in the latest platform export
- `0` timeline events in the current local history snapshot

These numbers are useful as a prototype baseline, but they are not yet enough to claim evaluation results.

## Candidate Research Problem Statement

Citizens often need to search across multiple ministry portals to determine:

- which schemes they are eligible for
- whether applications are currently open
- which documents are required
- when a closed scheme reopens later

Most existing portals present static catalog information, while live application status is fragmented across ministry notices, circulars, and portal entry pages. This creates a gap between eligibility discovery and real application readiness.

## Candidate Research Contribution Areas

### A. Hybrid static plus dynamic welfare intelligence

The strongest contribution in this repo is the separation between:

- a stable scheme registry
- a dynamic live-status monitoring layer

That is more defensible than claiming a fully end-to-end AI system.

### B. Deterministic matching with AI assistance

Another strong angle is the combination of:

- explicit rule-based eligibility filtering
- retrieval-assisted conversational guidance
- document-to-profile extraction

This is more trustworthy than using a purely generative matching approach.

### C. Resilient multi-provider inference pipeline

The Groq to Gemini to Ollama fallback chain is a practical systems contribution for low-budget or quota-limited public-interest applications.

## What We Should Not Claim Yet

The codebase currently does not provide enough evidence to claim:

- matching accuracy percentages
- recall or precision of portal detection
- end-to-end notification success rate
- user satisfaction improvements
- latency guarantees
- comparative superiority over other platforms

Those claims need experiments and measured results.

## Suggested Paper Direction

The most suitable first paper for this project is a systems paper or applied ICT-for-governance paper centered on:

"A hybrid architecture for personalized discovery and live status tracking of Indian welfare schemes."

This is stronger than a generic "AI chatbot for schemes" framing because the real technical value in the repo is the architecture and data-flow design.

## Suggested Section Order

1. Introduction
2. Problem Statement and Motivation
3. Related Work
4. System Architecture
5. Implementation Details
6. Prototype Dataset and Monitoring Setup
7. Evaluation Plan
8. Limitations
9. Conclusion

## Recommended Next Writing Steps

1. Freeze a paper title and scope.
2. Write the abstract.
3. Write the introduction with 3 to 4 explicit contributions.
4. Then move to the system architecture section.

This repository is ready for that workflow, but it is not ready yet for a strong results section without additional experiments.
