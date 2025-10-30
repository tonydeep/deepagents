"""FastAPI application for Question Bank Generator."""

import os
from pathlib import Path
from typing import List
from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from dotenv import load_dotenv

import models
import schemas
from database import engine, get_db
from question_generator import QuestionGenerator

# Load environment variables
load_dotenv()

# Create database tables
models.Base.metadata.create_all(bind=engine)

# Get the base directory
BASE_DIR = Path(__file__).resolve().parent
FRONTEND_DIR = BASE_DIR.parent / "frontend"

# Initialize FastAPI app
app = FastAPI(
    title="Question Bank Generator",
    description="AI-powered question bank generation and management system",
    version="1.0.0",
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize question generator
try:
    question_generator = QuestionGenerator()
except ValueError as e:
    print(f"Warning: {e}")
    question_generator = None


# Mount static files
app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")


@app.get("/")
async def root():
    """Serve the frontend application."""
    return FileResponse(FRONTEND_DIR / "index.html")


@app.get("/app.js")
async def serve_js():
    """Serve the JavaScript application."""
    return FileResponse(FRONTEND_DIR / "app.js")


@app.post("/api/question-banks", response_model=schemas.QuestionBankResponse, status_code=status.HTTP_201_CREATED)
async def create_question_bank(
    request: schemas.QuestionGenerationRequest,
    db: Session = Depends(get_db),
):
    """Generate a new question bank with AI-generated questions.

    Args:
        request: Question generation parameters
        db: Database session

    Returns:
        Created question bank with generated questions
    """
    if not question_generator:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Question generator not initialized. Please set ANTHROPIC_API_KEY environment variable.",
        )

    try:
        # Generate questions using Claude
        generated_questions = question_generator.generate_questions(
            subject_name=request.subject_name,
            subject_description=request.subject_description,
            topics=request.topics,
            learning_outcomes=request.learning_outcomes,
            bloom_level=request.bloom_level,
            question_types=request.question_types,
            num_questions=request.num_questions,
        )

        if not generated_questions:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to generate questions. Please try again.",
            )

        # Create question bank
        db_question_bank = models.QuestionBank(
            subject_name=request.subject_name,
            subject_description=request.subject_description,
            topics=request.topics,
            learning_outcomes=request.learning_outcomes,
            bloom_level=request.bloom_level,
        )
        db.add(db_question_bank)
        db.flush()  # Get the ID without committing

        # Add generated questions to the database
        for q_data in generated_questions:
            db_question = models.Question(
                question_bank_id=db_question_bank.id,
                question_type=q_data.get("question_type", "Unknown"),
                question_text=q_data.get("question_text", ""),
                options=q_data.get("options"),
                correct_answer=q_data.get("correct_answer"),
                explanation=q_data.get("explanation"),
                topic=q_data.get("topic"),
                difficulty=q_data.get("difficulty"),
            )
            db.add(db_question)

        db.commit()
        db.refresh(db_question_bank)

        return db_question_bank

    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error generating question bank: {str(e)}",
        )


@app.get("/api/question-banks", response_model=List[schemas.QuestionBankSummary])
async def list_question_banks(db: Session = Depends(get_db)):
    """List all question banks with summary information.

    Args:
        db: Database session

    Returns:
        List of question bank summaries
    """
    question_banks = db.query(models.QuestionBank).all()

    return [
        schemas.QuestionBankSummary(
            id=qb.id,
            subject_name=qb.subject_name,
            subject_description=qb.subject_description,
            topics=qb.topics,
            bloom_level=qb.bloom_level,
            created_at=qb.created_at,
            question_count=len(qb.questions),
        )
        for qb in question_banks
    ]


@app.get("/api/question-banks/{question_bank_id}", response_model=schemas.QuestionBankResponse)
async def get_question_bank(question_bank_id: int, db: Session = Depends(get_db)):
    """Get a specific question bank with all its questions.

    Args:
        question_bank_id: ID of the question bank
        db: Database session

    Returns:
        Question bank with all questions
    """
    question_bank = db.query(models.QuestionBank).filter(models.QuestionBank.id == question_bank_id).first()

    if not question_bank:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Question bank not found")

    return question_bank


@app.delete("/api/question-banks/{question_bank_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_question_bank(question_bank_id: int, db: Session = Depends(get_db)):
    """Delete a question bank and all its questions.

    Args:
        question_bank_id: ID of the question bank to delete
        db: Database session
    """
    question_bank = db.query(models.QuestionBank).filter(models.QuestionBank.id == question_bank_id).first()

    if not question_bank:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Question bank not found")

    db.delete(question_bank)
    db.commit()


@app.patch("/api/questions/{question_id}", response_model=schemas.QuestionResponse)
async def update_question(
    question_id: int,
    question_update: schemas.QuestionUpdate,
    db: Session = Depends(get_db),
):
    """Update a specific question.

    Args:
        question_id: ID of the question to update
        question_update: Fields to update
        db: Database session

    Returns:
        Updated question
    """
    question = db.query(models.Question).filter(models.Question.id == question_id).first()

    if not question:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Question not found")

    # Update fields if provided
    update_data = question_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(question, field, value)

    db.commit()
    db.refresh(question)

    return question


@app.delete("/api/questions/{question_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_question(question_id: int, db: Session = Depends(get_db)):
    """Delete a specific question.

    Args:
        question_id: ID of the question to delete
        db: Database session
    """
    question = db.query(models.Question).filter(models.Question.id == question_id).first()

    if not question:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Question not found")

    db.delete(question)
    db.commit()


@app.get("/api/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "generator_ready": question_generator is not None,
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
