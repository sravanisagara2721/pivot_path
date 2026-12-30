import os
from dotenv import load_dotenv
from anthropic import Anthropic

load_dotenv()

client = Anthropic() if os.getenv("ANTHROPIC_API_KEY") else None


def explain(user, result):
    """Return a friendly explanation, or None if unavailable."""
    if client is None:
        return None

    prompt = f"""You are a friendly career guide for Indian IT freshers.

Facts about the user:
- Prepared for: {user.track}
- Target role: {user.goal}
- Wants: {"a quick job" if user.urgency == "quick" else "a particular role"}
- Experience: {user.experience}

Our system recommended: {result["role"]} (match score {result["score"]}%)
Skills they already have: {", ".join(result["skills_you_have"]) or "none matched"}
Skills to learn next: {", ".join(result["skills_to_learn"]) or "none"}
Reason from our rules: {result["reason"]}

Write:
1. Two or three sentences on why this role suits them right now.
2. A 30-day plan with exactly 3 concrete steps.

Rules: plain text only, under 130 words, speak to "you". Use only the facts above.
Do not invent salary figures, statistics or claims about the current job market."""

    try:
        message = client.messages.create(
            model="claude-haiku-5-5",
            max_tokens=400,
            messages=[{"role": "user", "content": prompt}],
        )
        return message.content[0].text
    except Exception:
        return None