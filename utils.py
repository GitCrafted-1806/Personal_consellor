# utils.py
import json
from typing import Any, List

def load_json_file(path: str) -> Any:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def save_json_file(path: str, data: Any) -> None:
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

def summarize_profile(name: str, major: str, year: str, gpa: str, skills: List[str], interests: List[str]) -> str:
    skills_text = ", ".join(skills) if skills else "No skills listed"
    interests_text = ", ".join(interests) if interests else "No interests listed"
    gpa_text = gpa if gpa else "Not provided"
    return f"{name} — {major} ({year}) | GPA: {gpa_text}\nSkills: {skills_text}\nInterests: {interests_text}"
