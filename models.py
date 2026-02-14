from pydantic import BaseModel
from typing import Optional, Dict, Any


class GenericExtraction(BaseModel):
    """
    Generic structured output for any document type.
    You will define the actual keys in your prompt (LLM side).
    """
    fields: Dict[str, Any]


class ExtractResponse(BaseModel):
    filename: str
    content_type: str
    raw_text: str
    extracted: GenericExtraction
