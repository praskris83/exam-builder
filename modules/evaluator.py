"""
Exam Builder - Evaluator Module

Handles answer evaluation and grading using AI.
"""

import json
from pathlib import Path

import streamlit as st
from anthropic import Anthropic
from PIL import Image
import pytesseract
from PyPDF2 import PdfReader

from config import (
    ANTHROPIC_API_KEY,
    ANTHROPIC_MODEL,
    ANSWERS_DIR,
    ALLOWED_ANSWER_EXTENSIONS
)
from modules.db import (
    add_answer,
    add_evaluation,
    get_all_exams,
    get_exam,
    get_answers_for_exam,
    get_evaluation
)


def render_evaluator_page() -> None:
    """Render the evaluator page."""
    st.title("📝 Evaluate Answers")
    st.markdown("---")

    tab1, tab2 = st.tabs(["Submit Answers", "View Results"])

    with tab1:
        render_submit_section()

    with tab2:
        render_results_section()


def render_submit_section() -> None:
    """Render the answer submission section."""
    exams = get_all_exams()

    if not exams:
        st.warning("⚠️ No exams available. Please create an exam first.")
        return

    st.subheader("Submit Answers for Evaluation")

    with st.form("submit_answers_form"):
        # Exam selection
        exam_options = {e['id']: e['title'] for e in exams}
        selected_exam = st.selectbox(
            "Select Exam*",
            options=list(exam_options.keys()),
            format_func=lambda x: exam_options[x]
        )

        # Student information
        student_name = st.text_input("Student Name*", placeholder="Enter student name")

        # Answer input method
        input_method = st.radio(
            "Answer Input Method",
            ["Upload File", "Enter Text"],
            horizontal=True
        )

        answers_text = ""
        uploaded_file = None

        if input_method == "Upload File":
            uploaded_file = st.file_uploader(
                "Upload Answer File",
                type=[ext.lstrip('.') for ext in ALLOWED_ANSWER_EXTENSIONS],
                help=f"Allowed formats: {', '.join(ALLOWED_ANSWER_EXTENSIONS)}"
            )
        else:
            answers_text = st.text_area(
                "Enter Answers",
                placeholder="Enter answers here...\n\n1. Answer to question 1\n2. Answer to question 2\n...",
                height=300
            )

        submitted = st.form_submit_button("📤 Submit for Evaluation", use_container_width=True)

        if submitted:
            if not student_name:
                st.error("Please enter the student name.")
            elif input_method == "Upload File" and not uploaded_file:
                st.error("Please upload an answer file.")
            elif input_method == "Enter Text" and not answers_text.strip():
                st.error("Please enter the answers.")
            elif not ANTHROPIC_API_KEY:
                st.error("Anthropic API key not configured. Please set ANTHROPIC_API_KEY in your .env file.")
            else:
                # Process and evaluate
                if uploaded_file:
                    answers_text = extract_answers_from_file(uploaded_file)
                    if not answers_text:
                        st.error("Could not extract text from the uploaded file.")
                        return
                    
                    # Save file
                    file_path = save_answer_file(uploaded_file, student_name)
                else:
                    file_path = ""

                evaluate_answers(
                    exam_id=selected_exam,
                    student_name=student_name,
                    answers_text=answers_text,
                    file_path=file_path
                )


def render_results_section() -> None:
    """Render the results viewing section."""
    st.subheader("Evaluation Results")

    exams = get_all_exams()

    if not exams:
        st.info("No exams available.")
        return

    # Exam filter
    exam_options = {0: "All Exams"} | {e['id']: e['title'] for e in exams}
    selected_exam = st.selectbox(
        "Filter by Exam",
        options=list(exam_options.keys()),
        format_func=lambda x: exam_options[x]
    )

    # Get answers
    if selected_exam == 0:
        all_answers = []
        for exam in exams:
            all_answers.extend(get_answers_for_exam(exam['id']))
    else:
        all_answers = get_answers_for_exam(selected_exam)

    if not all_answers:
        st.info("No answers submitted yet.")
        return

    for answer in all_answers:
        exam = get_exam(answer['exam_id'])
        evaluation = get_evaluation(answer['id'])

        with st.expander(
            f"👤 {answer['student_name']} - {exam['title'] if exam else 'Unknown Exam'}",
            expanded=False
        ):
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown(f"**Submitted:** {answer['created_at']}")
            
            with col2:
                if evaluation:
                    score_pct = (evaluation['score'] / evaluation['max_score'] * 100) if evaluation['max_score'] > 0 else 0
                    st.markdown(f"**Score:** {evaluation['score']}/{evaluation['max_score']} ({score_pct:.1f}%)")
                else:
                    st.markdown("**Status:** Pending evaluation")

            if evaluation:
                st.markdown("---")
                st.markdown("**Feedback:**")
                st.markdown(evaluation['feedback'])

                if evaluation['detailed_results']:
                    st.markdown("---")
                    st.markdown("**Detailed Results:**")
                    try:
                        details = json.loads(evaluation['detailed_results'])
                        for i, result in enumerate(details, 1):
                            with st.container():
                                status = "✅" if result.get('correct') else "❌"
                                st.markdown(f"**{status} Question {i}:** {result.get('points', 0)}/{result.get('max_points', 1)} points")
                                if result.get('feedback'):
                                    st.markdown(f"   _{result['feedback']}_")
                    except json.JSONDecodeError:
                        st.text(evaluation['detailed_results'])


