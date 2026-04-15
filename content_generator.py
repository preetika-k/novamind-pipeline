"""AI content generation using Claude API (with mock fallback)."""

from __future__ import annotations

import json
import os


def _use_mock() -> bool:
    """Use mock AI unless AI_MODE is explicitly set to 'live'."""
    return os.environ.get("AI_MODE", "mock").lower() != "live"

PERSONAS = {
    "creative_professional": {
        "label": "Creative Professionals",
        "description": "Designers, writers, and video creators who want to automate repetitive tasks so they can focus on creative work.",
        "tone": "inspiring, visual, creative-focused",
        "pain_points": "repetitive admin tasks, context-switching, tool overload",
    },
    "agency_founder": {
        "label": "Agency Founders",
        "description": "Small agency owners focused on scaling their business, improving margins, and reducing manual overhead.",
        "tone": "strategic, ROI-driven, growth-oriented",
        "pain_points": "scaling bottlenecks, client management overhead, thin margins",
    },
    "operations_manager": {
        "label": "Operations Managers",
        "description": "Workflow optimizers who manage processes, coordinate teams, and seek efficiency gains.",
        "tone": "practical, process-oriented, data-driven",
        "pain_points": "manual handoffs, inconsistent processes, lack of visibility",
    },
}


def _get_client():
    import anthropic
    return anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))


# ── Mock responses ──────────────────────────────────────────────────────

# Words that should stay uppercase/lowercase in titles
_TITLE_KEEP = {"AI", "API", "CRM", "SaaS", "ROI", "UX", "UI", "SEO", "B2B", "B2C"}
_TITLE_LOWER = {"in", "of", "for", "and", "the", "a", "an", "to", "with", "on", "at", "by", "or"}


def _smart_title(text: str) -> str:
    """Title-case that preserves acronyms like AI, API, CRM and handles hyphens."""
    def _title_word(w):
        upper = w.upper()
        if upper in _TITLE_KEEP:
            return upper
        return w.capitalize()

    words = text.split()
    result = []
    for i, w in enumerate(words):
        if "-" in w:
            result.append("-".join(_title_word(p) for p in w.split("-")))
        elif w.upper() in _TITLE_KEEP:
            result.append(w.upper())
        elif w.lower() in _TITLE_LOWER and i != 0:
            result.append(w.lower())
        else:
            result.append(w.capitalize())
    return " ".join(result)


import random


