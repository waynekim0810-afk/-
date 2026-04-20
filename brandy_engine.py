"""
🐕 Brandy Content Engine — Multi-Agent System

A desktop-resident multi-agent system that generates content for
Brandy across Instagram, TikTok, and YouTube.

Agents:
  1. Trend Scout     — Research trending pet content & generate ideas
  2. Script Writer   — Write platform-specific scripts & captions
  3. Hashtag Engine  — Generate optimized hashtags & SEO descriptions
  4. Visual Director — Create thumbnail/cover image concepts
  5. Schedule Planner— Plan weekly content calendar
  6. Orchestrator    — Coordinates all agents end-to-end

Requirements:
  pip install anthropic

Usage:
  python brandy_engine.py                     # Interactive mode
  python brandy_engine.py --batch             # Full pipeline, no pauses
  python brandy_engine.py --agent trend       # Run single agent
  python brandy_engine.py --topic "bath time" # Start with a topic
"""

import anthropic
import json
import os
import sys
import argparse
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional

# ─── Configuration ──────────────────────────────────────────────────────────

MODEL = "claude-sonnet-4-20250514"
OUTPUT_DIR = Path.home() / "BrandyContent"
MAX_TOKENS = 4096

# Brandy's profile — customize this!
BRANDY_PROFILE = """
Name: Brandy
Personality: Goofy — always clowning around, big derpy energy
Breed: Greyhound
Age: 5
Favorite things: Toys, treats, walkies, spiky plants
Funny quirks: Brindle coat that makes her look extra dramatic; classic greyhound
  zoomies-to-dead-sleep pipeline; obsessed with spiky plants for no reason
Owner voice/tone: Wholesome and warm — celebrating the weird, wonderful greyhound life
Target audience: Dog lovers, greyhound lovers, sighthound fans
"""

PLATFORM_SPECS = {
    "instagram_reel": {
        "name": "Instagram Reel",
        "max_length": "90 seconds",
        "style": "Quick hook in first 1-2 seconds, trending audio friendly, visual-first",
        "hashtag_count": "20-25",
    },
    "tiktok": {
        "name": "TikTok",
        "max_length": "60 seconds ideal, up to 3 min",
        "style": "Raw/authentic feel, text overlays, trending sounds, fast-paced",
        "hashtag_count": "4-6",
    },
    "youtube_short": {
        "name": "YouTube Short",
        "max_length": "60 seconds",
        "style": "Strong hook, satisfying payoff, works without sound",
        "hashtag_count": "3-5",
    },
    "youtube_video": {
        "name": "YouTube Video",
        "max_length": "8-15 minutes",
        "style": "Narrative arc, personality-driven, good intro/outro, chapters",
        "hashtag_count": "5-8",
    },
    "instagram_post": {
        "name": "Instagram Photo Post",
        "max_length": "N/A (photo + caption)",
        "style": "Eye-catching photo, storytelling caption, call to action",
        "hashtag_count": "20-25",
    },
    "instagram_story": {
        "name": "Instagram Story",
        "max_length": "15 seconds per slide",
        "style": "Casual, behind-the-scenes, polls/questions, authentic",
        "hashtag_count": "2-3",
    },
}

# ─── Agent Base ─────────────────────────────────────────────────────────────

class Agent:
    """Base class for all agents in the Brandy Content Engine."""

    def __init__(self, name: str, emoji: str, role: str, system_prompt: str):
        self.name = name
        self.emoji = emoji
        self.role = role
        self.system_prompt = system_prompt
        self.client = anthropic.Anthropic()  # Uses ANTHROPIC_API_KEY env var

    def run(self, user_prompt: str, context: dict = None) -> str:
        """Execute this agent's task via the Claude API."""
        print(f"\n{'='*60}")
        print(f"  {self.emoji}  {self.name} — {self.role}")
        print(f"{'='*60}")
        print(f"  Working...\n")

        messages = [{"role": "user", "content": user_prompt}]

        try:
            response = self.client.messages.create(
                model=MODEL,
                max_tokens=MAX_TOKENS,
                system=self.system_prompt,
                messages=messages,
            )
            result = response.content[0].text
            print(f"  ✅ {self.name} complete.\n")
            return result

        except anthropic.APIError as e:
            print(f"  ❌ API Error in {self.name}: {e}")
            return f"ERROR: {e}"


