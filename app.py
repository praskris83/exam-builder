"""
Exam Builder - Main Application Entry Point

A Streamlit application for creating and evaluating exams using AI.
"""

import streamlit as st
from dotenv import load_dotenv

from config import APP_TITLE, APP_ICON, PAGE_LAYOUT
from modules.data_manager import load_data

# Load environment variables
load_dotenv()

# Page configuration
st.set_page_config(
    page_title=APP_TITLE,
    page_icon=APP_ICON,
    layout=PAGE_LAYOUT,
    initial_sidebar_state="expanded"
)


def main():
    """Main application function."""
    # Initialize data file (creates if doesn't exist)
    load_data()

    # Sidebar navigation
    st.sidebar.title(f"{APP_ICON} {APP_TITLE}")
    
    page = st.sidebar.radio(
        "Navigation",
        ["Home", "Admin", "Create Exam", "Evaluate Answers"]
    )

    # Page routing
    if page == "Home":
        show_home()
    elif page == "Admin":
        show_admin()
    elif page == "Create Exam":
        show_exam_creator()
    elif page == "Evaluate Answers":
        show_evaluator()


def show_home():
    """Display the home page."""
    st.title(f"{APP_ICON} {APP_TITLE}")
    st.markdown("---")
    
    st.markdown("""
    Welcome to **Exam Builder**! This application helps you:
    
    - 📚 **Manage Textbooks**: Upload and organize your learning materials
    - ✍️ **Create Exams**: Generate exams from your textbooks using AI
    - 📝 **Evaluate Answers**: Automatically grade student responses
    
    ### Getting Started
    
    1. Go to **Admin** to upload textbooks
    2. Use **Create Exam** to generate questions from your materials
    3. Use **Evaluate Answers** to grade completed exams
    
    Select a page from the sidebar to begin.
    """)


def show_admin():
    """Display the admin page."""
    from modules.admin import render_admin_page
    render_admin_page()


def show_exam_creator():
    """Display the exam creator page."""
    from modules.exam_creator import render_exam_creator_page
    render_exam_creator_page()


def show_evaluator():
    """Display the evaluator page."""
    from modules.evaluator import render_evaluator_page
    render_evaluator_page()


if __name__ == "__main__":
    main()