_BLOG_TEMPLATES = [
    {
        "title_fmt": "Why Creative Agencies Need to Pay Attention to {topic}",
        "outline": [
            "What {topic} Means for the Creative Industry",
            "How Forward-Thinking Agencies Are Adapting",
            "A Practical Roadmap for Your Agency",
        ],
        "intro": (
            "The creative industry is buzzing about {topic} — and for good reason. "
            "As client expectations evolve and the competitive landscape shifts, small agencies "
            "that stay ahead of emerging trends are the ones that thrive."
        ),
        "sections": [
            (
                "What {topic} Means for the Creative Industry",
                "At first glance, {topic} might seem unrelated to the day-to-day work of a design "
                "studio or content agency. But look closer and the connections become clear. Creative "
                "professionals spend an estimated 40% of their time on non-creative tasks: scheduling, "
                "file management, client communication, and invoicing. For a five-person agency, that's "
                "the equivalent of two full-time employees doing administrative work instead of creating. "
                "Understanding how {topic} intersects with workflow automation is becoming essential."
            ),
            (
                "How Forward-Thinking Agencies Are Adapting",
                "Consider a boutique design agency that handles 15 client projects simultaneously. "
                "Before embracing new approaches, their project manager spent hours each week updating "
                "status boards, sending reminder emails, and compiling weekly reports. By integrating "
                "modern tools and platforms like NovaMind, these tasks now happen automatically — status "
                "updates flow from design tool activity, client emails are drafted based on project "
                "milestones, and reports generate themselves from real-time data.\n\n"
                "Another example: a content studio that produces social media assets for multiple brands. "
                "By staying on top of trends, they've been able to analyze past performance data to "
                "suggest optimal posting times, generate caption variations for A/B testing, and flag "
                "brand guideline violations before content goes live."
            ),
            (
                "A Practical Roadmap for Your Agency",
                "The key is starting small. Identify your team's biggest time sink — whether it's "
                "client onboarding, asset organization, or feedback collection — and address that "
                "single workflow first. Measure the hours saved, then expand to the next bottleneck.\n\n"
                "Agencies that embrace this approach report saving 10-15 hours per week within the "
                "first month. That's time your team can reinvest into the creative work that actually "
                "drives revenue and client satisfaction."
            ),
        ],
        "closing": (
            "The bottom line: {topic} isn't just a passing trend. It's a signal of where the "
            "industry is headed — and the agencies that pay attention now will be the ones leading "
            "the pack tomorrow."
        ),
    },
    {
        "title_fmt": "The Small Agency's Guide to {topic} in 2026",
        "outline": [
            "Why {topic} Matters Now More Than Ever",
            "Three Real-World Use Cases for Small Agencies",
            "How to Get Started Without Overwhelm",
        ],
        "intro": (
            "If you run a small creative agency, you've probably heard the buzz around {topic}. "
            "But between client deadlines and keeping the lights on, who has time to figure out "
            "what's hype and what's actually useful? This guide cuts through the noise."
        ),
        "sections": [
            (
                "Why {topic} Matters Now More Than Ever",
                "The creative services market is more competitive than ever. Clients expect faster "
                "turnarounds, lower costs, and higher quality — all at once. Agencies that don't "
                "adapt risk losing contracts to leaner competitors who leverage {topic} effectively.\n\n"
                "A recent industry survey found that 67% of agencies with fewer than 20 employees "
                "plan to invest in automation and new technology within the next 12 months. The "
                "question isn't whether to embrace {topic}, but how quickly you can start."
            ),
            (
                "Three Real-World Use Cases for Small Agencies",
                "First, consider client onboarding. A typical agency spends 3-5 hours per new client "
                "on paperwork, asset collection, and kickoff scheduling. With the right tools, this "
                "drops to under 30 minutes.\n\n"
                "Second, think about content production workflows. One social media agency reduced "
                "their content approval cycle from 5 days to 1 by automating review routing and "
                "feedback collection through NovaMind.\n\n"
                "Third, look at reporting. Instead of spending Friday afternoons building client "
                "reports manually, automated dashboards pull real-time data and generate summaries "
                "that clients can access anytime."
            ),
            (
                "How to Get Started Without Overwhelm",
                "Don't try to automate everything at once. Pick your single most painful workflow — "
                "the one that makes you groan every Monday morning — and start there. Most agencies "
                "see ROI within the first two weeks.\n\n"
                "Set a 30-day goal: automate one workflow, measure the time saved, and use those "
                "hours to tackle the next bottleneck. Compound improvements add up fast."
            ),
        ],
        "closing": (
            "The agencies winning in 2026 aren't necessarily the biggest or the most creative. "
            "They're the ones that work the smartest. {topic} is your lever — start pulling it."
        ),
    },
    {
        "title_fmt": "How {topic} Is Reshaping the Future of Creative Work",
        "outline": [
            "The Old Way vs. the New Way",
            "What Leading Agencies Are Doing Differently",
            "Your Next Steps: From Insight to Action",
        ],
        "intro": (
            "The way creative agencies operate is undergoing a fundamental shift. At the center "
            "of this transformation? {topic}. Here's what every agency leader needs to know — and "
            "more importantly, what to do about it."
        ),
        "sections": [
            (
                "The Old Way vs. the New Way",
                "Traditional creative agencies run on talent and hustle. Designers sketch, writers "
                "write, project managers juggle spreadsheets, and everyone stays late to meet deadlines. "
                "It works — until it doesn't.\n\n"
                "The new model keeps the talent but replaces the hustle with systems. {topic} enables "
                "agencies to automate the 40% of work that doesn't require human creativity: status "
                "updates, file organization, scheduling, invoicing, and routine client communication."
            ),
            (
                "What Leading Agencies Are Doing Differently",
                "Top-performing agencies share three habits. First, they audit their time ruthlessly, "
                "tracking exactly where hours go each week. Second, they automate the lowest-value "
                "tasks first, freeing up capacity for higher-margin creative work.\n\n"
                "Third — and this is where {topic} comes in — they use intelligent tools like NovaMind "
                "to connect their workflows end-to-end. When a designer marks a task complete, the "
                "client gets an automatic update. When a project hits a milestone, the next phase "
                "kicks off without anyone sending an email. The result: 30% more throughput with "
                "the same team size."
            ),
            (
                "Your Next Steps: From Insight to Action",
                "Reading about {topic} is step zero. Here's step one: this week, track how your team "
                "spends their time for just three days. You'll quickly spot the repetitive tasks that "
                "are eating your margins.\n\n"
                "Step two: pick one of those tasks and set up an automated workflow. Start simple — "
                "even automating a single email sequence or status update saves hours each month. "
                "Step three: measure, iterate, and expand."
            ),
        ],
        "closing": (
            "The future of creative work isn't about doing more — it's about removing the friction "
            "that slows your team down. {topic} is the key. The only question is: will you lead the "
            "change, or watch your competitors do it first?"
        ),
    },
    {
        "title_fmt": "5 Ways {topic} Will Impact Your Agency This Year",
        "outline": [
            "Smarter Client Communication",
            "Faster Content Production Cycles",
            "Better Resource Allocation",
            "Enhanced Creative Quality",
            "Stronger Client Retention",
        ],
        "intro": (
            "Change is coming to the creative agency world — and {topic} is leading the charge. "
            "Whether you're a two-person studio or a 20-person shop, these five shifts will affect "
            "how you work, win clients, and grow."
        ),
        "sections": [
            (
                "Smarter Client Communication",
                "The days of endless email chains and missed Slack messages are numbered. Agencies "
                "leveraging {topic} are automating client updates, scheduling check-ins based on "
                "project milestones, and using AI-generated status reports that take seconds instead "
                "of hours. One agency reported cutting client communication overhead by 60% in the "
                "first month."
            ),
            (
                "Faster Content Production Cycles",
                "Speed matters. Clients want faster turnarounds without sacrificing quality. By "
                "integrating {topic} into your production pipeline, you can automate asset resizing, "
                "generate first-draft copy for review, and streamline approval workflows. A content "
                "studio using NovaMind cut their average project delivery time from 10 days to 6."
            ),
            (
                "Better Resource Allocation",
                "Most agency owners have no idea where their team's time actually goes. {topic} "
                "changes that with automatic time tracking, workload balancing, and capacity "
                "forecasting. When you can see bottlenecks before they happen, you can redistribute "
                "work proactively instead of reactively."
            ),
            (
                "Enhanced Creative Quality",
                "Here's the counterintuitive truth: automation makes creative work better, not worse. "
                "When designers aren't drowning in admin tasks, they produce more thoughtful, polished "
                "work. When writers aren't context-switching between 12 projects, their copy is sharper. "
                "{topic} doesn't replace creativity — it protects it."
            ),
            (
                "Stronger Client Retention",
                "Clients don't leave because your designs aren't good enough. They leave because of "
                "missed deadlines, poor communication, and inconsistent delivery. Every one of those "
                "problems is a process problem — and {topic} solves process problems at scale."
            ),
        ],
        "closing": (
            "The agencies that thrive this year won't be the ones with the biggest budgets or the "
            "fanciest portfolios. They'll be the ones that work smarter. {topic} is the competitive "
            "edge you've been looking for — and the window to adopt early is closing fast."
        ),
    },
    {
        "title_fmt": "{topic}: What Every Creative Team Should Know Right Now",
        "outline": [
            "The Shift That's Already Happening",
            "Why Most Agencies Are Behind",
            "The Quick-Win Strategy That Actually Works",
        ],
        "intro": (
            "There's a quiet revolution happening in creative agencies — and it's powered by {topic}. "
            "Some teams are already reaping the benefits. Most are still on the sidelines. Here's "
            "what you need to know to stay ahead."
        ),
        "sections": [
            (
                "The Shift That's Already Happening",
                "According to recent industry data, creative agencies that adopt modern automation "
                "tools see an average productivity increase of 35% within 90 days. That's not a "
                "marginal improvement — it's a fundamental shift in how work gets done.\n\n"
                "The core insight: {topic} isn't about replacing people. It's about eliminating the "
                "low-value work that burns people out. Filing, tagging, scheduling, reporting — these "
                "are the tasks that drain your team's energy without adding creative value."
            ),
            (
                "Why Most Agencies Are Behind",
                "The biggest barrier isn't technology — it's mindset. Many agency leaders think "
                "automation is only for large enterprises with dedicated IT teams. That used to be "
                "true. It's not anymore.\n\n"
                "Platforms like NovaMind are designed specifically for small creative teams. No "
                "engineering degree required. No six-month implementation timeline. You can set up "
                "your first automated workflow in under an hour and see results the same week.\n\n"
                "The real risk isn't moving too fast — it's standing still while competitors "
                "quietly adopt {topic} and start undercutting your turnaround times."
            ),
            (
                "The Quick-Win Strategy That Actually Works",
                "Forget the grand digital transformation plan. Start with one workflow. Just one.\n\n"
                "Pick the task your team complains about most — whether it's weekly reporting, "
                "content approvals, or client onboarding paperwork. Automate that single pain point "
                "and track the time saved for 30 days.\n\n"
                "Here's what typically happens: the team saves 5-8 hours in week one. By week four, "
                "they've identified three more workflows they want to automate. The momentum builds "
                "itself. That's the power of starting small with {topic}."
            ),
        ],
        "closing": (
            "The creative agencies that will dominate the next decade are building their advantage "
            "right now, one automated workflow at a time. {topic} is the foundation. The question "
            "is whether you'll build on it today or play catch-up tomorrow."
        ),
    },
    {
        "title_fmt": "Stop Wasting Time: How {topic} Saves Agencies 15+ Hours a Week",
        "outline": [
            "Where Those 15 Hours Are Hiding",
            "The Automation Stack That Changes Everything",
            "Real Numbers From Real Agencies",
        ],
        "intro": (
            "Fifteen hours. That's how much time the average small creative agency wastes every week "
            "on tasks that could be automated. Multiply that by 50 weeks and you're looking at 750 "
            "hours a year — nearly 19 full work weeks. {topic} can give that time back."
        ),
        "sections": [
            (
                "Where Those 15 Hours Are Hiding",
                "They're not in one big chunk — that's why most agency owners don't notice them. "
                "They're scattered across dozens of micro-tasks: 20 minutes updating a project "
                "board, 15 minutes writing a status email, 30 minutes compiling a report, 10 minutes "
                "scheduling a meeting.\n\n"
                "Individually, each task feels quick. Collectively, they're a full-time employee's "
                "worth of non-creative work every single week. And here's the uncomfortable truth: "
                "your most talented (and most expensive) people are doing most of it."
            ),
            (
                "The Automation Stack That Changes Everything",
                "The modern agency automation stack has three layers. First, workflow automation: "
                "tools like NovaMind that connect your project management, communication, and "
                "delivery tools so data flows automatically between them.\n\n"
                "Second, content automation: AI-assisted drafting, auto-resizing, template systems "
                "that handle the repetitive 80% so your team can focus on the creative 20%.\n\n"
                "Third, reporting automation: dashboards that update themselves, client reports that "
                "generate on schedule, and analytics that surface insights without manual analysis. "
                "{topic} ties all three layers together."
            ),
            (
                "Real Numbers From Real Agencies",
                "A branding agency in Austin saved 12 hours per week by automating client onboarding "
                "and feedback collection. A social media shop in London cut their content production "
                "time by 40% using AI-assisted caption generation and auto-scheduling.\n\n"
                "The pattern is consistent: agencies that embrace {topic} see measurable time savings "
                "within the first two weeks. Not months. Weeks. The ROI isn't theoretical — it shows "
                "up in your team's calendar almost immediately."
            ),
        ],
        "closing": (
            "Those 15 hours aren't just lost time — they're lost revenue, lost creativity, and "
            "lost competitive edge. {topic} is how you reclaim them. Start this week. Your future "
            "self will thank you."
        ),
    },
]


