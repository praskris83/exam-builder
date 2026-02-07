"""
Exam Builder - Exam Creator Module

Handles exam generation using AI and textbook content.
"""

import json
from datetime import datetime
from pathlib import Path

import streamlit as st
from anthropic import Anthropic
from PyPDF2 import PdfReader

from config import (
    ANTHROPIC_API_KEY,
    ANTHROPIC_MODEL,
    EXAMS_DIR,
    DEFAULT_NUM_QUESTIONS,
    MAX_QUESTIONS,
    QUESTION_TYPES
)
from modules.db import add_exam, get_all_textbooks, get_textbook, get_all_exams


def render_exam_creator_page() -> None:
    """Render the exam creator page."""
    st.title("✍️ Create Exam")
    st.markdown("---")

    tab1, tab2 = st.tabs(["Create New Exam", "View Exams"])

    with tab1:
        render_create_section()

    with tab2:
        render_exams_list()


def render_create_section() -> None:
    """Render the exam creation section."""
    textbooks = get_all_textbooks()

    if not textbooks:
        st.warning("⚠️ No textbooks available. Please upload textbooks in the Admin section first.")
        return

    st.subheader("Exam Configuration")

    with st.form("create_exam_form"):
        # Exam details
        title = st.text_input("Exam Title*", placeholder="e.g., Midterm Exam - Chapter 1-3")
        description = st.text_area("Description", placeholder="Brief description of the exam...")

        # Textbook selection
        textbook_options = {t['id']: t['name'] for t in textbooks}
        selected_textbooks = st.multiselect(
            "Select Textbooks*",
            options=list(textbook_options.keys()),
            format_func=lambda x: textbook_options[x],
            help="Select one or more textbooks to generate questions from"
        )

        # Question configuration
        col1, col2 = st.columns(2)
        
        with col1:
            num_questions = st.slider(
                "Number of Questions",
                min_value=1,
                max_value=MAX_QUESTIONS,
                value=DEFAULT_NUM_QUESTIONS
            )
        
        with col2:
            selected_types = st.multiselect(
                "Question Types",
                options=QUESTION_TYPES,
                default=["Multiple Choice", "Short Answer"],
                help="Select the types of questions to include"
            )

        # Additional instructions
        additional_instructions = st.text_area(
            "Additional Instructions (Optional)",
            placeholder="Any specific topics to focus on, difficulty level, etc."
        )

        submitted = st.form_submit_button("🚀 Generate Exam", use_container_width=True)

        if submitted:
            if not title:
                st.error("Please provide an exam title.")
            elif not selected_textbooks:
                st.error("Please select at least one textbook.")
            elif not selected_types:
                st.error("Please select at least one question type.")
            elif not ANTHROPIC_API_KEY:
                st.error("Anthropic API key not configured. Please set ANTHROPIC_API_KEY in your .env file.")
            else:
                generate_exam(
                    title=title,
                    description=description,
                    textbook_ids=selected_textbooks,
                    num_questions=num_questions,
                    question_types=selected_types,
                    additional_instructions=additional_instructions
                )


def render_exams_list() -> None:
    """Render the list of existing exams."""
    st.subheader("Existing Exams")

    exams = get_all_exams()

    if not exams:
        st.info("No exams created yet. Use the 'Create New Exam' tab to generate your first exam.")
        return

    for exam in exams:
        with st.expander(f"📝 {exam['title']}", expanded=False):
            st.markdown(f"**Created:** {exam['created_at']}")
            st.markdown(f"**Questions:** {exam['num_questions']}")
            st.markdown(f"**Types:** {exam['question_types']}")
            
            if exam['description']:
                st.markdown(f"**Description:** {exam['description']}")

            # Display questions
            if exam['questions']:
                st.markdown("---")
                st.markdown("**Questions:**")
                try:
                    questions = json.loads(exam['questions'])
                    for i, q in enumerate(questions, 1):
                        st.markdown(f"**{i}.** {q.get('question', 'N/A')}")
                        if q.get('type') == 'Multiple Choice' and q.get('options'):
                            for opt in q['options']:
                                st.markdown(f"   - {opt}")
                except json.JSONDecodeError:
                    st.text(exam['questions'])


