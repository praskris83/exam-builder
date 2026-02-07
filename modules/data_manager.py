"""
Exam Builder - Data Manager Module

Handles all data operations using YAML file storage.
"""

import yaml
from pathlib import Path
from typing import Optional
from datetime import datetime

from config import DATA_FILE_PATH


def _get_default_data() -> dict:
    """Return the default data structure."""
    return {
        "subjects": {},
        "exams": [],
        "evaluations": []
    }


def load_data() -> dict:
    """
    Load data from the YAML file.
    Creates the file with default structure if it doesn't exist.
    
    Returns:
        dict: The loaded data structure
    """
    try:
        if not DATA_FILE_PATH.exists():
            # Create default data file
            save_data(_get_default_data())
            return _get_default_data()
        
        with open(DATA_FILE_PATH, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
        
        # Handle empty file or invalid content
        if data is None:
            return _get_default_data()
        
        # Ensure all required keys exist
        default = _get_default_data()
        for key in default:
            if key not in data:
                data[key] = default[key]
        
        return data
    
    except yaml.YAMLError as e:
        print(f"Error parsing YAML file: {e}")
        return _get_default_data()
    
    except IOError as e:
        print(f"Error reading data file: {e}")
        return _get_default_data()


def save_data(data: dict) -> bool:
    """
    Save data to the YAML file.
    
    Args:
        data: The data structure to save
        
    Returns:
        bool: True if successful, False otherwise
    """
    try:
        # Ensure parent directory exists
        DATA_FILE_PATH.parent.mkdir(parents=True, exist_ok=True)
        
        with open(DATA_FILE_PATH, "w", encoding="utf-8") as f:
            yaml.dump(data, f, default_flow_style=False, allow_unicode=True, sort_keys=False)
        
        return True
    
    except IOError as e:
        print(f"Error writing data file: {e}")
        return False
    
    except yaml.YAMLError as e:
        print(f"Error serializing data to YAML: {e}")
        return False


# =============================================================================
# Subject Operations
# =============================================================================

def add_subject(name: str) -> bool:
    """
    Add a new subject.
    
    Args:
        name: The subject name
        
    Returns:
        bool: True if successful, False if subject already exists
    """
    data = load_data()
    
    # Check if subject already exists (case-insensitive)
    if name.lower() in [s.lower() for s in data["subjects"].keys()]:
        return False
    
    data["subjects"][name] = {
        "chapters": [],
        "created_at": datetime.now().isoformat()
    }
    
    return save_data(data)


def get_subjects() -> dict:
    """
    Get all subjects.
    
    Returns:
        dict: Dictionary of subjects with their data
    """
    data = load_data()
    return data.get("subjects", {})


def delete_subject(name: str) -> bool:
    """
    Delete a subject and all its chapters.
    
    Args:
        name: The subject name
        
    Returns:
        bool: True if successful, False otherwise
    """
    data = load_data()
    
    if name not in data["subjects"]:
        return False
    
    del data["subjects"][name]
    return save_data(data)


# =============================================================================
# Chapter Operations
# =============================================================================

def add_chapter(
    subject: str,
    chapter_num: int,
    title: str,
    description: str = "",
    file_path: str = ""
) -> bool:
    """
    Add a new chapter to a subject.
    
    Args:
        subject: The subject name
        chapter_num: The chapter number
        title: The chapter title
        description: Optional chapter description
        file_path: Optional path to the chapter PDF
        
    Returns:
        bool: True if successful, False otherwise
    """
    data = load_data()
    
    # Check if subject exists
    if subject not in data["subjects"]:
        print(f"Subject '{subject}' does not exist. Creating it.")
        data["subjects"][subject] = {
            "chapters": [],
            "created_at": datetime.now().isoformat()
        }
    
    # Check if chapter number already exists
    for chapter in data["subjects"][subject]["chapters"]:
        if chapter["chapter_num"] == chapter_num:
            print(f"Chapter {chapter_num} already exists in {subject}")
            return False
    
    chapter_data = {
        "chapter_num": chapter_num,
        "title": title,
        "description": description,
        "file_path": file_path,
        "created_at": datetime.now().isoformat()
    }
    
    data["subjects"][subject]["chapters"].append(chapter_data)
    
    # Sort chapters by chapter number
    data["subjects"][subject]["chapters"].sort(key=lambda x: x["chapter_num"])
    
    return save_data(data)


def get_chapters(subject: str) -> list:
    """
    Get all chapters for a subject.
    
    Args:
        subject: The subject name
        
    Returns:
        list: List of chapters for the subject
    """
    data = load_data()
    
    if subject not in data["subjects"]:
        return []
    
    return data["subjects"][subject].get("chapters", [])


def get_chapter(subject: str, chapter_num: int) -> Optional[dict]:
    """
    Get a specific chapter by subject and chapter number.
    
    Args:
        subject: The subject name
        chapter_num: The chapter number
        
    Returns:
        dict or None: The chapter data if found
    """
    chapters = get_chapters(subject)
    
    for chapter in chapters:
        if chapter["chapter_num"] == chapter_num:
            return chapter
    
    return None


def update_chapter(
    subject: str,
    chapter_num: int,
    title: str = None,
    description: str = None,
    file_path: str = None
) -> bool:
    """
    Update an existing chapter.
    
    Args:
        subject: The subject name
        chapter_num: The chapter number
        title: Optional new title
        description: Optional new description
        file_path: Optional new file path
        
    Returns:
        bool: True if successful, False otherwise
    """
    data = load_data()
    
    if subject not in data["subjects"]:
        return False
    
    for chapter in data["subjects"][subject]["chapters"]:
        if chapter["chapter_num"] == chapter_num:
            if title is not None:
                chapter["title"] = title
            if description is not None:
                chapter["description"] = description
            if file_path is not None:
                chapter["file_path"] = file_path
            chapter["updated_at"] = datetime.now().isoformat()
            return save_data(data)
    
    return False


def delete_chapter(subject: str, chapter_num: int) -> bool:
    """
    Delete a chapter from a subject.
    
    Args:
        subject: The subject name
        chapter_num: The chapter number
        
    Returns:
        bool: True if successful, False otherwise
    """
    data = load_data()
    
    if subject not in data["subjects"]:
        return False
    
    chapters = data["subjects"][subject]["chapters"]
    original_len = len(chapters)
    
    data["subjects"][subject]["chapters"] = [
        c for c in chapters if c["chapter_num"] != chapter_num
    ]
    
    if len(data["subjects"][subject]["chapters"]) < original_len:
        return save_data(data)
    
    return False


# =============================================================================
# Exam Operations
# =============================================================================

def add_exam(
    title: str,
    subject: str,
    chapters: list,
    questions: list,
    num_questions: int,
    question_types: list
) -> int:
    """
    Add a new exam.
    
    Args:
        title: Exam title
        subject: Subject name
        chapters: List of chapter numbers included
        questions: List of question dictionaries
        num_questions: Number of questions
        question_types: List of question types
        
    Returns:
        int: The exam ID (index) or -1 if failed
    """
    data = load_data()
    
    exam_data = {
        "id": len(data["exams"]) + 1,
        "title": title,
        "subject": subject,
        "chapters": chapters,
        "questions": questions,
        "num_questions": num_questions,
        "question_types": question_types,
        "created_at": datetime.now().isoformat()
    }
    
    data["exams"].append(exam_data)
    
    if save_data(data):
        return exam_data["id"]
    return -1


def get_exams() -> list:
    """
    Get all exams.
    
    Returns:
        list: List of all exams
    """
    data = load_data()
    return data.get("exams", [])


def get_exam(exam_id: int) -> Optional[dict]:
    """
    Get a specific exam by ID.
    
    Args:
        exam_id: The exam ID
        
    Returns:
        dict or None: The exam data if found
    """
    exams = get_exams()
    
    for exam in exams:
        if exam["id"] == exam_id:
            return exam
    
    return None


# =============================================================================
# Evaluation Operations
# =============================================================================

def add_evaluation(
    exam_id: int,
    student_name: str,
    answers: str,
    score: float,
    max_score: float,
    feedback: str,
    detailed_results: list
) -> int:
    """
    Add a new evaluation.
    
    Args:
        exam_id: The exam ID
        student_name: Student name
        answers: Student's answers
        score: Score achieved
        max_score: Maximum possible score
        feedback: Overall feedback
        detailed_results: Detailed results per question
        
    Returns:
        int: The evaluation ID or -1 if failed
    """
    data = load_data()
    
    evaluation_data = {
        "id": len(data["evaluations"]) + 1,
        "exam_id": exam_id,
        "student_name": student_name,
        "answers": answers,
        "score": score,
        "max_score": max_score,
        "feedback": feedback,
        "detailed_results": detailed_results,
        "created_at": datetime.now().isoformat()
    }
    
    data["evaluations"].append(evaluation_data)
    
    if save_data(data):
        return evaluation_data["id"]
    return -1


def get_evaluations(exam_id: int = None, student_name: str = None) -> list:
    """
    Get evaluations, optionally filtered by exam or student.
    
    Args:
        exam_id: Optional exam ID to filter by
        student_name: Optional student name to filter by
        
    Returns:
        list: List of evaluations
    """
    data = load_data()
    evaluations = data.get("evaluations", [])
    
    if exam_id is not None:
        evaluations = [e for e in evaluations if e["exam_id"] == exam_id]
    
    if student_name is not None:
        evaluations = [e for e in evaluations if e["student_name"].lower() == student_name.lower()]
    
    return evaluations


def get_evaluation(evaluation_id: int) -> Optional[dict]:
    """
    Get a specific evaluation by ID.
    
    Args:
        evaluation_id: The evaluation ID
        
    Returns:
        dict or None: The evaluation data if found
    """
    data = load_data()
    
    for evaluation in data.get("evaluations", []):
        if evaluation["id"] == evaluation_id:
            return evaluation
    
    return None