def _mock_blog(topic: str) -> dict:
    t = _smart_title(topic)
    template = random.choice(_BLOG_TEMPLATES)
    title = template["title_fmt"].format(topic=t)
    outline = [s.format(topic=t) for s in template["outline"]]
    draft_parts = [f"# {title}\n\n{template['intro'].format(topic=topic)}"]
    for heading, body in template["sections"]:
        draft_parts.append(f"\n\n## {heading.format(topic=t)}\n\n{body.format(topic=topic)}")
    draft_parts.append(f"\n\n{template['closing'].format(topic=topic)}")

    return {
        "title": title,
        "outline": outline,
        "draft": "".join(draft_parts),
    }


def _mock_newsletters(blog_title: str, blog_draft: str) -> list:
    return [
        {
            "persona": "creative_professional",
            "subject": f"Spend less time on busywork, more time creating",
            "body": (
                f"**{blog_title}**\n\n"
                "You didn't become a designer/writer/creator to spend your days on admin tasks. "
                "Yet studies show creatives lose 40% of their time to non-creative work.\n\n"
                "Our latest blog explores how AI automation is giving creative professionals "
                "their time back — from auto-organizing assets to generating first-draft client "
                "emails based on your project progress.\n\n"
                "One design agency saved 12 hours per week just by automating their status updates "
                "and feedback collection. Imagine what you could create with that extra time.\n\n"
                "**[Read the full post →]**\n\n"
                "— The NovaMind Team"
            ),
        },
        {
            "persona": "agency_founder",
            "subject": f"Save 15 hrs/week: the automation playbook for growing agencies",
            "body": (
                f"**{blog_title}**\n\n"
                "As an agency founder, every hour your team spends on admin is margin you're "
                "leaving on the table. The math is simple: a 5-person team losing 40% to "
                "non-creative tasks = 2 full-time salaries spent on work a machine could do.\n\n"
                "In our latest blog, we break down the exact automation roadmap agencies are using "
                "to reclaim 10-15 hours per week — starting with the highest-impact workflow first.\n\n"
                "The ROI is hard to ignore: less overhead, faster delivery, happier clients, "
                "and a team that can take on more projects without hiring.\n\n"
                "**[Read the growth playbook →]**\n\n"
                "— The NovaMind Team"
            ),
        },
        {
            "persona": "operations_manager",
            "subject": f"Eliminate manual handoffs with AI-powered workflows",
            "body": (
                f"**{blog_title}**\n\n"
                "If you're tired of chasing status updates, manually routing files, and compiling "
                "reports that are outdated by the time they're sent — this one's for you.\n\n"
                "Our latest blog dives into how operations managers at creative agencies are using "
                "AI automation to build self-updating dashboards, auto-trigger task handoffs, and "
                "generate real-time project reports.\n\n"
                "The key insight: start by automating your single biggest bottleneck, measure the "
                "time saved, then expand systematically. One ops manager cut their weekly reporting "
                "time from 4 hours to 15 minutes.\n\n"
                "**[See the full workflow breakdown →]**\n\n"
                "— The NovaMind Team"
            ),
        },
    ]


