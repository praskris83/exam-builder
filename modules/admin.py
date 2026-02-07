"""
Exam Builder - Admin Module

Handles administrative functions including textbook management.
"""

import os
from pathlib import Path

import streamlit as st

from config import TEXTBOOKS_DIR, ALLOWED_TEXTBOOK_EXTENSIONS, MAX_FILE_SIZE_MB
from modules.db import add_textbook, get_all_textbooks, delete_textbook, get_textbook


def render_admin_page() -> None:
    """Render the admin page."""
    st.title("📚 Admin - Textbook Management")
    st.markdown("---")

    tab1, tab2 = st.tabs(["Upload Textbook", "Manage Textbooks"])

    with tab1:
        render_upload_section()

    with tab2:
        render_manage_section()


def render_upload_section() -> None:
    """Render the textbook upload section."""
    st.subheader("Upload New Textbook")

    with st.form("upload_form"):
        name = st.text_input("Textbook Name*", placeholder="e.g., Introduction to Python")
        description = st.text_area("Description", placeholder="Brief description of the textbook...")
        
        uploaded_file = st.file_uploader(
            "Choose a file",
            type=[ext.lstrip('.') for ext in ALLOWED_TEXTBOOK_EXTENSIONS],
            help=f"Allowed formats: {', '.join(ALLOWED_TEXTBOOK_EXTENSIONS)}. Max size: {MAX_FILE_SIZE_MB}MB"
        )

        submitted = st.form_submit_button("Upload Textbook", use_container_width=True)

        if submitted:
            if not name:
                st.error("Please provide a textbook name.")
            elif not uploaded_file:
                st.error("Please select a file to upload.")
            else:
                # Save the file
                file_path = save_uploaded_file(uploaded_file)
                
                if file_path:
                    # Add to database
                    textbook_id = add_textbook(
                        name=name,
                        filename=uploaded_file.name,
                        filepath=str(file_path),
                        file_type=Path(uploaded_file.name).suffix,
                        file_size=uploaded_file.size,
                        description=description
                    )
                    
                    st.success(f"✅ Textbook '{name}' uploaded successfully!")
                    st.balloons()
                else:
                    st.error("Failed to save the file. Please try again.")


def render_manage_section() -> None:
    """Render the textbook management section."""
    st.subheader("Existing Textbooks")

    textbooks = get_all_textbooks()

    if not textbooks:
        st.info("No textbooks uploaded yet. Use the 'Upload Textbook' tab to add your first textbook.")
        return

    for textbook in textbooks:
        with st.expander(f"📖 {textbook['name']}", expanded=False):
            col1, col2 = st.columns([3, 1])
            
            with col1:
                st.markdown(f"**Filename:** {textbook['filename']}")
                st.markdown(f"**Type:** {textbook['file_type']}")
                st.markdown(f"**Size:** {format_file_size(textbook['file_size'])}")
                st.markdown(f"**Uploaded:** {textbook['created_at']}")
                
                if textbook['description']:
                    st.markdown(f"**Description:** {textbook['description']}")
            
            with col2:
                if st.button("🗑️ Delete", key=f"delete_{textbook['id']}", use_container_width=True):
                    if delete_textbook_with_file(textbook['id'], textbook['filepath']):
                        st.success("Textbook deleted!")
                        st.rerun()
                    else:
                        st.error("Failed to delete textbook.")


def save_uploaded_file(uploaded_file) -> Path:
    """Save an uploaded file to the textbooks directory."""
    try:
        # Ensure directory exists
        TEXTBOOKS_DIR.mkdir(parents=True, exist_ok=True)
        
        # Create unique filename
        file_path = TEXTBOOKS_DIR / uploaded_file.name
        
        # Handle duplicate filenames
        counter = 1
        while file_path.exists():
            stem = Path(uploaded_file.name).stem
            suffix = Path(uploaded_file.name).suffix
            file_path = TEXTBOOKS_DIR / f"{stem}_{counter}{suffix}"
            counter += 1
        
        # Save file
        with open(file_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
        
        return file_path
    
    except Exception as e:
        st.error(f"Error saving file: {e}")
        return None


def delete_textbook_with_file(textbook_id: int, filepath: str) -> bool:
    """Delete a textbook from database and remove the file."""
    try:
        # Delete file
        file_path = Path(filepath)
        if file_path.exists():
            file_path.unlink()
        
        # Delete from database
        return delete_textbook(textbook_id)
    
    except Exception as e:
        st.error(f"Error deleting textbook: {e}")
        return False


def format_file_size(size_bytes: int) -> str:
    """Format file size in human-readable format."""
    if size_bytes is None:
        return "Unknown"
    
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024
    
    return f"{size_bytes:.1f} TB"