# ─── Agent Definitions ──────────────────────────────────────────────────────

class TrendScout(Agent):
    def __init__(self):
        super().__init__(
            name="Trend Scout",
            emoji="🔍",
            role="Research & Ideation",
            system_prompt=f"""You are the Trend Scout agent for a dog content creator.

Your job: Generate 10 creative content ideas for a dog named Brandy.

{BRANDY_PROFILE}

For each idea, provide:
1. **Idea Title** — catchy, specific
2. **Platform** — which platform(s) it works best on (Instagram Reel, TikTok, YouTube Short, YouTube Video, Instagram Post, Instagram Story)
3. **Format** — what type of content (challenge, day-in-the-life, tutorial, reaction, transformation, etc.)
4. **Hook** — the first 2-3 seconds / opening line that grabs attention
5. **Why it works** — what trend or audience psychology it taps into
6. **Difficulty** — Easy / Medium / Hard (filming complexity)

Think about:
- Current trending formats on pet/dog social media
- Seasonal relevance
- Relatable "dog parent" moments
- Funny/heartwarming content that gets shared
- Content that works across multiple platforms

Output as a numbered list with clear formatting.""",
        )

    def run(self, topic: str = None, context: dict = None) -> str:
        prompt = "Generate 10 content ideas for Brandy this week."
        if topic:
            prompt += f"\n\nFocus area or theme: {topic}"
        return super().run(prompt, context)


class ScriptWriter(Agent):
    def __init__(self):
        super().__init__(
            name="Script Writer",
            emoji="✍️",
            role="Scripts & Storytelling",
            system_prompt=f"""You are the Script Writer agent for a dog content creator.

Your job: Take content ideas and write complete, ready-to-film scripts.

{BRANDY_PROFILE}

Platform specifications:
{json.dumps(PLATFORM_SPECS, indent=2)}

For each script, provide:
1. **Title** — the working title
2. **Platform** — target platform
3. **Duration** — estimated length
4. **Script** — the full script including:
   - HOOK (first 1-3 seconds — most important part)
   - BODY (main content with shot descriptions)
   - CTA (call to action / ending)
5. **Shot List** — specific shots needed
6. **Audio/Music Notes** — trending sounds or music style
7. **Text Overlays** — any on-screen text needed
8. **Props/Setup Needed** — what to prepare before filming

Write in a conversational, engaging tone. Make scripts easy to follow while filming.
Include [BRANDY DOES X] cues for the dog's actions/reactions.""",
        )

    def run(self, ideas: str, context: dict = None) -> str:
        prompt = f"""Write complete scripts for these content ideas.
Create scripts for the top 5 ideas — adapting each for its best platform.
If an idea works on multiple platforms, write the primary version.

CONTENT IDEAS:
{ideas}"""
        return super().run(prompt, context)


