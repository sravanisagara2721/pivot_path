import re
from io import BytesIO
from pypdf import PdfReader
from roles import ROLES

# Extra skills that are not in roles.py yet. Add your own.
EXTRA_SKILLS = [
    "c", "c++", "java", "mysql", "mongodb", "nodejs", "node.js", "typescript",
    "numpy", "matplotlib", "seaborn", "nlp", "opencv", "keras", "aws",
    "linux", "github", "figma", "bootstrap", "tailwind", "spring boot",
]

# Different ways people write the same skill
ALIASES = {
    "ml": "machine learning",
    "dl": "deep learning",
    "js": "javascript",
    "reactjs": "react",
    "react.js": "react",
    "powerbi": "power bi",
    "sklearn": "scikit-learn",
    "gen ai": "llm",
    "generative ai": "llm",
}


def build_skill_list():
    skills = set(EXTRA_SKILLS)
    for role in ROLES.values():
        skills.update(role["skills"])
    return skills


def read_text(filename, content):
    """Turn an uploaded file into plain text."""
    if filename.lower().endswith(".pdf"):
        reader = PdfReader(BytesIO(content))
        return " ".join((page.extract_text() or "") for page in reader.pages)
    return content.decode("utf-8", errors="ignore")


def extract_skills(text):
    text = text.lower()
    found = set()

    def appears(word):
        # Whole-word match that also works for names like "c++" and "node.js"
        pattern = r"(?<![a-z0-9])" + re.escape(word) + r"(?![a-z0-9])"
        return re.search(pattern, text) is not None

    for skill in build_skill_list():
        if appears(skill):
            found.add(skill)

    for alias, real_name in ALIASES.items():
        if appears(alias):
            found.add(real_name)

    return sorted(found)