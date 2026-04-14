# NovaMind AI Marketing Pipeline

An automated marketing content pipeline that generates, distributes, and optimizes blog and newsletter content using AI and CRM integrations.

## Architecture Overview

```
                          NovaMind AI Marketing Pipeline
                          ═════════════════════════════

  ┌──────────┐         ┌────────────────────────────────────────────┐
  │  Topic   │         │           AI CONTENT ENGINE                │
  │  Input   │────────▶│                                            │
  │(CLI/Web) │         │  1. Generate 3 blog title options          │
  └──────────┘         │  2. Generate blog outline + draft (500w)   │
                       │  3. Generate 3 persona newsletters         │
                       │  4. Store all variants in SQLite            │
                       │                                            │
                       │  Model: Claude API (Anthropic SDK)         │
                       │  Fallback: Mock mode (no API key needed)   │
                       └──────────────┬─────────────────────────────┘
                                      │
                                      ▼
                       ┌────────────────────────────────────────────┐
                       │           CRM DISTRIBUTION                 │
                       │                                            │
                       │  1. Create/update contacts                 │
                       │  2. Segment by persona:                    │
                       │     - Creative Professionals               │
                       │     - Agency Founders                      │
                       │     - Operations Managers                  │
                       │  3. Send persona-matched newsletter        │
                       │  4. Log campaign to CRM                    │
                       │                                            │
                       │  Backend: HubSpot API v3 / Mock CRM       │
                       └──────────────┬─────────────────────────────┘
                                      │
                                      ▼
                       ┌────────────────────────────────────────────┐
                       │         ANALYTICS & OPTIMIZATION           │
                       │                                            │
                       │  1. Collect engagement metrics per persona  │
                       │     (open rate, click rate, unsub rate)     │
                       │  2. Store historical data in SQLite         │
                       │  3. AI-powered performance summary          │
                       │  4. AI-driven topic suggestions             │
                       │                                            │
                       └──────────────┬─────────────────────────────┘
                                      │
                            ┌─────────▼─────────┐
                            │   FEEDBACK LOOP   │
                            │                   │
                            │  Engagement data   │──────▶ Informs next
                            │  informs next      │        campaign topic
                            │  content strategy  │        and copy
                            └───────────────────┘
```

### Pipeline Flow

1. **Topic Input** — User enters a blog topic via CLI or web dashboard
2. **Title Options** — AI generates 3 title/angle variants for the user to choose from
3. **Content Generation** — AI produces a blog outline, 400-600 word draft, and 3 persona-specific newsletters
4. **Variant Storage** — All generated options stored in SQLite for comparison and revision
5. **CRM Sync** — Contacts created/updated and segmented by persona
6. **Newsletter Distribution** — Each persona receives their tailored newsletter version
7. **Campaign Logging** — Blog title, newsletter IDs, and send date logged to CRM
8. **Analytics Collection** — Engagement metrics (open/click/unsubscribe rates) collected per persona
9. **AI Summary** — Performance summary generated with cross-persona comparison and recommendations
10. **Optimization** — Historical data analyzed to suggest next topics and improvements

## Tools, APIs, and Models

| Component | Technology |
|-----------|-----------|
| AI Model | Claude (Anthropic SDK) — `claude-sonnet-4-20250514` |
| AI Mode | `live` (real API) or `mock` (no key needed, realistic sample content) |
| Backend | Python + FastAPI (production) / stdlib HTTP server (preview) |
| CRM | HubSpot API v3 (real) + Mock CRM (default) |
| Database | SQLite (campaigns, newsletters, contacts, analytics, variants) |
| HTTP Client | httpx (async) |
| Frontend | Vanilla HTML/CSS/JS single-page dashboard |

## Target Personas

| Persona | Description | Newsletter Tone |
|---------|-------------|-----------------|
| **Creative Professionals** | Designers, writers, video creators | Inspiring, visual, creative-focused |
| **Agency Founders** | Small agency owners focused on growth | Strategic, ROI-driven, growth-oriented |
| **Operations Managers** | Workflow optimizers, process people | Practical, process-oriented, data-driven |

