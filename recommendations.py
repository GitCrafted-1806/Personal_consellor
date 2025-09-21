# recommendations.py
from typing import List, Dict, Tuple, Any, Optional
import math

# Basic career -> required skills mapping (can be extended)
CAREER_SKILLS: Dict[str, List[str]] = {
    "Data Scientist": ["python", "statistics", "machine learning", "data visualization", "sql"],
    "Software Engineer": ["python", "java", "algorithms", "data structures", "system design", "git"],
    "Product Manager": ["communication", "roadmapping", "user research", "metrics", "stakeholder management"],
    "UX Designer": ["user research", "wireframing", "prototyping", "visual design", "usability testing"],
    "DevOps Engineer": ["linux", "docker", "kubernetes", "ci/cd", "cloud"],
    "Business Analyst": ["sql", "excel", "data visualization", "communication", "business acumen"],
    "Cybersecurity Analyst": ["networking", "linux", "threat modeling", "incident response", "scripting"],
    "Machine Learning Engineer": ["python", "ml engineering", "deep learning", "optimization", "docker"],
}

# Build a lowercase -> canonical mapping for robust lookups
_CAREER_KEY_MAP: Dict[str, str] = {k.lower(): k for k in CAREER_SKILLS.keys()}

# Sample learning resources for skills
SKILL_RESOURCES: Dict[str, List[Dict[str, str]]] = {
    "python": [
        {"title": "Automate the Boring Stuff (book)", "type": "book", "link": "https://automatetheboringstuff.com/"},
        {"title": "Python for Everybody (Coursera)", "type": "course", "link": "https://www.coursera.org/specializations/python"},
    ],
    "statistics": [
        {"title": "Intro to Statistics (Khan Academy)", "type": "course", "link": "https://www.khanacademy.org/math/statistics-probability"},
    ],
    "machine learning": [
        {"title": "Machine Learning by Andrew Ng (Coursera)", "type": "course", "link": "https://www.coursera.org/learn/machine-learning"},
    ],
    "data visualization": [
        {"title": "Fundamentals of Visualization (edX)", "type": "course", "link": "https://www.edx.org/"},
    ],
    "sql": [
        {"title": "SQLBolt (interactive)", "type": "interactive", "link": "https://sqlbolt.com/"},
    ],
    "algorithms": [
        {"title": "Algorithms (Coursera)", "type": "course", "link": "https://www.coursera.org/specializations/algorithms"},
    ],
    "git": [
        {"title": "Pro Git (book)", "type": "book", "link": "https://git-scm.com/book/en/v2"},
    ],
    "linux": [
        {"title": "Linux Command Line Basics (Coursera)", "type": "course", "link": "https://www.coursera.org/learn/linux"},
    ],
    "docker": [
        {"title": "Docker getting started", "type": "docs", "link": "https://docs.docker.com/get-started/"},
    ],
    "kubernetes": [
        {"title": "Kubernetes Basics (interactive)", "type": "interactive", "link": "https://kubernetes.io/docs/tutorials/kubernetes-basics/"},
    ],
    "communication": [
        {"title": "Effective Communication (Udemy/various)", "type": "course", "link": "https://www.udemy.com/"},
    ],
}

def normalize_skill(s: str) -> str:
    return s.strip().lower()

def map_profile_skills(user_skills: List[str]) -> List[str]:
    return [normalize_skill(s) for s in user_skills if s and s.strip()]

def resolve_career_name(target: str) -> Optional[str]:
    """
    Resolve a user-entered career string to one of the canonical CAREER_SKILLS keys.
    Matching is case-insensitive and attempts substring fallback.
    Returns canonical career name or None if not found.
    """
    if not target:
        return None
    t = target.strip().lower()
    # Exact/case-insensitive mapping
    if t in _CAREER_KEY_MAP:
        return _CAREER_KEY_MAP[t]
    # Substring match (e.g., "data" -> "Data Scientist")
    for k in CAREER_SKILLS.keys():
        if t in k.lower() or k.lower() in t:
            return k
    return None

def suggest_careers_from_interest(interests: List[str]) -> List[Tuple[str, float]]:
    """
    Heuristic matching: match interest keywords to career names / skills.
    Returns a sorted list of (career_name, score).
    """
    interests = [i.lower().strip() for i in interests if i and i.strip()]
    if not interests:
        # no interests provided -> return top careers by number of skills (fallback)
        sorted_by_len = sorted(CAREER_SKILLS.items(), key=lambda kv: len(kv[1]), reverse=True)
        return [(career, 0.0) for career, _ in sorted_by_len[:5]]

    scores: Dict[str, float] = {}
    for career, skills in CAREER_SKILLS.items():
        score = 0.0
        # keyword match in career name
        for i in interests:
            if i in career.lower():
                score += 2.0
        # interest matches to skills
        for skill in skills:
            for i in interests:
                if i in skill:
                    score += 1.5
        scores[career] = score

    sorted_careers = sorted(scores.items(), key=lambda kv: kv[1], reverse=True)
    # Filter out zero-score careers unless everything is zero (fallback handled above)
    filtered = [(career, round(score, 2)) for career, score in sorted_careers if score > 0]
    return filtered[:7] if filtered else []

def analyze_skill_gaps(target_career: str, user_skills: List[str]) -> Dict[str, List[str]]:
    """
    Return:
      - 'have' : skills user has that are relevant
      - 'missing' : skills required by career but not present in user_skills
      - 'optional' : other useful skills (present in mapping but not in required list)
    """
    canonical = resolve_career_name(target_career)
    req_skills = [normalize_skill(s) for s in CAREER_SKILLS.get(canonical, [])] if canonical else []
    user_norm = map_profile_skills(user_skills)

    have = [s for s in req_skills if s in user_norm]
    missing = [s for s in req_skills if s not in user_norm]

    # optional skills: collect skills from other careers not in req_skills
    optional = []
    for c, skills in CAREER_SKILLS.items():
        if c == canonical:
            continue
        for s in skills:
            s_norm = normalize_skill(s)
            if s_norm not in req_skills and s_norm not in optional:
                optional.append(s_norm)
    return {"have": have, "missing": missing, "optional": optional[:6]}

