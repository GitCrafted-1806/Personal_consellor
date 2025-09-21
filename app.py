# app.py
import os
import tempfile
import streamlit as st
import pandas as pd

from utils import summarize_profile
from recommendations import (
    suggest_careers_from_interest,
    analyze_skill_gaps,
    recommend_resources_for_skills,
    create_learning_roadmap,
    suggest_projects_for_career,
    resume_tips_for_career,
    interview_prep_for_career,
    resolve_career_name,
)

st.set_page_config(page_title="Student Career & Skills Advisor", layout="centered")

st.title("🎯 Student Personalized Career & Skills Advisor")
st.markdown(
    "Fill your profile and get personalized career suggestions, skill gap analysis, "
    "a learning roadmap, project ideas, and resume/interview tips."
)

with st.form("profile_form"):
    name = st.text_input("Full name", value="Jane Student")
    major = st.text_input("Major / Program", value="Computer Science")
    year = st.selectbox(
        "Year / Level", ["First year", "Second year", "Third year", "Fourth year", "Graduate"]
    )
    gpa = st.text_input("GPA / Percentage (optional)", value="")
    skills_in = st.text_input("Skills (comma separated)", placeholder="e.g. Python, SQL, Git")
    interests_in = st.text_input("Interests (comma separated)", placeholder="e.g. machine learning, web development")
    target_career = st.text_input("Target career (optional) — leave blank to get suggestions", value="")
    weeks_for_plan = st.slider("Weeks for learning roadmap", min_value=4, max_value=52, value=12)
    submitted = st.form_submit_button("Get personalized plan")

if submitted:
    # Parse and normalize skills/interests
    skills = [s.strip() for s in skills_in.split(",") if s.strip()]
    interests = [i.strip() for i in interests_in.split(",") if i.strip()]

    st.subheader("Profile summary")
    st.text(summarize_profile(name, major, year, gpa, skills, interests))

    # If the user provided a target career, resolve it to one of the canonical career names
    resolved_target = None
    if target_career:
        resolved_target = resolve_career_name(target_career)

    # If target career not given or not resolved, suggest from interests
    if not resolved_target:
        st.markdown("### Suggested careers based on your interests")
        career_suggestions = suggest_careers_from_interest(interests)
        if career_suggestions:
            for career, score in career_suggestions:
                st.write(f"- **{career}**  (match score: {score})")
            # Choose the top suggestion automatically
            resolved_target = career_suggestions[0][0]
            st.info(f"Primary suggested career (chosen automatically): **{resolved_target}**")
        else:
            st.warning("No career suggestions could be inferred. Please add some interests or enter a target career.")

    st.markdown(f"## Analysis for: {resolved_target or '— no career selected —'}")

    if not resolved_target:
        st.stop()

    # Skill gap analysis
    gaps = analyze_skill_gaps(resolved_target, skills)
    st.subheader("Skill gap analysis")
    st.write("Skills you already have (relevant):", ", ".join([s.title() for s in gaps["have"]]) or "None listed")
    st.write("Missing core skills:", ", ".join([s.title() for s in gaps["missing"]]) or "None")
    st.write("Optional useful skills to consider:", ", ".join([s.title() for s in gaps["optional"]]) or "None")

    # Resource recommendations
    st.subheader("Recommended resources")
    resources = recommend_resources_for_skills(gaps["missing"])
    for skill, items in resources.items():
        st.markdown(f"**{skill.title()}**")
        if not items:
            st.write("- No curated resources; try searching on major learning platforms.")
            continue
        for it in items:
            title = it.get("title", "Untitled")
            link = it.get("link")
            typ = it.get("type", "")
            if link:
                # Use markdown so link is clickable
                st.markdown(f"- [{title}]({link}) — {typ}")
            else:
                st.write(f"- {title} — {typ}")

    # Learning roadmap
    st.subheader("Personalized learning roadmap")
    roadmap = create_learning_roadmap(gaps["missing"], weeks=weeks_for_plan)
    df_rows = []
    for entry in roadmap:
        week = entry.get("week")
        focus = entry.get("skill_focus", "General").title()
        goals = " / ".join(entry.get("goals", []))
        deliverable = entry.get("deliverable", "")
        df_rows.append({"Week": week, "Focus": focus, "Goals": goals, "Deliverable": deliverable})
    df = pd.DataFrame(df_rows).sort_values("Week")
    st.dataframe(df)

    # Projects
    st.subheader("Project ideas to build your portfolio")
    projects = suggest_projects_for_career(resolved_target, skills)
    for p in projects:
        st.markdown(f"**{p.get('title', 'Project')}**")
        st.write(p.get("description", ""))
        hint = p.get("hint", "")
        if hint:
            st.write("Hint:", hint)

    # Resume tips
    st.subheader("Resume & interview tips")
    for tip in resume_tips_for_career(resolved_target):
        st.write("- " + tip)

    # Interview prep
    prep = interview_prep_for_career(resolved_target)
    st.markdown("**Technical prep**")
    for t in prep.get("technical", []):
        st.write("- " + t)
    st.markdown("**Behavioral prep**")
    for b in prep.get("behavioral", []):
        st.write("- " + b)
    st.markdown("**Resources / practice platforms**")
    for r in prep.get("resources", []):
        st.write("- " + r)
