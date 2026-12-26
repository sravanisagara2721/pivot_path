import re
from roles import ROLES


def find_skills(user_text, role_skills):
    """Return which of the role's skills appear in the user's text."""
    text = user_text.lower()
    found = []
    for skill in role_skills:
        # \b means whole-word match, so "java" won't match "javascript"
        if re.search(r"\b" + re.escape(skill) + r"\b", text):
            found.append(skill)
    return found


def score_role(role_id, role, data):
    found = find_skills(data.skills, role["skills"])
    match = len(found) / len(role["skills"])
    demand = role["fresher_demand"] / 10
    track = 1 if data.track in role["close_to"] else 0
    goal = 1 if role_id == data.goal else 0

    if data.urgency == "quick":
        score = 0.35 * match + 0.40 * demand + 0.25 * track
    else:
        score = 0.30 * match + 0.15 * demand + 0.15 * track + 0.40 * goal

    # Rule: a quick-job seeker with little experience should avoid
    # roles where freshers rarely get hired
    is_junior = data.experience in ("fresher", "internship")
    if data.urgency == "quick" and is_junior and role["fresher_demand"] <= 4:
        score -= 0.15

    return score, found


def recommend(data):
    results = []
    for role_id, role in ROLES.items():
        score, found = score_role(role_id, role, data)
        results.append((score, role_id, found))

    results.sort(reverse=True)
    best_score, best_id, best_found = results[0]
    best = ROLES[best_id]

    missing = [s for s in best["skills"] if s not in best_found][:3]

    # Build the explanation
    reason = f"{best['name']} matches your skills and has good hiring demand for your level."
    goal_role = ROLES.get(data.goal)
    if goal_role and data.goal != best_id:
        reason = (
            f"Your goal is {goal_role['name']}, but fresher demand is "
            f"{goal_role['fresher_demand']}/10. {best['name']} "
            f"({best['fresher_demand']}/10) is easier to get into now, "
            f"and you can move toward {goal_role['name']} later."
        )

    alternatives = [ROLES[r]["name"] for _, r, _ in results[1:3]]

    return {
        "role": best["name"],
        "score": round(best_score * 100),
        "skills_you_have": best_found,
        "skills_to_learn": missing,
        "reason": reason,
        "alternatives": alternatives,
    }