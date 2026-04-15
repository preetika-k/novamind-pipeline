# NovaMind AI Marketing Pipeline — Take-Home Submission

Preetika Kaur | Content & Growth Analyst Intern — Palona AI

---

## Overview

I built an end-to-end AI marketing pipeline for NovaMind that automates blog content creation, newsletter distribution across segmented personas, and performance analysis with AI-powered optimization recommendations.

## Links

- GitHub: https://github.com/preetika-k/novamind-pipeline
- Demo Video: [Loom link here]

## What It Does

1. Enter a topic — the system generates a blog post (outline + 400-600 word draft) and three persona-specific newsletters
2. CRM distribution — contacts are synced, segmented by persona, and each group receives their tailored newsletter
3. Analytics — engagement metrics are collected per persona and an AI summary compares performance with actionable recommendations
4. Optimization — historical data is analyzed to suggest future topics and content strategy improvements

## Architecture

Topic Input → AI Content Generation → CRM Distribution → Performance Analytics → Optimization Loop (feeds back into next campaign)

## Tools & Technologies

- AI Content: Claude API (Anthropic SDK) with mock fallback
- CRM: HubSpot API v3 + mock backend
- Database: SQLite
- Backend: Python, FastAPI
- Frontend: Vanilla HTML/CSS/JS dashboard

## Three Target Personas

- Creative Professionals — designers, writers, video creators (inspiring, visual tone)
- Agency Founders — small agency owners (strategic, ROI-driven tone)
- Operations Managers — workflow optimizers (practical, data-driven tone)

## Key Features

- Full pipeline from topic → blog → newsletters → CRM → analytics in one click
- 3 blog title variants with different angles (selectable in UI)
- Newsletter revision system — submit feedback to get AI-revised copy
- AI-powered content optimizer that suggests next topics based on engagement trends
- Web dashboard + CLI interface
- Dual-mode: works with real APIs (Claude + HubSpot) or fully mocked for demo

## Assumptions

- Mock mode is the default — the pipeline runs end-to-end without any API keys
- 9 mock contacts are seeded (3 per persona)
- Engagement metrics are simulated with realistic ranges
- Real API mode is available by setting AI_MODE=live and CRM_MODE=hubspot in .env

## How to Run

1. cd novamind-pipeline
2. pip install -r requirements.txt
3. cp .env.example .env
4. python main.py serve (web dashboard at localhost:8000)
5. python main.py run "topic" (CLI mode)
