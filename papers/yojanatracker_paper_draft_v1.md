# YojanaTracker Paper Draft v0.1

This is an intentionally small first draft. It does not attempt the full paper yet.

## Working Title Options

1. YojanaTracker: A Hybrid Architecture for Personalized Discovery and Live Status Tracking of Indian Government Schemes
2. Combining Static Scheme Registries with Dynamic Portal Monitoring for Welfare-Scheme Discovery
3. An AI-Assisted Welfare Intelligence Platform for Eligibility Matching and Application Status Tracking

## Draft Abstract

Accessing Indian government welfare schemes remains difficult because citizens must navigate fragmented ministry portals, understand complex eligibility rules, and repeatedly check whether applications are currently open. Static scheme directories help users discover available programs, but they often do not capture live portal activity, newly published notices, or application window changes. To address this gap, we present YojanaTracker, a hybrid welfare-intelligence platform that combines a normalized scheme registry with dynamic ministry-page monitoring, deterministic profile-based eligibility matching, and AI-assisted user support. The system separates static scheme knowledge from dynamic status signals: a watchdog layer monitors official ministry targets, extracts notices and open-application records, and exports structured status feeds, while a matching layer aligns user attributes with scheme eligibility constraints. On top of this, a retrieval-augmented assistant and document-understanding pipeline support conversational guidance and profile completion from uploaded files. In its current prototype state, the platform tracks 26 schemes across five ministries and integrates live signals from active application-monitoring targets. The main contribution of this work is a practical architecture for welfare access systems in which explainable rule-based matching, resilient multi-provider AI fallback, and continuously refreshed public-sector status monitoring are combined in a single end-user workflow.

## Draft Introduction

Digital public-service portals have improved access to government welfare information, but discovering the right scheme at the right time remains difficult for many users. In practice, a citizen may need to search across multiple ministry websites, compare eligibility conditions manually, identify required documents, and keep revisiting portals to check whether applications are open, closed, or temporarily unavailable. This problem is especially significant for welfare delivery because the user challenge is not only information retrieval, but also ongoing status awareness. A scheme may be relevant to a citizen's profile while still being inaccessible at the moment of need because the application portal is closed or the latest notice is hard to locate.

Existing scheme directories and public-information portals mainly address the static part of the problem: they describe what a scheme is, who it targets, and what benefits it may provide. However, they usually do not maintain a continuously updated, machine-readable layer for live application status across multiple ministries. As a result, users still face a fragmented workflow in which eligibility discovery, application readiness, and notification of reopening events remain disconnected. This repository addresses that gap through YojanaTracker, a hybrid platform that combines a static scheme registry, dynamic ministry monitoring, profile-based matching, and AI-assisted interaction in a single pipeline.

Rather than relying entirely on a generative AI model, YojanaTracker uses a layered design. Deterministic matching logic handles explicit eligibility constraints such as state, caste, age, income, occupation, and education. A watchdog subsystem monitors selected ministry targets and produces structured outputs describing open applications, detected notices, and enriched scheme records with current status fields. A conversational assistant then uses retrieval-augmented generation to help users navigate the available schemes, while a document-ingestion pipeline extracts profile details from PDFs and images to reduce manual data entry. This combination is intended to improve both transparency and usability: rule-based logic provides explainability, while AI components support natural interaction and incomplete-user-input scenarios.

## Draft Contributions

This work currently supports the following contribution framing:

1. A hybrid architecture that separates stable welfare-scheme registry data from dynamic ministry and portal monitoring outputs.
2. An explainable eligibility-matching workflow that combines deterministic rules with AI-assisted retrieval and document understanding.
3. A practical multi-provider inference strategy that falls back across Groq, Gemini, and local Ollama deployment for budget-aware resilience.

## Notes Before Next Draft

- Keep the current claims architectural and implementation-focused.
- Do not add performance or accuracy claims until we run evaluations.
- The next section to write should be `System Architecture`, not `Results`.
