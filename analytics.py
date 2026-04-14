"""Performance logging and AI-powered analysis."""

from __future__ import annotations

import logging

import db
from content_generator import generate_performance_summary, generate_optimization_suggestions
from crm import get_crm

log = logging.getLogger("novamind.analytics")


async def collect_and_store_analytics(campaign_id: int) -> list[dict]:
    """Fetch analytics for each newsletter in a campaign, store results, and generate AI summary."""
    campaign = db.get_campaign(campaign_id)
    if not campaign:
        raise ValueError(f"Campaign {campaign_id} not found")

    newsletters = db.get_newsletters_for_campaign(campaign_id)
    if not newsletters:
        raise ValueError(f"No newsletters found for campaign {campaign_id}")

    crm = get_crm()
    all_analytics = []

    for nl in newsletters:
        crm_email_id = nl.get("crm_email_id", "")
        metrics = await crm.get_email_analytics(crm_email_id)

        log.info(
            f"[Analytics] Campaign {campaign_id} / {nl['persona']}: "
            f"opens={metrics['open_rate']}%, clicks={metrics['click_rate']}%"
        )

        db.save_analytics(
            campaign_id=campaign_id,
            newsletter_id=nl["id"],
            persona=nl["persona"],
            metrics=metrics,
        )

        all_analytics.append({"persona": nl["persona"], **metrics})

    # Generate AI performance summary
    summary = generate_performance_summary(campaign["topic"], all_analytics)
    log.info(f"[Analytics] AI Summary for campaign {campaign_id}: {summary[:100]}...")

    # Update the analytics records with the summary
    analytics_rows = db.get_analytics_for_campaign(campaign_id)
    if analytics_rows:
        conn = db.get_connection()
        conn.execute(
            "UPDATE analytics SET ai_summary = ? WHERE campaign_id = ?",
            (summary, campaign_id),
        )
        conn.commit()
        conn.close()

    return all_analytics


def get_campaign_report(campaign_id: int) -> dict:
    """Get a full report for a campaign including content, analytics, and AI summary."""
    campaign = db.get_campaign(campaign_id)
    if not campaign:
        return {}

    newsletters = db.get_newsletters_for_campaign(campaign_id)
    analytics = db.get_analytics_for_campaign(campaign_id)

    ai_summary = ""
    if analytics:
        ai_summary = analytics[0].get("ai_summary", "")

    variants = db.get_variants(campaign_id)

    return {
        "campaign": campaign,
        "newsletters": newsletters,
        "analytics": analytics,
        "ai_summary": ai_summary,
        "variants": variants,
    }


async def get_optimization_report() -> str:
    """Generate optimization suggestions based on all historical analytics."""
    all_analytics = db.get_all_analytics()
    if not all_analytics:
        return "No campaign data available yet. Run at least one campaign first."

    return generate_optimization_suggestions(all_analytics)
