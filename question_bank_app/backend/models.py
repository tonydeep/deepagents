"""SQLAlchemy models for question bank database."""

from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from database import Base


class QuestionBank(Base):
    """Question bank containing metadata about a subject."""

    __tablename__ = "question_banks"

    id = Column(Integer, primary_key=True, index=True)
    subject_name = Column(String(255), nullable=False)
    subject_description = Column(Text, nullable=False)
    topics = Column(JSON, nullable=False)  # List of topics
    learning_outcomes = Column(JSON, nullable=False)  # List of learning outcomes
    bloom_level = Column(String(50), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationship to questions
    questions = relationship("Question", back_populates="question_bank", cascade="all, delete-orphan")


class Question(Base):
    """Individual question in a question bank."""

    __tablename__ = "questions"

    id = Column(Integer, primary_key=True, index=True)
    question_bank_id = Column(Integer, ForeignKey("question_banks.id"), nullable=False)
    question_type = Column(String(50), nullable=False)  # MCQ, True/False, Short Answer, Essay, etc.
    question_text = Column(Text, nullable=False)
    options = Column(JSON, nullable=True)  # For MCQ questions: list of options
    correct_answer = Column(Text, nullable=True)
    explanation = Column(Text, nullable=True)
    topic = Column(String(255), nullable=True)
    difficulty = Column(String(20), nullable=True)  # Easy, Medium, Hard
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationship to question bank
    question_bank = relationship("QuestionBank", back_populates="questions")