## Assumptions

- **Mock mode is the default** for both AI and CRM — the pipeline runs fully without any API keys
- **Mock AI** generates realistic sample content (blog posts, newsletters, performance summaries) using templates
- **Mock CRM** simulates HubSpot with realistic endpoint payloads and logging
- **Mock contacts** are seeded automatically (9 contacts, 3 per persona)
- **Simulated analytics** generate randomized but realistic engagement metrics
- **Real mode** is available by setting `AI_MODE=live` and/or `CRM_MODE=hubspot` in `.env`
- HubSpot integration uses real API v3 endpoints (contacts, marketing emails, notes)

## Project Structure

```
novamind-pipeline/
├── main.py                  # FastAPI app + CLI entry point
├── serve.py                 # Lightweight HTTP server (stdlib, no deps)
├── db.py                    # SQLite database layer (6 tables)
├── content_generator.py     # AI content generation + variants + revisions
├── pipeline.py              # Full pipeline orchestrator
├── analytics.py             # Performance logging & AI analysis
├── crm/
│   ├── __init__.py          # CRM factory (auto-selects backend)
│   ├── base.py              # Abstract CRM interface
│   ├── hubspot.py           # HubSpot API v3 implementation
│   └── mock.py              # Mock CRM with realistic logging
├── static/
│   └── dashboard.html       # Web dashboard UI
├── data/
│   └── novamind.db          # SQLite database (auto-created)
├── .env.example             # Environment variable template
├── .gitignore               # Excludes .env, data/, __pycache__/
├── requirements.txt         # Python dependencies
└── README.md
```

## Setup & Run

### 1. Install dependencies

```bash
cd novamind-pipeline
pip install -r requirements.txt
```

### 2. Configure environment

```bash
cp .env.example .env
```

Default config uses mock mode (no API keys needed). To use real AI:
```
AI_MODE=live
ANTHROPIC_API_KEY=sk-ant-...
```

To use real HubSpot:
```
CRM_MODE=hubspot
HUBSPOT_API_KEY=pat-...
```

### 3. Run via CLI

```bash
# Run the full pipeline with a topic
python main.py run "AI in creative automation"

# List past campaigns
python main.py campaigns

# Get a detailed campaign report
python main.py report 1

# Get AI optimization suggestions
python main.py optimize
```

### 4. Run the web dashboard

```bash
python main.py serve
# Open http://localhost:8000
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/pipeline/run` | Run the full pipeline `{"topic": "..."}` |
| `GET` | `/api/campaigns` | List all campaigns |
| `GET` | `/api/campaigns/{id}` | Campaign detail with content, analytics, and variants |
| `POST` | `/api/title-options` | Generate 3 blog title options `{"topic": "..."}` |
| `POST` | `/api/revise-newsletter` | Revise a newsletter `{"newsletter_id": 1, "feedback": "..."}` |
| `POST` | `/api/select-variant` | Select a variant `{"variant_id": 1}` |
| `POST` | `/api/optimize` | Get AI optimization suggestions |
| `GET` | `/api/variants/{campaign_id}` | Get all variants for a campaign |
| `GET` | `/api/contacts` | List all contacts |
| `GET` | `/api/analytics` | All analytics history |

## Features

### Core (Requirements 1-3)
- AI blog + newsletter generation with persona customization
- Dual CRM support (HubSpot real API + mock fallback)
- Contact creation, persona segmentation, and targeted distribution
- Campaign logging with blog title, newsletter ID, and send date
- Engagement analytics with AI-powered performance summaries
- Historical data storage for cross-campaign comparison

### Bonus Features (Requirement 4)
- **Content variants** — 3 blog title options with different angles, selectable in the UI
- **Newsletter revisions** — submit feedback on any newsletter to get an AI-revised version
- **AI-driven optimization** — suggests next blog topics based on engagement trends
- **Web dashboard** — trigger pipelines, view campaigns, drill into content/analytics
- **Quick Stats panel** — aggregate metrics across all campaigns at a glance
- **CLI interface** — full pipeline access for scripting and automation