def _mock_performance_summary(topic: str, analytics: list) -> str:
    if not analytics:
        return "No analytics data available."
    best = max(analytics, key=lambda a: a.get("click_rate", 0))
    worst = min(analytics, key=lambda a: a.get("click_rate", 0))
    avg_open = sum(a.get("open_rate", 0) for a in analytics) / len(analytics)
    return (
        f"Campaign '{topic}' achieved an average open rate of {avg_open:.1f}% across all segments. "
        f"The {best['persona'].replace('_', ' ')} segment led with a {best.get('click_rate', 0)}% "
        f"click rate, while {worst['persona'].replace('_', ' ')} trailed at {worst.get('click_rate', 0)}%. "
        f"Recommendation: tailor next week's content to emphasize "
        f"{'visual case studies and creative examples' if best['persona'] == 'creative_professional' else 'ROI metrics and growth data' if best['persona'] == 'agency_founder' else 'process diagrams and efficiency stats'} "
        f"to maintain engagement in the top segment, while testing more "
        f"{'actionable tips' if worst['persona'] == 'creative_professional' else 'concrete numbers' if worst['persona'] == 'agency_founder' else 'visual content'} "
        f"for the underperforming group."
    )


def _mock_optimization(analytics_history: list) -> str:
    return (
        "## Performance Summary\n\n"
        "Across recent campaigns, Creative Professionals consistently show the highest open rates, "
        "suggesting strong subject line resonance. Agency Founders have the best click-through rates, "
        "indicating content relevance. Operations Managers show steady but lower engagement — "
        "consider more actionable, tactical content for this segment.\n\n"
        "## Suggested Blog Topics for Next Week\n\n"
        "1. **5 Workflow Automations Every Creative Agency Should Set Up Today** — "
        "Tactical, actionable content tends to drive higher clicks across all personas.\n\n"
        "2. **Case Study: How a 3-Person Agency Scaled to 20 Clients Without Hiring** — "
        "Agency Founders respond strongly to concrete growth stories with real numbers.\n\n"
        "3. **The Hidden Cost of Context-Switching (And How to Eliminate It)** — "
        "Targets the Creative Professional pain point with data-backed insights.\n\n"
        "## Persona-Specific Recommendations\n\n"
        "- **Creative Professionals**: Use more visual examples and before/after comparisons. "
        "This segment responds to aspirational content.\n"
        "- **Agency Founders**: Lead with ROI numbers in subject lines. Include specific "
        "time/money savings in the first paragraph.\n"
        "- **Operations Managers**: Add checklists and step-by-step guides. This segment "
        "wants actionable frameworks, not high-level thought pieces."
    )


