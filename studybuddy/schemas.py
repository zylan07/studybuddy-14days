from pydantic import BaseModel, Field, field_validator


class Flashcard(BaseModel):
    question: str = Field(description="A short, clear study question")
    answer: str = Field(description="A concise one-line answer")


class FlashcardSet(BaseModel):
    topic: str = Field(description="The topic covered by these flashcards")
    cards: list[Flashcard] = Field(description="List of generated flashcards")


class QuizQuestion(BaseModel):
    question: str = Field(description="A multiple-choice question about the topic")
    options: list[str] = Field(description="Exactly 4 answer choices")
    correct_index: int = Field(
        description="0-based index of the correct option (0, 1, 2, or 3)"
    )

    @field_validator("options")
    @classmethod
    def check_four_options(cls, value: list[str]) -> list[str]:
        if len(value) != 4:
            raise ValueError(f"Expected 4 options, got {len(value)}.")
        return value

    @field_validator("correct_index")
    @classmethod
    def check_correct_index(cls, value: int) -> int:
        if not 0 <= value <= 3:
            raise ValueError(
                f"correct_index must be between 0 and 3, got {value}."
            )
        return value


class QuizSet(BaseModel):
    topic: str = Field(description="The topic covered by this quiz")
    questions: list[QuizQuestion] = Field(
        description="List of multiple-choice questions"
    )