"""
Auto Content Generator — Hashtag Generator Service
Generates platform-optimized hashtags based on topic and content.
"""
import random

# ── Hashtag Banks ─────────────────────────────────────
HASHTAG_BANK = {
    "motivation": [
        "motivation", "mindset", "growthmindset", "success", "inspiration",
        "hustle", "grind", "positivity", "selfimprovement", "goals",
        "consistency", "discipline", "hardwork", "nevergiveup", "believe",
        "dailymotivation", "motivated", "inspire", "winning", "mindfulness",
    ],
    "fitness": [
        "fitness", "workout", "gym", "health", "fitlife", "gains",
        "training", "exercise", "bodybuilding", "fitnessmotivation",
        "healthylifestyle", "fitspo", "noexcuses", "muscle", "strong",
        "cardio", "weightloss", "nutrition", "wellness", "fitfam",
    ],
    "technology": [
        "tech", "technology", "coding", "programming", "developer",
        "software", "AI", "artificialintelligence", "innovation", "startup",
        "python", "webdev", "machinelearning", "datascience", "cloud",
        "cybersecurity", "opensource", "techlife", "digital", "future",
    ],
    "business": [
        "business", "entrepreneur", "startup", "marketing", "success",
        "leadership", "branding", "sales", "investing", "smallbusiness",
        "businessowner", "hustle", "growth", "strategy", "networking",
        "finance", "wealth", "money", "ceo", "sidehustle",
    ],
    "mindfulness": [
        "mindfulness", "meditation", "selfcare", "mentalhealth", "wellness",
        "peace", "gratitude", "healing", "anxiety", "breathe",
        "presentmoment", "awareness", "calm", "innerpeace", "selfawareness",
        "spirituality", "yoga", "journaling", "positivity", "love",
    ],
    "self-improvement": [
        "selfimprovement", "personaldevelopment", "growth", "learning",
        "habits", "productivity", "focus", "goals", "success", "mindset",
        "selfdiscipline", "reading", "education", "skills", "progress",
        "selfhelp", "coaching", "transformation", "leadership", "motivation",
    ],
    "productivity": [
        "productivity", "timemanagement", "focus", "efficiency", "goals",
        "planning", "organisation", "deepwork", "habits", "routine",
        "worksmart", "getthingsdone", "systemsthinking", "lifehacks", "flow",
    ],
    "creativity": [
        "creativity", "creative", "art", "design", "inspiration",
        "artist", "create", "maker", "innovation", "imagination",
        "artoftheday", "digitalart", "illustration", "graphicdesign", "content",
    ],
    "health": [
        "health", "healthy", "wellness", "nutrition", "healthyliving",
        "cleaneating", "mentalhealth", "selfcare", "wellbeing", "lifestyle",
        "organic", "plantbased", "holistichealth", "prevention", "longevity",
    ],
    "finance": [
        "finance", "investing", "money", "wealth", "financialfreedom",
        "personalfinance", "stocks", "crypto", "budgeting", "savings",
        "investment", "passive income", "financialliteracy", "richlife", "frugal",
    ],
}

UNIVERSAL_HASHTAGS = [
    "dailypost", "content", "viral", "explore", "trending",
    "instagood", "photooftheday", "like", "share", "follow",
]

PLATFORM_LIMITS = {
    "instagram": 30,
    "twitter": 5,
    "pinterest": 20,
    "default": 15,
}


def generate_hashtags(
    topic: str,
    platform: str = "instagram",
    count: int = None,
    include_universal: bool = True,
) -> list[str]:
    """
    Generate relevant hashtags for a given topic and platform.

    Args:
        topic: Content topic
        platform: Target platform
        count: Max number of hashtags (uses platform limit if None)
        include_universal: Include generic popular hashtags

    Returns:
        List of hashtag strings (without # prefix)
    """
    limit = count or PLATFORM_LIMITS.get(platform, PLATFORM_LIMITS["default"])
    topic_lower = topic.lower().strip()

    # Find matching hashtag bank
    topic_tags = []
    for key, tags in HASHTAG_BANK.items():
        if key in topic_lower or topic_lower in key:
            topic_tags = tags[:]
            break

    # Fallback: use topic itself + partial matches
    if not topic_tags:
        topic_tags = [topic_lower.replace(" ", ""), topic_lower.replace(" ", "_")]
        # Try partial match
        for key, tags in HASHTAG_BANK.items():
            if any(word in topic_lower for word in key.split()):
                topic_tags.extend(tags[:10])

    # Remove duplicates while preserving order
    seen = set()
    unique_tags = []
    for t in topic_tags:
        if t not in seen:
            seen.add(t)
            unique_tags.append(t)

    # Shuffle for variety
    random.shuffle(unique_tags)

    # Build final list
    result = unique_tags[:max(limit - 3, 5)]

    if include_universal and platform != "twitter":
        extra = [t for t in UNIVERSAL_HASHTAGS if t not in seen]
        result.extend(random.sample(extra, min(3, len(extra), limit - len(result))))

    # Twitter: keep it tight
    if platform == "twitter":
        result = result[:PLATFORM_LIMITS["twitter"]]

    return [f"#{t}" for t in result[:limit]]


def format_hashtags_for_platform(hashtags: list[str], platform: str) -> str:
    """Format hashtag list as a string appropriate for the platform."""
    if platform == "twitter":
        return " ".join(hashtags)
    elif platform == "instagram":
        return "\n.\n.\n.\n" + " ".join(hashtags)
    else:
        return " ".join(hashtags)