# ── Public API (auto-selects mock or real) ──────────────────────────────

def generate_blog(topic: str) -> dict:
    """Generate a blog post outline and draft (400-600 words)."""
    if _use_mock():
        return _mock_blog(topic)

    client = _get_client()
    message = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=2000,
        messages=[{
            "role": "user",
            "content": f"""You are a content strategist for NovaMind, an AI startup that helps small creative agencies automate their daily workflows (combining project management, automation, and AI assistance).

Write a blog post about the topic: "{topic}"

Requirements:
- The blog should be 400-600 words
- Target audience: small creative agencies and their teams
- Tone: informative, forward-thinking, approachable
- Include practical examples relevant to creative agencies

Return your response as JSON with this exact structure:
{{
  "title": "Blog post title",
  "outline": ["Section 1 heading", "Section 2 heading", "Section 3 heading"],
  "draft": "The full blog post text in markdown format"
}}

Return ONLY valid JSON, no other text.""",
        }],
    )
    text = message.content[0].text.strip()
    if text.startswith("```"):
        text = text.split("\n", 1)[1].rsplit("```", 1)[0].strip()
    return json.loads(text)


def generate_newsletters(blog_title: str, blog_draft: str) -> list[dict]:
    """Generate three newsletter versions of the blog, one per persona."""
    if _use_mock():
        return _mock_newsletters(blog_title, blog_draft)

    client = _get_client()
    persona_descriptions = "\n".join(
        f"- **{key}** ({p['label']}): {p['description']} Tone: {p['tone']}. Pain points: {p['pain_points']}."
        for key, p in PERSONAS.items()
    )
    message = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=3000,
        messages=[{
            "role": "user",
            "content": f"""You are a marketing copywriter for NovaMind, an AI startup helping creative agencies automate workflows.

Given this blog post, create three short newsletter versions — one for each persona below.

Blog title: "{blog_title}"
Blog content:
{blog_draft}

Personas:
{persona_descriptions}

Each newsletter should:
- Have a compelling, persona-specific subject line
- Be 150-250 words
- Highlight the aspects of the blog most relevant to that persona
- Include a clear call-to-action
- Match the persona's preferred tone

Return your response as a JSON array with this exact structure:
[
  {{"persona": "creative_professional", "subject": "Subject line", "body": "Newsletter body in markdown"}},
  {{"persona": "agency_founder", "subject": "Subject line", "body": "Newsletter body in markdown"}},
  {{"persona": "operations_manager", "subject": "Subject line", "body": "Newsletter body in markdown"}}
]

Return ONLY valid JSON, no other text.""",
        }],
    )
    text = message.content[0].text.strip()
    if text.startswith("```"):
        text = text.split("\n", 1)[1].rsplit("```", 1)[0].strip()
    return json.loads(text)


