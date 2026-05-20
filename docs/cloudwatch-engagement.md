# CloudWatch Engagement Tracking

This project now emits website engagement signals in two ways:

- CloudWatch Metrics: aggregate counts in the `ResumeBuilder/Engagement` namespace
- CloudWatch Logs: structured JSON engagement events inside the backend ECS log group

## What gets tracked

- `page_view`
- `ats_analyze_success`
- `ats_fix_success`
- `resume_improve_submit_success`

Each event includes:

- `occurred_at`: client-side event time
- `received_at`: backend receive time
- `page_path`
- `route_group`
- `session_id`
- `company_slug` when the page is `/improve/:companySlug`

## Metrics view

In CloudWatch Metrics, open namespace `ResumeBuilder/Engagement`.

The metric published is:

- `EventCount`

Dimensions:

- `Environment`
- `EventName`
- `RouteGroup`

This is best for trend charts like:

- page views per hour
- ATS scans per day
- submissions per route

## Logs Insights queries

Use the backend ECS log group and search for `analytics_type = "engagement"`.

Count events over time:

```sql
fields @timestamp, event_name, route_group, session_id
| filter analytics_type = "engagement"
| stats count(*) as events by bin(1h), event_name
| sort bin(1h) desc
```

Estimate unique engaged visitors by session:

```sql
fields @timestamp, event_name, route_group, session_id
| filter analytics_type = "engagement"
| stats count_distinct(session_id) as unique_sessions by bin(1h), route_group
| sort bin(1h) desc
```

Check engagement for one company upload page:

```sql
fields @timestamp, company_slug, session_id, event_name, page_path
| filter analytics_type = "engagement"
| filter company_slug = "acme"
| stats count(*) as events, count_distinct(session_id) as unique_sessions by bin(1h), event_name
| sort bin(1h) desc
```

See exact event times:

```sql
fields occurred_at, received_at, event_name, page_path, company_slug, session_id
| filter analytics_type = "engagement"
| sort received_at desc
| limit 100
```

## Notes

- `session_id` is anonymous and browser-session scoped. It is useful for estimating unique visitors, not for identity-grade user analytics.
- CloudWatch Metrics are intentionally low-cardinality. Per-company detail lives in logs so metrics stay affordable and queryable.
