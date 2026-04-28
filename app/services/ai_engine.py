"""
Auto Content Generator — AI Content Engine
Generates quotes, captions, and short posts using OpenAI API.
Falls back to template-based generation in demo mode.
"""
import random
import hashlib
from openai import OpenAI

from app.config import OPENAI_API_KEY, AI_MODEL, DEMO_MODE

# ── OpenAI Client ─────────────────────────────────────
client = None
if OPENAI_API_KEY and OPENAI_API_KEY != "sk-your-openai-api-key-here":
    client = OpenAI(api_key=OPENAI_API_KEY)


# ── System Prompts ─────────────────────────────────────
SYSTEM_PROMPTS = {
    "quote": (
        "You are a world-class content creator who writes powerful, memorable quotes. "
        "Generate a single original quote about the given topic. "
        "The quote should be concise (1-2 sentences max), impactful, and shareable on social media. "
        "Return ONLY the quote text, no attribution, no quotation marks, no extra formatting."
    ),
    "caption": (
        "You are a social media expert who writes engaging captions. "
        "Generate a single Instagram-style caption about the given topic. "
        "Include relevant emojis, a call-to-action, and 3-5 hashtags at the end. "
        "Keep it under 150 words. Return ONLY the caption text."
    ),
    "short_post": (
        "You are a thought leader who writes compelling short-form posts. "
        "Generate a single short post (2-3 sentences) about the given topic. "
        "It should be thought-provoking and conversational. "
        "Return ONLY the post text, no hashtags."
    ),
    "tip": (
        "You are an expert advisor. Generate a single actionable tip about the given topic. "
        "Start with a clear tip, then briefly explain why it matters. "
        "Keep it under 100 words. Return ONLY the tip text."
    ),
    "fact": (
        "You are a knowledgeable educator. Generate a single surprising or interesting fact "
        "about the given topic. Make it engaging and shareable. "
        "Keep it under 80 words. Return ONLY the fact text."
    ),
    "question": (
        "You are a community engagement specialist. Generate a single thought-provoking question "
        "about the given topic that would spark discussion on social media. "
        "Return ONLY the question text."
    ),
    "listicle": (
        "You are a content strategist. Generate a mini-listicle (3-5 items) about the given topic. "
        "Each item should be 1 sentence. Use numbers or emoji bullets. "
        "Keep it under 120 words. Return ONLY the listicle text."
    ),
}

# ── Tone Modifiers ─────────────────────────────────────
TONE_MODIFIERS = {
    "inspirational": "Use an uplifting, motivational tone. Inspire action and positivity.",
    "funny": "Use humor, wit, and light sarcasm. Make it entertaining and relatable.",
    "professional": "Use a polished, authoritative tone. Be data-driven and credible.",
    "casual": "Use a relaxed, conversational tone. Sound like a friend giving advice.",
    "bold": "Use a strong, confident, direct tone. Challenge conventional thinking.",
    "thoughtful": "Use a reflective, philosophical tone. Provoke deep thinking.",
}


# ── Demo Templates (Fallback) ─────────────────────────
DEMO_QUOTES = {
    "motivation": [
        "The only limit to your potential is the story you keep telling yourself.",
        "Small daily improvements are the key to staggering long-term results.",
        "Your future self is watching you right now through memories. Make them proud.",
        "Discipline is choosing between what you want now and what you want most.",
        "Every expert was once a beginner. Every pro was once an amateur. Start now.",
        "You don't have to be perfect to be powerful.",
        "Greatness isn't born — it's grown, one day at a time.",
        "The grind you hate today is the glory you celebrate tomorrow.",
    ],
    "fitness": [
        "Your body can stand almost anything. It's your mind you have to convince.",
        "The pain you feel today will be the strength you feel tomorrow.",
        "Fitness is not about being better than someone else. It's about being better than you used to be.",
        "Don't wish for a good body. Work for it.",
        "Sweat is fat crying. Keep going.",
        "The only bad workout is the one that didn't happen.",
        "Strong is the new beautiful.",
        "Train insane or remain the same.",
    ],
    "technology": [
        "Technology is best when it brings people together.",
        "The future belongs to those who learn more skills and combine them in creative ways.",
        "Innovation distinguishes between a leader and a follower.",
        "Code is poetry written in logic.",
        "The best way to predict the future is to create it.",
        "Data is the new oil, but insight is the new gold.",
        "AI won't replace you. A person using AI will.",
        "Build things that matter. Ship things that help.",
    ],
    "business": [
        "Your network is your net worth.",
        "Revenue is vanity, profit is sanity, cash is reality.",
        "Don't find customers for your products. Find products for your customers.",
        "The biggest risk is not taking any risk.",
        "Success is walking from failure to failure with no loss of enthusiasm.",
        "Ideas are easy. Execution is everything.",
        "Think big, start small, move fast.",
        "Build a brand so strong that your reputation arrives before you do.",
    ],
    "default": [
        "Every day is a new chance to rewrite your story.",
        "Be the energy you want to attract.",
        "Progress, not perfection.",
        "What you focus on expands. Choose wisely.",
        "Life begins at the edge of your comfort zone.",
        "Stars can't shine without darkness.",
        "The best view comes after the hardest climb.",
        "Stay hungry. Stay foolish. Stay creating.",
    ],
}

