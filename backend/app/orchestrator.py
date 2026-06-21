import logging
from typing import List, Optional

from app.models.preferences import UserPreferences
from app.models.recommendation import Recommendation, RecommendationResponse
from app.models.restaurant import Restaurant
from app.data.repository import get_repository
from app.filters.pipeline import run_pipeline_with_relaxation
from app.llm.groq_client import GroqClient
from app.llm.prompt_builder import PromptBuilder
from app.llm.response_parser import ResponseParser
from app.llm.guard import HallucinationGuard

logger = logging.getLogger(__name__)

class RecommendationOrchestrator:
    def __init__(self):
        self.repo = get_repository()
        self.llm_client = GroqClient()

    def get_recommendations(self, prefs: UserPreferences) -> RecommendationResponse:
        logger.info(f"Starting recommendation workflow for prefs: {prefs.model_dump()}")
        
        # 1. Filter Pipeline
        candidates, meta = run_pipeline_with_relaxation(prefs, self.repo)
        
        # 2. Check empty
        if not candidates:
            return RecommendationResponse(
                summary="We couldn't find any restaurants exactly matching those criteria. Try relaxing your budget or minimum rating.",
                recommendations=[],
                meta=meta
            )
            
        # Add candidate count to meta
        meta["candidates_considered"] = len(candidates)
        
        # 3. Build Prompts
        messages = PromptBuilder.build_prompts(prefs, candidates, limit=25, max_recommendations=5)
        
        # 4. LLM Completion
        try:
            raw_response = self.llm_client.complete(messages)
            
            # 5. Parse
            response = ResponseParser.parse_response(raw_response)
            
            # 6. Anti-Hallucination Guard
            response = HallucinationGuard.protect(response, candidates)
            
            # Ensure meta is passed along
            response.meta.update(meta)
            response.meta["fallback"] = False
            return response
            
        except Exception as e:
            logger.error(f"LLM integration failed: {str(e)}. Triggering fallback logic.")
            return self._build_fallback_response(candidates, prefs, meta)
            
    def _build_fallback_response(
        self, 
        candidates: List[Restaurant], 
        prefs: UserPreferences,
        meta: dict
    ) -> RecommendationResponse:
        """
        Rule-based fallback if Groq API fails. 
        Returns top 5 by rating with template explanations.
        """
        # Sort candidates by rating descending
        sorted_candidates = sorted(candidates, key=lambda x: x.rating, reverse=True)
        top_k = sorted_candidates[:5]
        
        recs = []
        for i, c in enumerate(top_k, start=1):
            cost_str = f"₹{c.cost_for_two} for two" if c.cost_for_two else "Not available"
            recs.append(
                Recommendation(
                    restaurant_name=c.name,
                    cuisine=c.cuisine,
                    rating=c.rating,
                    estimated_cost=cost_str,
                    explanation=f"A highly-rated {', '.join(c.cuisine) if c.cuisine else 'place'} matching your preferences in {c.location}.",
                    rank=i
                )
            )
            
        summary = "Here are our top recommended restaurants based on your preferences."
        meta["fallback"] = True
        
        return RecommendationResponse(
            summary=summary,
            recommendations=recs,
            meta=meta
        )

# Singleton helper
_orchestrator: Optional[RecommendationOrchestrator] = None

def get_orchestrator() -> RecommendationOrchestrator:
    global _orchestrator
    if _orchestrator is None:
        _orchestrator = RecommendationOrchestrator()
    return _orchestrator
