"""Question generation using Claude via LangChain."""

import json
import os
from typing import List, Dict, Any
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage, SystemMessage


class QuestionGenerator:
    """Generate questions using Claude AI."""

    def __init__(self, api_key: str = None):
        """Initialize the question generator.

        Args:
            api_key: Anthropic API key. If None, uses ANTHROPIC_API_KEY env var.
        """
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
        if not self.api_key:
            raise ValueError("ANTHROPIC_API_KEY environment variable not set")

        self.llm = ChatAnthropic(
            model="claude-sonnet-4-20250514",
            api_key=self.api_key,
            max_tokens=8000,
            temperature=0.7,
        )

    def generate_questions(
        self,
        subject_name: str,
        subject_description: str,
        topics: List[str],
        learning_outcomes: List[str],
        bloom_level: str,
        question_types: List[str],
        num_questions: int,
    ) -> List[Dict[str, Any]]:
        """Generate questions based on the provided parameters.

        Args:
            subject_name: Name of the subject
            subject_description: Description of the subject
            topics: List of topics to cover
            learning_outcomes: List of learning outcomes
            bloom_level: Bloom's taxonomy level
            question_types: Types of questions to generate
            num_questions: Number of questions to generate

        Returns:
            List of generated questions with metadata
        """
        system_prompt = self._create_system_prompt()
        user_prompt = self._create_user_prompt(
            subject_name,
            subject_description,
            topics,
            learning_outcomes,
            bloom_level,
            question_types,
            num_questions,
        )

        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_prompt),
        ]

        response = self.llm.invoke(messages)
        questions = self._parse_response(response.content)

        return questions

    def _create_system_prompt(self) -> str:
        """Create the system prompt for question generation."""
        return """You are an expert educational assessment designer. Your role is to create high-quality, pedagogically sound questions that effectively assess student learning.

Guidelines for question creation:
1. Align questions with the specified Bloom's taxonomy level
2. Ensure questions are clear, unambiguous, and well-structured
3. For multiple choice questions, create plausible distractors
4. Provide comprehensive explanations for correct answers
5. Vary difficulty levels appropriately
6. Ensure questions cover different aspects of the topics

Question Types:
- Multiple Choice (MCQ): 4 options with one correct answer
- True/False: Statement with boolean answer
- Short Answer: Requires brief written response
- Essay: Requires extended written response
- Fill in the Blank: Statement with missing word/phrase

Return your response as a valid JSON array of question objects."""

    def _create_user_prompt(
        self,
        subject_name: str,
        subject_description: str,
        topics: List[str],
        learning_outcomes: List[str],
        bloom_level: str,
        question_types: List[str],
        num_questions: int,
    ) -> str:
        """Create the user prompt with all parameters."""
        topics_str = "\n".join([f"- {topic}" for topic in topics])
        outcomes_str = "\n".join([f"- {outcome}" for outcome in learning_outcomes])
        types_str = ", ".join(question_types)

        bloom_descriptions = {
            "Remember": "Focus on recall of facts, terms, and basic concepts",
            "Understand": "Focus on explaining ideas and concepts",
            "Apply": "Focus on using information in new situations",
            "Analyze": "Focus on breaking down information and finding patterns",
            "Evaluate": "Focus on making judgments based on criteria",
            "Create": "Focus on producing new or original work",
        }

        bloom_desc = bloom_descriptions.get(bloom_level, "")

        return f"""Generate {num_questions} educational assessment questions with the following specifications:

**Subject:** {subject_name}

**Subject Description:**
{subject_description}

**Topics to Cover:**
{topics_str}

**Learning Outcomes:**
{outcomes_str}

**Bloom's Taxonomy Level:** {bloom_level}
{bloom_desc}

**Question Types:** {types_str}

**Requirements:**
1. Distribute questions across the provided topics
2. Align each question with the learning outcomes
3. Vary difficulty levels (Easy, Medium, Hard)
4. For MCQ: provide 4 options with one correct answer
5. For True/False: provide a clear statement
6. Include explanations for all answers
7. Ensure questions assess the {bloom_level} cognitive level

Return your response as a JSON array with this exact structure:
```json
[
  {{
    "question_type": "Multiple Choice" | "True/False" | "Short Answer" | "Essay" | "Fill in the Blank",
    "question_text": "The question text",
    "options": ["Option A", "Option B", "Option C", "Option D"],  // Only for MCQ
    "correct_answer": "The correct answer",
    "explanation": "Detailed explanation of why this is correct",
    "topic": "The specific topic this question covers",
    "difficulty": "Easy" | "Medium" | "Hard"
  }}
]
```

Generate the questions now:"""

    def _parse_response(self, response_content: str) -> List[Dict[str, Any]]:
        """Parse the LLM response and extract questions.

        Args:
            response_content: Raw response from Claude

        Returns:
            List of parsed question dictionaries
        """
        try:
            # Try to find JSON in the response
            start_idx = response_content.find("[")
            end_idx = response_content.rfind("]") + 1

            if start_idx == -1 or end_idx == 0:
                raise ValueError("No JSON array found in response")

            json_str = response_content[start_idx:end_idx]
            questions = json.loads(json_str)

            # Validate and clean the questions
            cleaned_questions = []
            for q in questions:
                if "question_text" in q and "question_type" in q:
                    cleaned_questions.append(q)

            return cleaned_questions

        except json.JSONDecodeError as e:
            print(f"Error parsing JSON response: {e}")
            print(f"Response content: {response_content}")
            return []
        except Exception as e:
            print(f"Error processing response: {e}")
            return []