def extract_answers_from_file(uploaded_file) -> str:
    """Extract text from an uploaded answer file."""
    file_ext = Path(uploaded_file.name).suffix.lower()

    try:
        if file_ext == '.pdf':
            return extract_pdf_text(uploaded_file)
        elif file_ext in ['.jpg', '.jpeg', '.png']:
            return extract_image_text(uploaded_file)
        elif file_ext == '.txt':
            return uploaded_file.read().decode('utf-8')
        else:
            return ""
    except Exception as e:
        st.warning(f"Error extracting text: {str(e)}")
        return ""


def extract_pdf_text(uploaded_file) -> str:
    """Extract text from a PDF file."""
    try:
        reader = PdfReader(uploaded_file)
        text_parts = []
        
        for page in reader.pages:
            text = page.extract_text()
            if text:
                text_parts.append(text)
        
        return "\n".join(text_parts)
    except Exception as e:
        st.warning(f"Error reading PDF: {str(e)}")
        return ""


def extract_image_text(uploaded_file) -> str:
    """Extract text from an image using OCR."""
    try:
        image = Image.open(uploaded_file)
        text = pytesseract.image_to_string(image)
        return text
    except Exception as e:
        st.warning(f"Error performing OCR: {str(e)}")
        return ""


def save_answer_file(uploaded_file, student_name: str) -> str:
    """Save an uploaded answer file."""
    try:
        ANSWERS_DIR.mkdir(parents=True, exist_ok=True)
        
        # Create filename with student name
        safe_name = "".join(c for c in student_name if c.isalnum() or c in (' ', '-', '_')).rstrip()
        suffix = Path(uploaded_file.name).suffix
        file_path = ANSWERS_DIR / f"{safe_name}_{uploaded_file.name}"
        
        with open(file_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
        
        return str(file_path)
    except Exception as e:
        st.warning(f"Error saving file: {str(e)}")
        return ""


def evaluate_answers(
    exam_id: int,
    student_name: str,
    answers_text: str,
    file_path: str
) -> None:
    """Evaluate student answers using AI."""
    with st.spinner("Evaluating answers... This may take a moment."):
        try:
            # Get exam details
            exam = get_exam(exam_id)
            if not exam:
                st.error("Exam not found.")
                return

            # Save answer to database
            answer_id = add_answer(
                exam_id=exam_id,
                student_name=student_name,
                answers=answers_text,
                filepath=file_path
            )

            # Evaluate using AI
            evaluation_result = evaluate_with_ai(
                questions=exam['questions'],
                answers=answers_text
            )

            if evaluation_result:
                # Save evaluation
                add_evaluation(
                    answer_id=answer_id,
                    exam_id=exam_id,
                    score=evaluation_result['score'],
                    max_score=evaluation_result['max_score'],
                    feedback=evaluation_result['feedback'],
                    detailed_results=json.dumps(evaluation_result['details'])
                )

                st.success("✅ Evaluation complete!")
                
                # Display results
                score_pct = (evaluation_result['score'] / evaluation_result['max_score'] * 100) if evaluation_result['max_score'] > 0 else 0
                
                col1, col2, col3 = st.columns(3)
                col1.metric("Score", f"{evaluation_result['score']}/{evaluation_result['max_score']}")
                col2.metric("Percentage", f"{score_pct:.1f}%")
                col3.metric("Questions", len(evaluation_result['details']))

                st.markdown("### Feedback")
                st.markdown(evaluation_result['feedback'])

                st.markdown("### Detailed Results")
                for i, detail in enumerate(evaluation_result['details'], 1):
                    status = "✅" if detail.get('correct') else "❌"
                    st.markdown(f"**{status} Question {i}:** {detail.get('points', 0)}/{detail.get('max_points', 1)} points")
                    st.markdown(f"   _{detail.get('feedback', '')}_")
            else:
                st.error("Failed to evaluate answers. Please try again.")

        except Exception as e:
            st.error(f"Error during evaluation: {str(e)}")


def evaluate_with_ai(questions: str, answers: str) -> dict:
    """Evaluate answers using the Anthropic API."""
    client = Anthropic(api_key=ANTHROPIC_API_KEY)

    prompt = f"""You are an exam grader. Evaluate the following student answers against the exam questions.

Exam Questions:
{questions}

Student Answers:
{answers}

Provide your evaluation in the following JSON format:
{{
    "score": <total points earned>,
    "max_score": <maximum possible points>,
    "feedback": "<overall feedback for the student>",
    "details": [
        {{
            "question_number": 1,
            "correct": true/false,
            "points": <points earned>,
            "max_points": <max points for this question>,
            "feedback": "<specific feedback for this question>"
        }}
    ]
}}

Grading guidelines:
- Multiple Choice: 1 point each (correct or incorrect)
- Short Answer: 1-3 points based on completeness and accuracy
- Essay: 1-5 points based on depth, accuracy, and clarity
- True/False: 1 point each
- Fill in the Blank: 1 point each

Be fair but thorough. Provide constructive feedback.
Return ONLY the JSON object, no additional text."""

    try:
        response = client.messages.create(
            model=ANTHROPIC_MODEL,
            max_tokens=4096,
            messages=[
                {"role": "user", "content": prompt}
            ]
        )

        response_text = response.content[0].text.strip()
        
        # Parse JSON response
        if response_text.startswith('{'):
            result = json.loads(response_text)
        else:
            import re
            json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
            if json_match:
                result = json.loads(json_match.group())
            else:
                raise ValueError("Could not find JSON in response")

        return result

    except Exception as e:
        st.error(f"AI evaluation error: {str(e)}")
        return None