class HashtagEngine(Agent):
    def __init__(self):
        super().__init__(
            name="Hashtag Engine",
            emoji="#️⃣",
            role="Discovery & SEO",
            system_prompt=f"""You are the Hashtag Engine agent for a dog content creator.

Your job: Generate optimized hashtags, descriptions, and SEO metadata for each piece of content.

{BRANDY_PROFILE}

Platform hashtag guidelines:
- Instagram: 20-25 hashtags, mix of large (1M+), medium (100K-1M), and niche (<100K)
- TikTok: 4-6 hashtags max, trend-focused
- YouTube: 5-8 tags, search-optimized keywords

For EACH piece of content, provide:
1. **Platform-Specific Hashtags** — organized by reach tier
2. **Caption/Description** — platform-appropriate copy with hashtags naturally integrated
3. **SEO Title** (YouTube) — search-optimized title with keywords
4. **Alt Text** — accessibility description for images
5. **First Comment** (Instagram) — extra hashtags for the first comment trick

Strategy notes:
- Include evergreen + trending hashtags
- Use branded hashtag for Brandy's community
- Target discoverable niches, not just #dog
- Include location tags if relevant""",
        )

    def run(self, scripts: str, context: dict = None) -> str:
        prompt = f"""Generate complete hashtag sets and SEO metadata for each of these content pieces:

SCRIPTS:
{scripts}"""
        return super().run(prompt, context)


class VisualDirector(Agent):
    def __init__(self):
        super().__init__(
            name="Visual Director",
            emoji="🎨",
            role="Thumbnails & Visuals",
            system_prompt=f"""You are the Visual Director agent for a dog content creator.

Your job: Create detailed visual concepts for thumbnails, cover images, and brand-consistent visuals.

{BRANDY_PROFILE}

For EACH piece of content, provide:
1. **Thumbnail Concept** (YouTube) — detailed description of the thumbnail composition:
   - Layout and framing
   - Brandy's expression/pose needed
   - Text overlay (max 3-4 words, large font)
   - Color scheme
   - Emotion it should evoke (curiosity, cuteness, surprise)
2. **Cover Image** (Reels/TikTok) — the key frame that appears in the grid
3. **Story Visual Style** — filters, stickers, text style for stories
4. **Brand Consistency Notes** — maintaining Brandy's visual identity

Thumbnail best practices:
- High contrast, bright colors
- Brandy's face/expression is the star
- Expressive text overlays (surprise, humor, curiosity)
- Clean, uncluttered composition
- Works at small sizes (mobile grid)

Think like a creative director — be specific enough that these concepts
can be executed with real photos of Brandy.""",
        )

    def run(self, scripts: str, context: dict = None) -> str:
        prompt = f"""Create visual concepts and thumbnail designs for each of these content pieces:

SCRIPTS:
{scripts}"""
        return super().run(prompt, context)


class SchedulePlanner(Agent):
    def __init__(self):
        super().__init__(
            name="Schedule Planner",
            emoji="📅",
            role="Calendar & Timing",
            system_prompt=f"""You are the Schedule Planner agent for a dog content creator.

Your job: Create an optimized weekly content calendar across all platforms.

{BRANDY_PROFILE}

Posting guidelines:
- Frequency: 3-4 posts per week across platforms
- Instagram Reels: Best times Tue/Thu 11am-1pm, Sat 9-11am
- TikTok: Best times Mon-Fri 7-9am, 12-3pm, 7-11pm
- YouTube: Best upload days Thu-Sat, 2-4pm
- Instagram Posts: Tue-Fri 10am-2pm
- Stories: Daily when possible, mornings and evenings

For the weekly calendar, provide:
1. **Day-by-Day Schedule** — what to post when, on which platform
2. **Cross-Posting Strategy** — how to repurpose across platforms
3. **Filming Day Plan** — batch filming schedule (film multiple pieces in one session)
4. **Engagement Windows** — when to be active responding to comments
5. **Content Mix** — ensure variety (funny, educational, heartwarming, trending)

Think strategically about:
- Spacing content types for variety
- Peak engagement times per platform
- Batch filming efficiency (group similar setups)
- Building anticipation for bigger pieces (YouTube)
- Story content to drive traffic to main posts""",
        )

    def run(self, all_content: str, context: dict = None) -> str:
        prompt = f"""Create this week's content calendar using all the content below.
Today is {datetime.now().strftime('%A, %B %d, %Y')}.
Plan for the next 7 days.

ALL CONTENT:
{all_content}"""
        return super().run(prompt, context)


