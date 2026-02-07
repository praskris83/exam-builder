# 📝 Exam Builder

A Streamlit application designed for parents to help their children prepare for school exams. Upload textbook PDFs, tag them by subject, generate practice exams using AI, and track your child's progress over time.

## Features

- **📚 Textbook Management**: Upload textbook PDFs and tag them by subject (Mathematics, Science, History, etc.)
- **✍️ AI-Powered Exam Creation**: Generate practice questions from textbook content using Claude AI
- **📝 Answer Sheet Evaluation**: Upload your child's handwritten or typed answers for AI-powered grading
- **📊 Progress Tracking**: Monitor your child's performance across subjects and tests over time

## How It Works

1. **Upload Textbooks**: Add your child's textbook PDFs and tag them by subject
2. **Create Practice Exams**: Select subjects/textbooks and let AI generate exam-style questions
3. **Child Takes the Test**: Print the exam or have your child answer on paper
4. **Upload Answers**: Scan or photograph the answer sheet and upload for evaluation
5. **Review Results**: Get detailed feedback and track improvement over time

## Prerequisites

- Python 3.8 or higher
- Tesseract OCR (for evaluating handwritten answer sheets)
- Anthropic API key

### Installing Tesseract OCR

Tesseract is required to read handwritten answers from scanned images.

**macOS:**
```bash
brew install tesseract
```

**Ubuntu/Debian:**
```bash
sudo apt-get install tesseract-ocr
```

**Windows:**
Download and install from: https://github.com/UB-Mannheim/tesseract/wiki

## Installation

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd exam-builder
   ```

2. **Create a virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables:**
   ```bash
   cp .env.example .env
   ```
   Edit `.env` and add your Anthropic API key.

## Usage

1. **Start the application:**
   ```bash
   streamlit run app.py
   ```

2. **Access the application:**
   Open your browser and navigate to `http://localhost:8501`

3. **Workflow for Parents:**

   **Step 1 - Add Textbooks (Admin)**
   - Upload your child's textbooks as PDFs
   - Tag each textbook with the appropriate subject
   - Add any reference books or study materials

   **Step 2 - Create Practice Exam**
   - Select subject/textbook
   - Choose number of questions and question types (MCQ, Short Answer, Long Answer)
   - Optionally focus on specific chapters or topics
   - AI generates exam-style questions based on the content

   **Step 3 - Conduct the Test**
   - Print the generated exam for your child
   - Set an appropriate time limit
   - Let your child complete the test

   **Step 4 - Evaluate Answers**
   - Scan or photograph your child's answer sheet
   - Upload for AI evaluation
   - Review detailed feedback and scores

   **Step 5 - Track Progress**
   - View performance history across subjects and tests
   - Identify weak areas that need more practice
   - Monitor improvement over time

## Supported Subjects

Tag your textbooks with any subject. Common examples include:

- Mathematics
- Science (Physics, Chemistry, Biology)
- Social Studies (History, Geography, Civics, Economics)
- English
- Languages (Tamil, Hindi, French, etc.)
- Computer Science
- And any other subject based on your curriculum

## Project Structure

```
exam-builder/
├── app.py                 # Main Streamlit application
├── config.py              # Configuration settings
├── requirements.txt       # Python dependencies
├── .env.example           # Environment variables template
├── .gitignore             # Git ignore rules
├── README.md              # Project documentation
├── modules/               # Application modules
│   ├── __init__.py
│   ├── db.py              # Database operations
│   ├── admin.py           # Textbook upload & management
│   ├── exam_creator.py    # AI exam generation
│   └── evaluator.py       # Answer sheet evaluation
└── data/                  # Data storage
    ├── textbooks/         # Uploaded textbook PDFs
    ├── exams/             # Generated practice exams
    └── answers/           # Child's answer sheets
```

## Configuration

Edit `config.py` to customize:
- Default number of questions per exam
- Question types (MCQ, Short Answer, Long Answer, True/False)
- File upload limits
- AI model selection

## Tips for Best Results

1. **Use quality textbook PDFs** - Clear, searchable PDFs provide the best source for question generation
2. **Organize by subject** - Tag textbooks correctly for better exam creation and progress tracking
3. **Scan answer sheets clearly** - Good lighting and flat pages improve OCR accuracy
4. **Be specific with topics** - When creating exams, mention specific chapters for focused practice
5. **Regular practice** - Create weekly tests to build exam readiness
6. **Review feedback together** - Discuss AI feedback with your child to reinforce learning

## API Keys

This application requires an Anthropic API key for AI features. Get your key at:
https://console.anthropic.com/

## Privacy Note

All data (textbooks, exams, answers) is stored locally on your computer. Nothing is uploaded to external servers except the text sent to Claude AI for question generation and answer evaluation.

## License

MIT License - See LICENSE file for details.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.
