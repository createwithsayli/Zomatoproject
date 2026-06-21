import re
from typing import List
from app.models.restaurant import Restaurant
from app.models.preferences import UserPreferences

def levenshtein_distance(s1: str, s2: str) -> int:
    if len(s1) < len(s2):
        return levenshtein_distance(s2, s1)
    if len(s2) == 0:
        return len(s1)
    
    previous_row = range(len(s2) + 1)
    for i, c1 in enumerate(s1):
        current_row = [i + 1]
        for j, c2 in enumerate(s2):
            insertions = previous_row[j + 1] + 1
            deletions = current_row[j] + 1
            substitutions = previous_row[j] + (c1 != c2)
            current_row.append(min(insertions, deletions, substitutions))
        previous_row = current_row
        
    return previous_row[-1]

def match_location(query: str, target: str) -> bool:
    q = query.strip().lower()
    t = target.strip().lower()
    
    # 1. City alias check (direct or typo-tolerant)
    if q in ("bangalore", "bengaluru") or levenshtein_distance(q, "bangalore") <= 2 or levenshtein_distance(q, "bengaluru") <= 2:
        return True
        
    # 2. Substring/Exact check
    if q in t or t in q:
        return True
        
    # 3. Token-based exact check
    q_tokens = [tok for tok in re.split(r'\W+', q) if tok]
    t_tokens = [tok for tok in re.split(r'\W+', t) if tok]
    
    for q_tok in q_tokens:
        if q_tok in ("bangalore", "bengaluru"):
            continue
        for t_tok in t_tokens:
            if q_tok == t_tok:
                return True
                
    # 4. Token-based typo tolerance check using Levenshtein Distance
    for q_tok in q_tokens:
        if q_tok in ("bangalore", "bengaluru"):
            continue
        q_len = len(q_tok)
        max_dist = 2 if q_len > 4 else 1
        for t_tok in t_tokens:
            if levenshtein_distance(q_tok, t_tok) <= max_dist:
                return True
                
    return False

class LocationFilter:
    def apply(self, restaurants: List[Restaurant], prefs: UserPreferences) -> List[Restaurant]:
        query = prefs.location
        if not query or not query.strip():
            return restaurants
        return [r for r in restaurants if match_location(query, r.location)]
