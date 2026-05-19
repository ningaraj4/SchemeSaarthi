# Friend Platform Contract

This service should be treated as the dynamic-status layer for your friend's main platform.

The main platform remains the source of truth for:

- full scheme master list across the 5 ministries
- eligibility rules
- documents required
- benefits
- static descriptions from myScheme or your own verified import

This Watchdog becomes the source of truth for:

- live open application signals
- portal availability
- open and close events over time
- ministry notices and timeline updates

## What your friend should store per scheme

Every scheme in the main platform should have at least:

- `scheme_id`
- `scheme_name`
- `ministry`
- `application_url`
- `detail_url`
- `aliases`
- `eligibility`
- `documents_required`
- `benefits`
- `source`

Recommended normalized eligibility fields:

- `state`
- `gender`
- `age_min`
- `age_max`
- `annual_income_max`
- `caste_categories`
- `occupation_categories`
- `education_levels`
- `minority_categories`
- `disability_categories`

## What Watchdog exports

The most useful file for the website is:

- `data/platform_export.json`

It combines:

- `schemes`: enriched scheme registry with current status
- `timeline_events`: open and close history
- `open_application_targets`: live portal records
- `unmatched_open_application_records`: live records not yet mapped to a master scheme
- `ministry_summary`: quick totals per ministry

Other files:

- `data/open_applications.json`
- `data/enriched_schemes.json`
- `data/timeline_events.json`

## Best integration pattern

Run the Watchdog on one machine or server, then expose the feed with:

```powershell
python watchdog_feed_server.py --host 0.0.0.0 --port 8010
```

Your friend's website can then pull:

- `GET /feeds/platform-export`
- `GET /feeds/enriched-schemes`
- `GET /feeds/timeline-events`
- `GET /feeds/open-applications`

## How your friend should use the data

### 1. Sync the master scheme registry

Your friend should export all schemes from the 5 ministries into `data/scheme_registry.json`.

That import should be updated whenever you add more schemes from:

- Ministry of Agriculture and Farmers Welfare
- Ministry of Social Justice and Empowerment
- Ministry of Rural Development
- Ministry of Women and Child Development
- Ministry of Health and Family Welfare

### 2. Pull the dynamic feed

Fetch `platform_export.json` every 15 to 60 minutes.

Use `scheme_id` as the primary key.

Update the scheme table with:

- `current_status`
- `current_application_url`
- `status_source_url`
- `status_target_id`
- `recent_status_events`
- `last_status_event`

### 3. Match to user profiles

Your friend should match users against the static eligibility fields first.

Then apply the Watchdog status layer:

- if static eligibility matches and `current_status` is `open`, show the scheme in `My Schemes`
- if static eligibility matches and `current_status` is `closed`, keep it in `My Schemes` but mark it as closed
- if the user explicitly follows a scheme, store that in a `notify_me` table

### 4. Trigger notifications

Use `timeline_events` for alerts.

Important event types:

- `application_opened`
- `application_closed`
- `notice_detected`

Recommended notification logic:

- when `application_opened` appears for a followed scheme, send a notification
- when `application_closed` appears, mark the opportunity inactive
- when `notice_detected` appears with deadline keywords, update the scheme timeline card

## Suggested database tables on the friend platform

- `schemes`
- `scheme_aliases`
- `scheme_documents`
- `scheme_eligibility_rules`
- `user_profiles`
- `user_saved_schemes`
- `scheme_timeline_events`

## Minimal sync code example

```javascript
const response = await fetch("http://watchdog-server:8010/feeds/platform-export");
const feed = await response.json();

for (const scheme of feed.schemes) {
  await upsertSchemeStatus({
    schemeId: scheme.scheme_id,
    currentStatus: scheme.current_status,
    currentApplicationUrl: scheme.current_application_url,
    statusSourceUrl: scheme.status_source_url,
    lastStatusEvent: scheme.last_status_event ?? null,
    recentStatusEvents: scheme.recent_status_events ?? [],
  });
}

for (const event of feed.timeline_events) {
  await upsertTimelineEvent(event);
}
```

## Important truth about "all schemes"

There is no single reliable public API that currently gives complete live open and close windows for every scheme under all 5 ministries.

So the correct production architecture is:

1. main platform holds the complete static registry for all schemes
2. Watchdog monitors live ministry and portal signals
3. the feed merges both into one machine-readable output

That is how you scale later to state schemes too without rewriting the codebase.