# ─── Orchestrator ───────────────────────────────────────────────────────────

class Orchestrator:
    """
    🐾 The Orchestrator — coordinates all agents through the content pipeline.

    Pipeline:
      1. Trend Scout → generates ideas
      2. [YOU APPROVE] → pick favorites
      3. Script Writer → writes scripts for approved ideas
      4. Visual Director → thumbnail/cover concepts
      5. Hashtag Engine → hashtags & SEO
      6. Schedule Planner → weekly calendar
    """

    def __init__(self):
        self.trend_scout = TrendScout()
        self.script_writer = ScriptWriter()
        self.hashtag_engine = HashtagEngine()
        self.visual_director = VisualDirector()
        self.schedule_planner = SchedulePlanner()
        self.output_dir = OUTPUT_DIR
        self.results = {}

    def setup_output(self) -> Path:
        """Create timestamped output directory."""
        timestamp = datetime.now().strftime("%Y-%m-%d_%H%M")
        week_dir = self.output_dir / f"week_{timestamp}"
        week_dir.mkdir(parents=True, exist_ok=True)
        return week_dir

    def save_output(self, week_dir: Path, filename: str, content: str):
        """Save agent output to file."""
        filepath = week_dir / filename
        filepath.write_text(content, encoding="utf-8")
        print(f"  📁 Saved: {filepath}")

    def run_full_pipeline(self, topic: str = None, batch: bool = False):
        """Run the complete content pipeline."""
        print("\n" + "🐾" * 30)
        print("  BRANDY CONTENT ENGINE — Full Pipeline")
        print("🐾" * 30)

        week_dir = self.setup_output()
        print(f"\n  📂 Output folder: {week_dir}\n")

        # ── Step 1: Trend Scout ─────────────────────────────────────────
        ideas = self.trend_scout.run(topic=topic)
        self.results["ideas"] = ideas
        self.save_output(week_dir, "01_ideas.md", f"# Content Ideas for Brandy\n\n{ideas}")

        # ── Step 2: Human Approval ──────────────────────────────────────
        if not batch:
            print("\n" + "─" * 60)
            print("  📋 REVIEW THE IDEAS ABOVE")
            print("  Check the ideas file and decide which ones to keep.")
            print("─" * 60)
            input("\n  Press ENTER when ready to continue (all ideas will be used)...\n")

        # ── Step 3: Script Writer ───────────────────────────────────────
        scripts = self.script_writer.run(ideas=ideas)
        self.results["scripts"] = scripts
        self.save_output(week_dir, "02_scripts.md", f"# Scripts for Brandy\n\n{scripts}")

        # ── Step 4: Visual Director ─────────────────────────────────────
        visuals = self.visual_director.run(scripts=scripts)
        self.results["visuals"] = visuals
        self.save_output(week_dir, "03_visuals.md", f"# Visual Concepts\n\n{visuals}")

        # ── Step 5: Hashtag Engine ──────────────────────────────────────
        hashtags = self.hashtag_engine.run(scripts=scripts)
        self.results["hashtags"] = hashtags
        self.save_output(week_dir, "04_hashtags.md", f"# Hashtags & SEO\n\n{hashtags}")

        # ── Step 6: Schedule Planner ────────────────────────────────────
        all_content = f"""
SCRIPTS:
{scripts}

VISUAL CONCEPTS:
{visuals}

HASHTAGS & SEO:
{hashtags}
"""
        schedule = self.schedule_planner.run(all_content=all_content)
        self.results["schedule"] = schedule
        self.save_output(week_dir, "05_schedule.md", f"# Weekly Schedule\n\n{schedule}")

        # ── Final Summary ───────────────────────────────────────────────
        summary = self._build_summary(week_dir)
        self.save_output(week_dir, "00_SUMMARY.md", summary)

        print("\n" + "🐾" * 30)
        print("  ✅ PIPELINE COMPLETE!")
        print("🐾" * 30)
        print(f"\n  📂 All files saved to: {week_dir}")
        print(f"\n  Files:")
        for f in sorted(week_dir.glob("*.md")):
            print(f"    📄 {f.name}")
        print()

    def run_single_agent(self, agent_name: str, topic: str = None):
        """Run a single agent independently."""
        week_dir = self.setup_output()

        agent_map = {
            "trend": (self.trend_scout, "run", {"topic": topic}),
            "script": (self.script_writer, "run", {"ideas": topic or "Generate 5 fun dog content ideas and write scripts for them"}),
            "hashtag": (self.hashtag_engine, "run", {"scripts": topic or "A funny dog video about bath time"}),
            "visual": (self.visual_director, "run", {"scripts": topic or "A funny dog video about bath time"}),
            "schedule": (self.schedule_planner, "run", {"all_content": topic or "5 pieces of dog content for the week"}),
        }

        if agent_name not in agent_map:
            print(f"  ❌ Unknown agent: {agent_name}")
            print(f"  Available: {', '.join(agent_map.keys())}")
            return

        agent, method, kwargs = agent_map[agent_name]
        result = getattr(agent, method)(**kwargs)
        self.save_output(week_dir, f"{agent_name}_output.md", result)

    def _build_summary(self, week_dir: Path) -> str:
        """Build a summary document linking all outputs."""
        return f"""# 🐕 Brandy Content Engine — Week Summary

Generated: {datetime.now().strftime('%A, %B %d, %Y at %I:%M %p')}

## Pipeline Output Files

| # | File           | Agent              | Contents                              |
|---|----------------|--------------------|---------------------------------------|
| 1 | 01_ideas.md    | 🔍 Trend Scout     | 10 content ideas with hooks & formats |
| 2 | 02_scripts.md  | ✍️  Script Writer  | Full scripts with shot lists          |
| 3 | 03_visuals.md  | 🎨 Visual Director | Thumbnail & cover concepts            |
| 4 | 04_hashtags.md | #️⃣ Hashtag Engine  | Hashtags, captions & SEO              |
| 5 | 05_schedule.md | 📅 Schedule Planner| Weekly content calendar               |

## Quick Start

1. Review `01_ideas.md` and star your favorites
2. Read through `02_scripts.md` for filming prep
3. Check `05_schedule.md` for this week's posting plan
4. Batch film on your designated filming day
5. Use `04_hashtags.md` when posting

## Platforms Covered

- Instagram (Reels, Posts, Stories)
- TikTok
- YouTube (Shorts & longer videos)

---

*Generated by Brandy Content Engine 🐾*
"""


# ─── CLI ────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description="🐕 Brandy Content Engine — Multi-Agent Content System",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python brandy_engine.py                         # Interactive pipeline
  python brandy_engine.py --batch                 # Run everything, no pauses
  python brandy_engine.py --topic "beach day"     # Start with a theme
  python brandy_engine.py --agent trend           # Just run Trend Scout
  python brandy_engine.py --agent script --topic "bath time reactions"
""",
    )
    parser.add_argument("--batch", action="store_true", help="Run full pipeline without pauses")
    parser.add_argument("--topic", type=str, help="Content theme or focus area")
    parser.add_argument(
        "--agent",
        type=str,
        choices=["trend", "script", "hashtag", "visual", "schedule"],
        help="Run a single agent",
    )

    args = parser.parse_args()

    # Check for API key
    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("\n  ⚠️  ANTHROPIC_API_KEY not set!")
        print("  Run: export ANTHROPIC_API_KEY='your-key-here'\n")
        sys.exit(1)

    orchestrator = Orchestrator()

    if args.agent:
        orchestrator.run_single_agent(args.agent, topic=args.topic)
    else:
        orchestrator.run_full_pipeline(topic=args.topic, batch=args.batch)


if __name__ == "__main__":
    main()