DEMO_CAPTIONS = {
    "default": [
        "✨ Here's your daily reminder: you are capable of amazing things.\n\nDon't let doubt hold you back. Every step forward counts, no matter how small. 💪\n\nDouble tap if you agree! 👇\n\n#motivation #dailyinspiration #growthmindset #success #positivity",
        "🔥 Stop waiting for the perfect moment.\n\nThe perfect moment is NOW. Take action, make mistakes, learn, and grow. That's how legends are made. 🚀\n\nTag someone who needs to hear this! 👥\n\n#hustle #grind #entrepreneurlife #mindset #goals",
        "🌟 Your only competition is who you were yesterday.\n\nFocus on your journey, trust the process, and watch the magic unfold. ✨\n\nSave this for when you need it! 🔖\n\n#selflove #growth #mindfulness #inspiration #life",
        "💡 Success isn't about luck — it's about consistency.\n\nShow up every day, put in the work, and the results will follow. Period. 📈\n\nShare with someone building their dream! 🏗️\n\n#success #consistency #hardwork #dedication #dreams",
    ],
}

DEMO_SHORT_POSTS = {
    "default": [
        "I used to think success was about having all the answers. Now I realize it's about asking the right questions and being brave enough to chase the answers.",
        "The gap between where you are and where you want to be is called consistency. Show up daily, even when motivation fades.",
        "Unpopular opinion: rest is productive. You can't pour from an empty cup. Take a break without guilt.",
        "Three things I wish I knew earlier: progress isn't linear, comparison is the thief of joy, and starting is always the hardest part.",
    ],
}


def _get_demo_content(topic: str, content_type: str, tone: str, style: str) -> str:
    """Generate content from templates when in demo mode."""
    topic_lower = topic.lower().strip()

    if content_type == "quote" or style == "quote":
        templates = DEMO_QUOTES.get(topic_lower, DEMO_QUOTES["default"])
        return random.choice(templates)
    elif content_type == "caption":
        templates = DEMO_CAPTIONS.get(topic_lower, DEMO_CAPTIONS["default"])
        return random.choice(templates)
    else:
        templates = DEMO_SHORT_POSTS.get(topic_lower, DEMO_SHORT_POSTS["default"])
        return random.choice(templates)


def content_hash(text: str) -> str:
    """Generate a hash for duplicate detection."""
    return hashlib.sha256(text.strip().lower().encode()).hexdigest()[:16]


async def generate_content(
    topic: str,
    content_type: str = "quote",
    tone: str = "inspirational",
    style: str = "quote",
    platform: str = "instagram",
) -> dict:
    """
    Generate content for a given topic.

    Returns:
        dict with keys: content_text, content_type, tone, style, content_hash
    """
    # Demo mode fallback
    if DEMO_MODE or not client:
        text = _get_demo_content(topic, content_type, tone, style)
        return {
            "content_text": text,
            "content_type": content_type,
            "tone": tone,
            "style": style,
            "content_hash": content_hash(text),
            "source": "demo",
        }

    # Build the prompt
    system_prompt = SYSTEM_PROMPTS.get(style, SYSTEM_PROMPTS.get(content_type, SYSTEM_PROMPTS["quote"]))
    tone_mod = TONE_MODIFIERS.get(tone, "")
    full_system = f"{system_prompt}\n\n{tone_mod}"

    user_prompt = f"Topic: {topic}"
    if platform:
        user_prompt += f"\nTarget platform: {platform}"

    try:
        response = client.chat.completions.create(
            model=AI_MODEL,
            messages=[
                {"role": "system", "content": full_system},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.85,
            max_tokens=300,
        )
        text = response.choices[0].message.content.strip()
        return {
            "content_text": text,
            "content_type": content_type,
            "tone": tone,
            "style": style,
            "content_hash": content_hash(text),
            "source": "openai",
        }
    except Exception as e:
        # Fallback to demo on error
        text = _get_demo_content(topic, content_type, tone, style)
        return {
            "content_text": text,
            "content_type": content_type,
            "tone": tone,
            "style": style,
            "content_hash": content_hash(text),
            "source": "demo_fallback",
            "error": str(e),
        }