def generate_exam(
    title: str,
    description: str,
    textbook_ids: list,
    num_questions: int,
    question_types: list,
    additional_instructions: str
) -> None:
    """Generate an exam using AI."""
    with st.spinner("Generating exam... This may take a moment."):
        try:
            # Extract text from selected textbooks
            textbook_content = extract_textbook_content(textbook_ids)
            
            if not textbook_content:
                st.error("Could not extract content from selected textbooks.")
                return

            # Generate questions using AI
            questions = generate_questions_with_ai(
                content=textbook_content,
                num_questions=num_questions,
                question_types=question_types,
                additional_instructions=additional_instructions
            )

            if questions:
                # Save exam to database
                exam_id = add_exam(
                    title=title,
                    description=description,
                    textbook_ids=json.dumps(textbook_ids),
                    questions=json.dumps(questions),
                    num_questions=num_questions,
                    question_types=", ".join(question_types)
                )

                st.success(f"✅ Exam '{title}' created successfully!")
                st.balloons()

                # Display generated questions
                st.markdown("### Generated Questions")
                for i, q in enumerate(questions, 1):
                    st.markdown(f"**{i}. [{q.get('type', 'Question')}]** {q.get('question', '')}")
                    if q.get('options'):
                        for opt in q['options']:
                            st.markdown(f"   - {opt}")
            else:
                st.error("Failed to generate questions. Please try again.")

        except Exception as e:
            st.error(f"Error generating exam: {str(e)}")


def extract_textbook_content(textbook_ids: list) -> str:
    """Extract text content from selected textbooks."""
    content_parts = []

    for textbook_id in textbook_ids:
        textbook = get_textbook(textbook_id)
        if not textbook:
            continue

        filepath = Path(textbook['filepath'])
        
        if not filepath.exists():
            st.warning(f"File not found: {textbook['filename']}")
            continue

        try:
            if filepath.suffix.lower() == '.pdf':
                content = extract_pdf_text(filepath)
            elif filepath.suffix.lower() in ['.txt', '.md']:
                content = filepath.read_text(encoding='utf-8')
            else:
                continue

            if content:
                content_parts.append(f"=== {textbook['name']} ===\n{content}")

        except Exception as e:
            st.warning(f"Error reading {textbook['filename']}: {str(e)}")

    return "\n\n".join(content_parts)


def extract_pdf_text(filepath: Path) -> str:
    """Extract text from a PDF file."""
    try:
        reader = PdfReader(filepath)
        text_parts = []
        
        for page in reader.pages:
            text = page.extract_text()
            if text:
                text_parts.append(text)
        
        return "\n".join(text_parts)
    
    except Exception as e:
        st.warning(f"Error extracting PDF text: {str(e)}")
        return ""


def generate_questions_with_ai(
    content: str,
    num_questions: int,
    question_types: list,
    additional_instructions: str
) -> list:
    """Generate exam questions using the Anthropic API."""
    client = Anthropic(api_key=ANTHROPIC_API_KEY)

    # Truncate content if too long
    max_content_length = 50000
    if len(content) > max_content_length:
        content = content[:max_content_length] + "\n\n[Content truncated...]"

    prompt = f"""Based on the following educational content, generate exactly {num_questions} exam questions.

Question types to include: {', '.join(question_types)}

Additional instructions: {additional_instructions if additional_instructions else 'None'}

Content:
{content}

Generate questions in the following JSON format:
[
    {{
        "type": "Multiple Choice",
        "question": "What is...?",
        "options": ["A) Option 1", "B) Option 2", "C) Option 3", "D) Option 4"],
        "correct_answer": "A",
        "explanation": "Brief explanation of the answer"
    }},
    {{
        "type": "Short Answer",
        "question": "Explain...",
        "correct_answer": "Expected answer or key points",
        "explanation": "Grading criteria"
    }}
]

Ensure questions are:
1. Relevant to the content provided
2. Clear and unambiguous
3. Appropriately challenging
4. Well-distributed across the requested question types

Return ONLY the JSON array, no additional text."""

    try:
        response = client.messages.create(
            model=ANTHROPIC_MODEL,
            max_tokens=4096,
            messages=[
                {"role": "user", "content": prompt}
            ]
        )

        # Parse the response
        response_text = response.content[0].text.strip()
        
        # Try to extract JSON from the response
        if response_text.startswith('['):
            questions = json.loads(response_text)
        else:
            # Try to find JSON in the response
            import re
            json_match = re.search(r'\[.*\]', response_text, re.DOTALL)
            if json_match:
                questions = json.loads(json_match.group())
            else:
                raise ValueError("Could not find JSON in response")

        return questions

    except Exception as e:
        st.error(f"AI generation error: {str(e)}")
        return []