def generate_optimization_suggestions(analytics_history: list[dict]) -> str:
    """Analyze past campaign performance and suggest next topics."""
    if _use_mock():
        return _mock_optimization(analytics_history)

    client = _get_client()
    history_text = json.dumps(analytics_history, indent=2, default=str)
    message = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=1500,
        messages=[{
            "role": "user",
            "content": f"""You are a marketing analyst for NovaMind (AI workflow automation for creative agencies).

Analyze the following campaign performance history and provide:
1. A brief performance summary across personas
2. Three suggested blog topics for next week, with reasoning based on engagement trends
3. Specific recommendations for improving each persona's engagement

Campaign history:
{history_text}

Be specific and data-driven in your analysis. Reference actual numbers from the data.""",
        }],
    )
    return message.content[0].text


def generate_performance_summary(campaign_topic: str, analytics: list[dict]) -> str:
    """Generate an AI-powered performance summary for a single campaign."""
    if _use_mock():
        return _mock_performance_summary(campaign_topic, analytics)

    client = _get_client()
    metrics_text = json.dumps(analytics, indent=2, default=str)
    message = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=800,
        messages=[{
            "role": "user",
            "content": f"""You are a marketing analyst. Provide a brief (3-5 sentence) performance summary for this email campaign.

Campaign topic: "{campaign_topic}"

Performance by persona:
{metrics_text}

Compare persona performance, highlight the best-performing segment, and give one actionable recommendation for next time. Be specific with numbers.""",
        }],
    )
    return message.content[0].text


