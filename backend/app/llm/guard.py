import logging
from typing import List
from app.models.restaurant import Restaurant
from app.models.recommendation import RecommendationResponse

logger = logging.getLogger(__name__)

class HallucinationGuard:
    @staticmethod
    def protect(
        response: RecommendationResponse,
        candidates: List[Restaurant]
    ) -> RecommendationResponse:
        """
        Cross-checks every recommended restaurant name against candidate list.
        Removes any recommendations that do not match any candidate restaurant (case-insensitive).
        Re-ranks remaining recommendations to be contiguous starting at 1.
        """
        candidate_names_map = {c.name.strip().lower(): c for c in candidates}
        
        valid_recommendations = []
        dropped_count = 0
        
        for rec in response.recommendations:
            rec_name_cleaned = rec.restaurant_name.strip().lower()
            if rec_name_cleaned in candidate_names_map:
                # Standardize the name to the exact casing from the candidate list
                matched_candidate = candidate_names_map[rec_name_cleaned]
                rec.restaurant_name = matched_candidate.name
                valid_recommendations.append(rec)
            else:
                logger.warning(
                    f"Hallucination Guard: Dropped restaurant '{rec.restaurant_name}' "
                    f"because it was not present in the candidate set."
                )
                dropped_count += 1
                
        # Re-rank remaining recommendations to be contiguous
        for i, rec in enumerate(valid_recommendations, start=1):
            rec.rank = i
            
        response.recommendations = valid_recommendations
        
        if dropped_count > 0:
            logger.info(
                f"Hallucination Guard: Kept {len(valid_recommendations)} valid "
                f"restaurants, dropped {dropped_count} hallucinated entries."
            )
            
        return response
