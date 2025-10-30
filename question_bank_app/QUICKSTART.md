# Quick Start Guide

Get the Question Bank Generator running in 5 minutes!

## Prerequisites

- Python 3.11+ installed
- Anthropic API key ([Sign up here](https://console.anthropic.com/))

## Setup Steps

### 1. Set Up Environment

Create a `.env` file in the `backend` directory:

```bash
cd backend
cp ../.env.example .env
```

Edit `.env` and add your API key:
```
ANTHROPIC_API_KEY=sk-ant-your-key-here
```

### 2. Run the Application

#### On Linux/Mac:
```bash
./start.sh
```

#### On Windows:
```bash
start.bat
```

#### Manual Start:
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

### 3. Access the Application

Open your browser and go to:
```
http://localhost:8000
```

## Create Your First Question Bank

1. Click **"New Question Bank"** button
2. Fill in the form:
   - Subject: "Machine Learning Basics"
   - Description: "Introduction to ML algorithms and concepts"
   - Topics: Add "Supervised Learning", "Neural Networks", "Classification"
   - Learning Outcomes: Add relevant outcomes
   - Bloom Level: Select "Understand"
   - Question Types: Check "Multiple Choice" and "Short Answer"
   - Number: 5
3. Click **"Generate Question Bank"**
4. Wait 10-30 seconds for AI generation
5. View your generated questions!

## Features to Try

- **View Questions**: Click any question bank card
- **Export**: Download questions as Markdown
- **Delete**: Remove questions or entire banks
- **Multiple Banks**: Create question banks for different subjects

## Troubleshooting

**Issue**: "Question generator not initialized"
**Fix**: Make sure your `.env` file has a valid ANTHROPIC_API_KEY

**Issue**: Can't connect to server
**Fix**: Ensure no other service is using port 8000

**Issue**: Questions not generating
**Fix**: Check your API key has credits and you're not rate-limited

## Need Help?

See the full [README.md](README.md) for detailed documentation.

## Example API Request

```bash
curl -X POST http://localhost:8000/api/question-banks \
  -H "Content-Type: application/json" \
  -d '{
    "subject_name": "Python Programming",
    "subject_description": "Introduction to Python programming language",
    "topics": ["Variables", "Functions", "Loops"],
    "learning_outcomes": ["Understand Python syntax", "Write basic programs"],
    "bloom_level": "Apply",
    "question_types": ["Multiple Choice", "Short Answer"],
    "num_questions": 5
  }'
```

Enjoy generating educational content! 🎓
