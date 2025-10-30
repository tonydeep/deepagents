"""Pydantic schemas for API request/response validation."""

from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field


class QuestionGenerationRequest(BaseModel):
    """Request schema for generating questions."""

    subject_name: str = Field(..., min_length=1, max_length=255)
    subject_description: str = Field(..., min_length=10)
    topics: List[str] = Field(..., min_items=1)
    learning_outcomes: List[str] = Field(..., min_items=1)
    bloom_level: str = Field(..., pattern="^(Remember|Understand|Apply|Analyze|Evaluate|Create)$")
    question_types: List[str] = Field(..., min_items=1)
    num_questions: int = Field(..., ge=1, le=50)


class QuestionResponse(BaseModel):
    """Response schema for a single question."""

    id: int
    question_bank_id: int
    question_type: str
    question_text: str
    options: Optional[List[str]] = None
    correct_answer: Optional[str] = None
    explanation: Optional[str] = None
    topic: Optional[str] = None
    difficulty: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class QuestionBankResponse(BaseModel):
    """Response schema for a question bank."""

    id: int
    subject_name: str
    subject_description: str
    topics: List[str]
    learning_outcomes: List[str]
    bloom_level: str
    created_at: datetime
    updated_at: datetime
    questions: List[QuestionResponse] = []

    class Config:
        from_attributes = True


class QuestionBankSummary(BaseModel):
    """Summary of a question bank without questions."""

    id: int
    subject_name: str
    subject_description: str
    topics: List[str]
    bloom_level: str
    created_at: datetime
    question_count: int

    class Config:
        from_attributes = True


class QuestionUpdate(BaseModel):
    """Schema for updating a question."""

    question_text: Optional[str] = None
    options: Optional[List[str]] = None
    correct_answer: Optional[str] = None
    explanation: Optional[str] = None
    topic: Optional[str] = None
    difficulty: Optional[str] = None