def recommend_resources_for_skills(skills: List[str], top_n_per_skill: int = 2) -> Dict[str, List[Dict[str, str]]]:
    recs: Dict[str, List[Dict[str, str]]] = {}
    for s in skills:
        s_norm = normalize_skill(s)
        items = SKILL_RESOURCES.get(s_norm, [])
        if items:
            recs[s_norm] = items[:top_n_per_skill]
        else:
            recs[s_norm] = [{"title": f"Search for '{s}' courses on major platforms", "type": "search", "link": "https://www.google.com"}]
    return recs

def create_learning_roadmap(missing_skills: List[str], weeks: int = 12) -> List[Dict[str, Any]]:
    """
    Build a simple multi-week plan distributing missing skills across weeks.
    """
    roadmap: List[Dict[str, Any]] = []
    if not missing_skills:
        roadmap.append({"week": 1, "goals": ["Consolidate existing skills", "Build a small capstone project"], "skill_focus": "Consolidation", "deliverable": "Short capstone demo"})
        return roadmap

    weeks = max(4, int(weeks))
    per_skill = max(1, math.floor(weeks / len(missing_skills)))
    week_num = 1
    for skill in missing_skills:
        for _ in range(per_skill):
            if week_num > weeks:
                break
            roadmap.append({
                "week": week_num,
                "skill_focus": skill,
                "goals": [
                    f"Learn fundamentals of {skill}",
                    f"Complete 1 tutorial or small exercise in {skill}",
                ],
                "deliverable": f"Short notebook / demo implementing a {skill} example"
            })
            week_num += 1
    # Fill remaining weeks with integration/project
    while week_num <= weeks:
        roadmap.append({
            "week": week_num,
            "skill_focus": "Integration / Project",
            "goals": ["Integrate learned skills in a capstone project", "Prepare README and short video demo"],
            "deliverable": "Capstone project and portfolio entry"
        })
        week_num += 1
    return roadmap

def suggest_projects_for_career(target_career: str, user_skills: List[str]) -> List[Dict[str, str]]:
    """
    Provide project ideas aligned with career and user's existing skills.
    """
    canonical = resolve_career_name(target_career) or target_career
    user_norm = map_profile_skills(user_skills)
    projects: List[Dict[str, str]] = []
    base = canonical.lower()

    if "data scientist" in base or "data" in base:
        projects = [
            {"title": "Predict student grades using ML", "description": "End-to-end: data cleaning, EDA, model, evaluation, deployable notebook"},
            {"title": "Kaggle-style project with visualization", "description": "Use public dataset, create dashboard and an insights report"},
        ]
    elif "software engineer" in base or "engineer" in base:
        projects = [
            {"title": "Full-stack todo app", "description": "Frontend + backend + DB + tests + CI pipeline"},
            {"title": "CLI tool solving a specific problem", "description": "Packaged and published, includes documentation"},
        ]
    elif "product manager" in base:
        projects = [
            {"title": "Product spec and prototype", "description": "User research, mockups, PRD and go-to-market plan"},
            {"title": "Metrics dashboard for feature", "description": "Define KPI, instrument metrics, analyze impact"},
        ]
    else:
        projects = [
            {"title": f"Portfolio starter project for {canonical}", "description": "Solve a simple real problem, document it, and deploy / share"},
        ]
    for p in projects:
        p["hint"] = "Leverage your skills: " + (", ".join(user_norm) if user_norm else "learn a relevant tech")
    return projects

def resume_tips_for_career(target_career: str) -> List[str]:
    tips = [
        "Quantify achievements (numbers, impact).",
        "Use action verbs and concise bullet points.",
        "Include a projects section with links (GitHub, portfolio).",
        "Tailor your resume to the job description—mirror keywords.",
        "Keep it to 1 page (students/early-career) or 2 pages max."
    ]
    target = (target_career or "").lower()
    if "data" in target or "machine" in target:
        tips.insert(0, "Showcase datasets, models, and evaluation metrics; link to notebooks.")
    if "engineer" in target or "devops" in target:
        tips.insert(0, "Include system architecture diagrams, performance metrics, and CI/CD experience.")
    return tips

def interview_prep_for_career(target_career: str) -> Dict[str, List[str]]:
    basics = {
        "technical": [],
        "behavioral": [
            "Tell me about yourself (prepare 60-90s pitch).",
            "STAR stories for leadership, teamwork, conflict resolution.",
        ],
        "resources": []
    }
    target = (target_career or "").lower()
    if "software" in target or "engineer" in target:
        basics["technical"] = [
            "Practice data structures and algorithms (arrays, trees, graphs).",
            "Mock system design for mid/senior roles.",
            "Write clean code, time complexity discussion."
        ]
        basics["resources"] = ["LeetCode", "HackerRank", "Cracking the Coding Interview"]
    elif "data" in target or "machine" in target:
        basics["technical"] = [
            "Brush up on statistics, model evaluation, feature engineering.",
            "Be ready to explain projects end-to-end and read model outputs.",
        ]
        basics["resources"] = ["Kaggle", "Project walkthroughs", "ML system design materials"]
    else:
        basics["technical"] = ["Prepare role-specific case studies or simulations."]
        basics["resources"] = ["Company career page sample questions", "Glassdoor role-specific interviews"]
    return basics
