# API Reference

All endpoints are versioned under `/api/v1`.

## Health

### `GET /api/v1/health`
Returns application health metadata.

---

## Leads

### `GET /api/v1/leads`
List leads with optional filters.

Query params:
- `status`
- `source`
- `campaign_id`
- `q`

### `GET /api/v1/leads/{lead_id}`
Return a single lead with its interactions.

### `POST /api/v1/leads`
Create a lead.

Example payload:

```json
{
  "full_name": "Jordan Miles",
  "company_name": "Atlas Cloud",
  "email": "jordan@atlascloud.io",
  "source": "website_form",
  "expected_value": 18000,
  "tags": ["saas", "inbound"]
}
```

### `POST /api/v1/leads/import/csv`
Upload a CRM/CSV file for batch lead creation.

### `POST /api/v1/leads/{lead_id}/interactions`
Append an interaction to a lead.

Example payload:

```json
{
  "channel": "email",
  "direction": "inbound",
  "kind": "pricing_discussion",
  "content": "Budget approved and pricing looks aligned.",
  "sentiment": 0.7
}
```

### `POST /api/v1/leads/{lead_id}/score`
Recalculate lead intelligence.

### `POST /api/v1/leads/{lead_id}/recommendation`
Return the current recommended outreach message.

Query params:
- `use_llm` (boolean, optional)

### `GET /api/v1/leads/pipeline`
Return stage-grouped pipeline cards for the dashboard.

---

## Campaigns

### `GET /api/v1/campaigns`
List campaigns.

### `POST /api/v1/campaigns`
Create a campaign.

Example payload:

```json
{
  "name": "Q2 Mid-Market Expansion",
  "slug": "mid-market-expansion-q2",
  "channel": "email",
  "status": "active",
  "budget": 42000,
  "goals": {
    "target_pipeline": 250000,
    "target_accounts": 80
  }
}
```

### `GET /api/v1/campaigns/performance`
Return campaign-level performance metrics.

---

## Sales

### `POST /api/v1/sales`
Create a sale and attribute revenue.

Example payload:

```json
{
  "lead_id": "9c773f7b-b3e1-48d2-a4d1-9f00f87b88cd",
  "amount": 39000,
  "currency": "USD",
  "stage": "won"
}
```

---

## Analytics

### `GET /api/v1/analytics/overview`
Return the dashboard summary payload.

### `GET /api/v1/analytics/revenue-attribution`
Return revenue grouped by source and campaign.

### `GET /api/v1/analytics/lifecycle`
Return first-response timing, average time-to-win, and conversion by source.

---

## Webhooks

### `POST /api/v1/webhooks/whatsapp`
Ingest an inbound WhatsApp-style message.

Example payload:

```json
{
  "sender_name": "Priya Kapoor",
  "phone": "+1555010003",
  "message": "Do you integrate with HubSpot?",
  "campaign_slug": "whatsapp-reactivation-sprint"
}
```

### `POST /api/v1/webhooks/email`
Ingest an inbound email-style message.

Example payload:

```json
{
  "full_name": "Camila Ruiz",
  "email": "camila@finversepay.com",
  "subject": "Launch planning",
  "body": "Budget approved. Can we review API and rollout timeline?",
  "campaign_slug": "fintech-nurture-2026"
}
```

---

## Automation

### `POST /api/v1/automation/run`
Run the rule engine across active leads.

Response payload:

```json
{
  "triggered_events": 8,
  "executed_messages": 4,
  "created_alerts": 2,
  "skipped_events": 2
}
```

### `GET /api/v1/automation/alerts`
Return pending human-review alerts.

### `GET /api/v1/automation/events`
Return the recent automation event log.