# ── Variants & Revisions ────────────────────────────────────────────────

def generate_blog_title_options(topic: str) -> list[dict]:
    """Generate 3 blog title/angle options for a topic."""
    if _use_mock():
        t = _smart_title(topic)
        return [
            {"title": f"Why Creative Agencies Need to Pay Attention to {t}",
             "angle": "Trend-awareness angle — positions the reader as forward-thinking"},
            {"title": f"The Agency Owner's Guide to {t} in 2026",
             "angle": "Practical guide angle — promises actionable, structured advice"},
            {"title": f"{t} Is Changing How Creative Teams Work (Here's What to Do About It)",
             "angle": "Urgency angle — implies they're already behind if not acting"},
        ]

    client = _get_client()
    message = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=800,
        messages=[{
            "role": "user",
            "content": f"""Generate 3 different blog post title options for the topic "{topic}" targeting small creative agencies.
Each should take a different angle (e.g., trend piece, practical guide, thought leadership).

Return as JSON array: [{{"title": "...", "angle": "one-line description of the angle"}}]
Return ONLY valid JSON.""",
        }],
    )
    text = message.content[0].text.strip()
    if text.startswith("```"):
        text = text.split("\n", 1)[1].rsplit("```", 1)[0].strip()
    return json.loads(text)


def generate_newsletter_revision(original_body: str, persona: str, feedback: str) -> dict:
    """Revise a newsletter based on user feedback."""
    if _use_mock():
        persona_label = PERSONAS.get(persona, {}).get("label", persona)
        return {
            "subject": f"[Revised] Updated newsletter for {persona_label}",
            "body": (
                f"**Revised based on feedback:** {feedback}\n\n"
                f"{original_body}\n\n"
                "---\n"
                f"*This version has been updated to incorporate the following feedback: {feedback}. "
                "The core message remains the same, but the tone and emphasis have been adjusted "
                "to better resonate with the target audience.*"
            ),
        }
