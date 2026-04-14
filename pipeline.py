"""Pipeline orchestrator — runs the full content generation, distribution, and analytics flow."""

from __future__ import annotations

import logging
from datetime import datetime

import db
from content_generator import PERSONAS, generate_blog, generate_newsletters, generate_blog_title_options
from crm import get_crm
from analytics import collect_and_store_analytics, get_optimization_report

log = logging.getLogger("novamind.pipeline")


async def run_pipeline(topic: str) -> dict:
    """Execute the full marketing pipeline for a given topic.

    Steps:
    1. Generate blog post via Claude
    2. Generate persona-specific newsletters via Claude
    3. Sync contacts to CRM
    4. Send newsletters via CRM
    5. Log the campaign in CRM
    6. Collect analytics and generate AI summary

    Returns a dict with campaign details and results.
    """
    log.info(f"=== Starting pipeline for topic: '{topic}' ===")

    # Step 1: Generate blog
    log.info("[1/6] Generating blog post...")
    blog = generate_blog(topic)
    log.info(f"  Blog title: {blog['title']}")
    log.info(f"  Outline: {blog['outline']}")

    # Step 2: Store campaign
    campaign_id = db.create_campaign(
        topic=topic,
        blog_title=blog["title"],
        blog_outline="\n".join(f"- {s}" for s in blog["outline"]),
        blog_draft=blog["draft"],
    )
    log.info(f"  Campaign ID: {campaign_id}")

    # Step 2b: Generate title options and store as variants
    log.info("  Generating title options...")
    title_options = generate_blog_title_options(topic)
    for i, opt in enumerate(title_options):
        vid = db.create_variant(
            campaign_id, "blog_title", opt["title"],
            title=opt.get("angle", ""),
        )
        if opt["title"] == blog["title"]:
            db.select_variant(vid)

    # Store the blog draft as a variant too
    db.create_variant(campaign_id, "blog_draft", blog["draft"], title=blog["title"])

    # Step 3: Generate newsletters
    log.info("[2/6] Generating persona newsletters...")
    newsletters = generate_newsletters(blog["title"], blog["draft"])
    newsletter_ids = {}
    for nl in newsletters:
        nl_id = db.create_newsletter(campaign_id, nl["persona"], nl["subject"], nl["body"])
        newsletter_ids[nl["persona"]] = nl_id
        # Store as variant
        db.create_variant(campaign_id, "newsletter", nl["body"], title=nl["subject"], persona=nl["persona"])
        log.info(f"  Newsletter for {nl['persona']}: '{nl['subject']}'")

    # Step 4: Sync contacts to CRM
    log.info("[3/6] Syncing contacts to CRM...")
    crm = get_crm()
    for persona_key in PERSONAS:
        contacts = db.get_contacts_by_persona(persona_key)
        for contact in contacts:
            crm_id = await crm.create_or_update_contact(
                contact["email"], contact["first_name"], contact["last_name"], persona_key
            )
            db.upsert_contact(
                contact["email"], contact["first_name"], contact["last_name"],
                persona_key, crm_id,
            )

    # Step 5: Send newsletters
    log.info("[4/6] Sending newsletters...")
    for nl in newsletters:
        persona = nl["persona"]
        contacts = db.get_contacts_by_persona(persona)
        crm_email_id = await crm.send_newsletter(persona, nl["subject"], nl["body"], contacts)
        nl_id = newsletter_ids[persona]
        db.update_newsletter_crm_id(nl_id, crm_email_id)

    # Step 6: Log campaign in CRM
    log.info("[5/6] Logging campaign in CRM...")
    db.update_campaign_status(campaign_id, "sent")
    campaign = db.get_campaign(campaign_id)
    await crm.log_campaign({
        "blog_title": blog["title"],
        "topic": topic,
        "sent_at": campaign["sent_at"],
        "newsletter_count": len(newsletters),
    })

    # Step 7: Collect analytics
    log.info("[6/6] Collecting analytics and generating performance summary...")
    analytics = await collect_and_store_analytics(campaign_id)

    # Get the AI summary
    analytics_rows = db.get_analytics_for_campaign(campaign_id)
    ai_summary = analytics_rows[0].get("ai_summary", "") if analytics_rows else ""

    result = {
        "campaign_id": campaign_id,
        "blog_title": blog["title"],
        "blog_outline": blog["outline"],
        "newsletters_sent": len(newsletters),
        "analytics": analytics,
        "ai_summary": ai_summary,
    }

    log.info(f"=== Pipeline complete for campaign {campaign_id} ===")
    return result


async def optimize_next() -> str:
    """Get AI-powered optimization suggestions based on past campaign performance."""
    return await get_optimization_report()
