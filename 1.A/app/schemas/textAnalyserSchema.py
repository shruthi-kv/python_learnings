from pydantic import BaseModel, field_validator
from typing import Literal

class TextRequest(BaseModel):
    text : str
    @field_validator("text")
    @classmethod
    def text_must_not_be_empty(cls, value:str)-> str:
        if not value.strip():
            raise ValueError("Text must not be empty")
        return value

class AnalysisResponse(BaseModel):
    summary : str
    skills : list[str]
    experience_years : int | None= None
    career_goal : str | None=None
    sentiment : Literal["positive","negative","neutral"]