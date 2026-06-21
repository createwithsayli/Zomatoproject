import logging
import os
from typing import List, Dict, Optional
from groq import Groq, APIError, APIConnectionError, RateLimitError, APITimeoutError
from app.llm.client import LLMClient
from app.config import get_settings

logger = logging.getLogger(__name__)

class GroqClient(LLMClient):
    def __init__(
        self,
        api_key: Optional[str] = None,
        default_model: Optional[str] = None,
        fallback_model: Optional[str] = None
    ):
        settings = get_settings()
        self.api_key = api_key or settings.groq_api_key or os.environ.get("GROQ_API_KEY", "")
        
        # If it's the placeholder from .env.example, treat it as empty
        if self.api_key == "your_groq_api_key_here":
            self.api_key = ""
            
        self.default_model = default_model or settings.groq_model or "llama-3.3-70b-versatile"
        self.fallback_model = fallback_model or settings.groq_fallback_model or "llama-3.1-8b-instant"
        
        if not self.api_key:
            logger.warning("GROQ_API_KEY is not configured. Calls to GroqClient.complete will fail.")
            self.client = None
        else:
            self.client = Groq(api_key=self.api_key)

    def complete(self, messages: List[Dict[str, str]], model: Optional[str] = None) -> str:
        if not self.client:
            raise ValueError(
                "Groq API key is not configured. Please set GROQ_API_KEY in your environment or .env file."
            )
            
        model_to_use = model or self.default_model
        
        try:
            logger.info(f"Sending completion request to Groq using model: {model_to_use}")
            response = self.client.chat.completions.create(
                model=model_to_use,
                messages=messages,
                response_format={"type": "json_object"},
                temperature=0.3,
                timeout=30.0
            )
            return response.choices[0].message.content
        except (APIError, APIConnectionError, RateLimitError, APITimeoutError) as e:
            # If already using the fallback model, do not retry
            if model_to_use == self.fallback_model:
                logger.error(f"Groq API error on fallback model {model_to_use}: {str(e)}")
                raise e
            
            logger.warning(
                f"Groq API call failed with model {model_to_use}: {str(e)}. "
                f"Retrying with fallback model {self.fallback_model}..."
            )
            
            try:
                response = self.client.chat.completions.create(
                    model=self.fallback_model,
                    messages=messages,
                    response_format={"type": "json_object"},
                    temperature=0.3,
                    timeout=30.0
                )
                logger.info("Completion with fallback model succeeded.")
                return response.choices[0].message.content
            except Exception as fallback_err:
                logger.error(f"Fallback model {self.fallback_model} failed as well: {str(fallback_err)}")
                raise fallback_err
