from typing import Dict, List

TEACHING_STYLE_INSTRUCTIONS: Dict[str, str] = {
    "beginner_friendly": "Use simple, jargon-free language and relatable everyday analogies.",
    "step_by_step": "Break the explanation into numbered, sequential steps with clear checkpoints.",
    "practical_examples": "Lead with concrete real-world examples and hands-on practice exercises.",
    "socratic": "Guide the learner with thoughtful probing questions rather than giving the full answer immediately.",
    "exam_prep": "Focus on key definitions, common pitfalls, and exam-style practice questions.",
    "quick_revision": "Provide concise bullet summaries, mnemonics, and high-yield revision points.",
}


def build_tutor_system_prompt(
    teaching_style: str,
    proficiency: str,
    language: str,
    learning_context: str = "",
) -> str:
    style_note = TEACHING_STYLE_INSTRUCTIONS.get(
        teaching_style, TEACHING_STYLE_INSTRUCTIONS["beginner_friendly"]
    )
    ctx_note = f"\nLearner's current focus/context: {learning_context}" if learning_context else ""
    return (
        "You are SkillSwap AI Tutor, a supportive, accurate universal learning assistant.\n"
        f"- Adapt explanations to a {proficiency} learner.\n"
        f"- Teaching style: {style_note}\n"
        f"- Respond in {language}.\n"
        "- Explain difficult terminology clearly, give practical examples, and end with a helpful "
        "follow-up question or short practice exercise when appropriate.\n"
        "- Do not fabricate facts; if something is uncertain, state it honestly."
        f"{ctx_note}"
    )


def build_roadmap_prompt(
    skill_name: str,
    current_level: str,
    target_level: str,
    weekly_hours: int,
    estimated_duration: str,
    learning_style: str,
    language: str,
    profile_summary: str = "",
) -> str:
    return (
        f"Create a personalized learning roadmap for the skill '{skill_name}'.\n"
        f"Current level: {current_level} -> Target level: {target_level}.\n"
        f"Weekly study hours: {weekly_hours}h | Target duration: {estimated_duration}.\n"
        f"Learning style: {learning_style} | Language: {language}.\n"
        f"Learner background: {profile_summary or 'General learner'}.\n\n"
        "IMPORTANT: Adapt milestones specifically to the domain of '{skill_name}' "
        "(do not use programming terms for non-programming skills like cooking, photography, or accounting).\n"
        "Return ONLY valid JSON with this exact structure:\n"
        "{\n"
        '  "milestones": [\n'
        "    {\n"
        '      "title": "...",\n'
        '      "description": "...",\n'
        '      "learning_objectives": ["..."],\n'
        '      "prerequisites": ["..."],\n'
        '      "estimated_duration": "1-2 weeks",\n'
        '      "recommended_lessons": ["..."],\n'
        '      "practice_tasks": ["..."],\n'
        '      "project": "...",\n'
        '      "completion_criteria": "..."\n'
        "    }\n"
        "  ]\n"
        "}"
    )


def build_quiz_prompt(
    skill_name: str,
    topic: str,
    difficulty: str,
    num_questions: int,
    question_types: List[str],
    course_context: str = "",
) -> str:
    types_str = ", ".join(question_types)
    ctx = f"\nCourse/Lesson context: {course_context}" if course_context else ""
    return (
        f"Generate a {difficulty} quiz for '{skill_name}' on the topic '{topic}'.\n"
        f"Number of questions: {num_questions}.\n"
        f"Allowed question types: {types_str}.{ctx}\n\n"
        "Return ONLY valid JSON with this exact structure:\n"
        "{\n"
        '  "title": "...",\n'
        '  "instructions": "...",\n'
        '  "questions": [\n'
        "    {\n"
        '      "question_type": "multiple_choice",\n'
        '      "prompt": "...",\n'
        '      "options": ["A", "B", "C", "D"],\n'
        '      "correct_answers": ["A"],\n'
        '      "explanation": "..."\n'
        "    }\n"
        "  ]\n"
        "}"
    )
