import json
import logging
from pydantic import ValidationError
from app.models.recommendation import RecommendationResponse

logger = logging.getLogger(__name__)

class ResponseParser:
    @staticmethod
    def parse_response(raw_text: str) -> RecommendationResponse:
        """
        Parses LLM response string into RecommendationResponse.
        Cleans markdown formatting if present.
        """
        if not raw_text:
            raise ValueError("Empty response received from LLM.")
            
        cleaned_text = raw_text.strip()
        
        # Strip code block markdown if present
        if cleaned_text.startswith("```"):
            lines = cleaned_text.splitlines()
            # Remove the opening line (e.g. ```json or ```)
            if lines[0].startswith("```"):
                lines = lines[1:]
            # Remove the closing line (e.g. ```)
            if lines and lines[-1].strip() == "```":
                lines = lines[:-1]
            cleaned_text = "\n".join(lines).strip()
            
        try:
            data = json.loads(cleaned_text)
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse LLM response as JSON. Raw response: {raw_text}")
            raise ValueError(f"LLM response is not valid JSON: {str(e)}")
            
        try:
            return RecommendationResponse.model_validate(data)
        except ValidationError as e:
            logger.error(f"LLM JSON response failed validation: {e.errors()}. Decoded JSON: {data}")
            raise ValueError(f"LLM JSON schema validation failed: {str(e)}")
