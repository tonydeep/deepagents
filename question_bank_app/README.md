# Question Bank Generator

An AI-powered web application for generating and managing question banks for educational subjects. This application uses Claude AI (via Anthropic API) to intelligently generate questions based on topics, learning outcomes, Bloom's taxonomy levels, and various question types.

## Features

- **AI-Powered Question Generation**: Uses Claude AI to generate high-quality, pedagogically sound questions
- **Flexible Input Parameters**:
  - Subject name and description
  - Multiple topics
  - Learning outcomes
  - Bloom's taxonomy levels (Remember, Understand, Apply, Analyze, Evaluate, Create)
  - Question types (Multiple Choice, True/False, Short Answer, Essay, Fill in the Blank)
  - Customizable number of questions (1-50)

- **Question Bank Management**:
  - View all question banks in a card-based interface
  - Detailed view with questions organized by type
  - Edit and delete individual questions
  - Delete entire question banks
  - Export question banks to Markdown format

- **Modern UI**:
  - Responsive design with Tailwind CSS
  - Interactive modals for creating and viewing
  - Real-time form validation
  - Tag-based input for topics and outcomes

## Tech Stack

### Backend
- **FastAPI**: Modern Python web framework
- **SQLAlchemy**: ORM for database operations
- **SQLite**: Lightweight database
- **LangChain**: AI framework for Claude integration
- **Anthropic**: Claude AI API

### Frontend
- **HTML5/JavaScript**: Core web technologies
- **Tailwind CSS**: Utility-first CSS framework
- **Font Awesome**: Icon library

## Prerequisites

- Python 3.11 or higher
- Anthropic API key ([Get one here](https://console.anthropic.com/))

## Installation

### 1. Clone or Navigate to the Directory

```bash
cd question_bank_app
```

### 2. Set Up Backend

```bash
cd backend

# Create a virtual environment
python -m venv venv

# Activate virtual environment
# On Linux/Mac:
source venv/bin/activate
# On Windows:
# venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Create a `.env` file in the `backend` directory:

```bash
cp ../.env.example .env
```

Edit `.env` and add your Anthropic API key:

```
ANTHROPIC_API_KEY=your_anthropic_api_key_here
```

## Running the Application

### Start the Backend Server

From the `backend` directory with the virtual environment activated:

```bash
python main.py
```

Or using uvicorn directly:

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The backend API will be available at: `http://localhost:8000`

API Documentation (Swagger UI): `http://localhost:8000/docs`

### Access the Frontend

Open your web browser and navigate to:

```
http://localhost:8000
```

The frontend is served directly by the FastAPI application.

## Usage Guide

### Creating a Question Bank

1. Click the **"New Question Bank"** button in the navigation
2. Fill in the form:
   - **Subject Name**: Name of your subject (e.g., "Introduction to Computer Science")
   - **Subject Description**: Detailed description of the subject
   - **Topics**: Add topics one by one (press Enter after each)
   - **Learning Outcomes**: Add learning outcomes one by one (press Enter after each)
   - **Bloom's Taxonomy Level**: Select the cognitive level for questions
   - **Question Types**: Check one or more question types
   - **Number of Questions**: Specify how many questions to generate (1-50)
3. Click **"Generate Question Bank"**
4. Wait for AI to generate questions (typically 10-30 seconds)

### Viewing Question Banks

- All question banks are displayed as cards on the main page
- Click any card to view the full question bank with all questions
- Questions show:
  - Question type and difficulty level
  - Topic association
  - Question text
  - Options (for MCQ) with correct answer highlighted
  - Explanations

### Managing Questions

- **Delete a Question**: Click the trash icon on individual questions
- **Delete a Question Bank**: Click the "Delete" button in the question bank view
- **Export**: Click the "Export" button to download as Markdown file

### Exporting

Export creates a Markdown file containing:
- Subject information
- Topics and learning outcomes
- All questions with answers and explanations
- Proper formatting for easy sharing or printing

## API Endpoints

### Question Banks

- `POST /api/question-banks` - Generate a new question bank
- `GET /api/question-banks` - List all question banks
- `GET /api/question-banks/{id}` - Get specific question bank
- `DELETE /api/question-banks/{id}` - Delete a question bank

### Questions

- `PATCH /api/questions/{id}` - Update a question
- `DELETE /api/questions/{id}` - Delete a question

### Health Check

- `GET /api/health` - Check API health and generator status

## Database

The application uses SQLite with the following schema:

### QuestionBank Table
- `id`: Primary key
- `subject_name`: Name of the subject
- `subject_description`: Detailed description
- `topics`: JSON array of topics
- `learning_outcomes`: JSON array of learning outcomes
- `bloom_level`: Bloom's taxonomy level
- `created_at`, `updated_at`: Timestamps

### Question Table
- `id`: Primary key
- `question_bank_id`: Foreign key to QuestionBank
- `question_type`: Type of question (MCQ, True/False, etc.)
- `question_text`: The question itself
- `options`: JSON array of options (for MCQ)
- `correct_answer`: The correct answer
- `explanation`: Explanation of the answer
- `topic`: Associated topic
- `difficulty`: Difficulty level (Easy, Medium, Hard)
- `created_at`: Timestamp

The database file `question_bank.db` is created automatically in the `backend` directory.

## Bloom's Taxonomy Levels

The application supports all six levels of Bloom's Taxonomy:

1. **Remember**: Recall facts, terms, and basic concepts
2. **Understand**: Explain ideas and concepts
3. **Apply**: Use information in new situations
4. **Analyze**: Break down information and find patterns
5. **Evaluate**: Make judgments based on criteria
6. **Create**: Produce new or original work

Questions are tailored to assess the selected cognitive level.

## Troubleshooting

### "Question generator not initialized" Error

**Problem**: ANTHROPIC_API_KEY environment variable not set

**Solution**:
1. Check that you created a `.env` file in the `backend` directory
2. Verify your API key is correct
3. Restart the server after adding the key

### Questions Not Generating

**Problem**: API rate limits or network issues

**Solution**:
1. Check your Anthropic API account for rate limits
2. Try generating fewer questions at once
3. Check backend logs for specific errors

### Database Errors

**Problem**: Permission issues or corrupted database

**Solution**:
1. Ensure you have write permissions in the `backend` directory
2. Delete `question_bank.db` to start fresh (WARNING: This deletes all data)
3. Restart the server to recreate the database

### CORS Errors

**Problem**: Frontend can't connect to backend

**Solution**:
1. Ensure backend is running on port 8000
2. Check browser console for specific errors
3. Verify you're accessing the frontend through `http://localhost:8000`, not a file:// URL

## Development

### Project Structure

```
question_bank_app/
├── backend/
│   ├── main.py                 # FastAPI application
│   ├── database.py             # Database configuration
│   ├── models.py               # SQLAlchemy models
│   ├── schemas.py              # Pydantic schemas
│   ├── question_generator.py  # AI question generation
│   ├── requirements.txt        # Python dependencies
│   └── .env                    # Environment variables (create this)
├── frontend/
│   ├── index.html              # Main HTML file
│   └── app.js                  # JavaScript application
├── .env.example                # Example environment file
└── README.md                   # This file
```

### Adding New Question Types

To add new question types:

1. Update the frontend form in `frontend/index.html`
2. Update the `QuestionType` enum in `backend/schemas.py` if needed
3. Modify the question generation prompt in `backend/question_generator.py`
4. Update the question rendering in `frontend/app.js`

### Customizing the AI Model

Edit `backend/question_generator.py`:

```python
self.llm = ChatAnthropic(
    model="claude-sonnet-4-20250514",  # Change model here
    api_key=self.api_key,
    max_tokens=8000,                   # Adjust max tokens
    temperature=0.7,                    # Adjust creativity (0.0-1.0)
)
```

## License

This project is provided as-is for educational purposes.

## Support

For issues, questions, or contributions, please refer to the main DeepAgents repository.

## Future Enhancements

Potential improvements:
- User authentication and multi-user support
- Question editing interface
- Advanced filtering and search
- Question difficulty auto-classification
- Import questions from files
- More export formats (PDF, DOCX, JSON)
- Question analytics and statistics
- Duplicate question detection
- Question versioning and history

## Credits

Built with:
- [FastAPI](https://fastapi.tiangolo.com/)
- [LangChain](https://www.langchain.com/)
- [Anthropic Claude](https://www.anthropic.com/)
- [Tailwind CSS](https://tailwindcss.com/)
- [Font Awesome](https://fontawesome.com/)
