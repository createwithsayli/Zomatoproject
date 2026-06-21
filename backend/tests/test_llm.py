import json
from unittest.mock import MagicMock, patch
import httpx

from groq import APIStatusError, APIConnectionError
from app.models.restaurant import Restaurant
from app.models.preferences import UserPreferences
from app.models.recommendation import RecommendationResponse, Recommendation
from app.llm.prompt_builder import PromptBuilder
from app.llm.response_parser import ResponseParser
from app.llm.guard import HallucinationGuard
from app.llm.groq_client import GroqClient

# Fixtures
fixture_candidates = [
    Restaurant(name="Rest A", location="Indiranagar", cuisine=["Italian"], rating=4.5, cost_for_two=400),
    Restaurant(name="Rest B", location="Indiranagar", cuisine=["North Indian"], rating=4.2, cost_for_two=800),
    Restaurant(name="Rest C", location="JP Nagar", cuisine=["Chinese"], rating=4.1, cost_for_two=1200),
]

fixture_preferences = UserPreferences(
    location="Indiranagar",
    budget="medium",
    cuisine="Italian",
    min_rating=4.0,
    additional=["family-friendly"]
)

# -----------------
# PromptBuilder Tests
# -----------------
def test_prompt_builder_structure():
    messages = PromptBuilder.build_prompts(
        preferences=fixture_preferences,
        candidates=fixture_candidates,
        limit=2,
        max_recommendations=3
    )
    
    assert len(messages) == 2
    assert messages[0]["role"] == "system"
    assert messages[1]["role"] == "user"
    
    # Check that system prompt specifies max_recommendations (3)
    assert "3" in messages[0]["content"]
    
    # Check user prompt contents
    user_content = messages[1]["content"]
    assert "Indiranagar" in user_content
    assert "medium" in user_content
    assert "Italian" in user_content
    assert "family-friendly" in user_content
    
    # Check that candidate count was capped by the limit (2 instead of 3 candidates)
    assert "Rest A" in user_content
    assert "Rest B" in user_content
    assert "Rest C" not in user_content


# -----------------
# ResponseParser Tests
# -----------------
def test_response_parser_valid():
    valid_json = """
    {
        "summary": "These are some great spots.",
        "recommendations": [
            {
                "restaurant_name": "Rest A",
                "cuisine": ["Italian"],
                "rating": 4.5,
                "estimated_cost": "₹400 for two",
                "explanation": "Great food and service.",
                "rank": 1
            }
        ]
    }
    """
    resp = ResponseParser.parse_response(valid_json)
    assert isinstance(resp, RecommendationResponse)
    assert resp.summary == "These are some great spots."
    assert len(resp.recommendations) == 1
    assert resp.recommendations[0].restaurant_name == "Rest A"
    assert resp.recommendations[0].rank == 1

def test_response_parser_markdown_cleaning():
    markdown_json = """```json
    {
        "summary": "Markdown wrapped.",
        "recommendations": [
            {
                "restaurant_name": "Rest B",
                "cuisine": ["North Indian"],
                "rating": 4.2,
                "estimated_cost": "₹800 for two",
                "explanation": "Nice place.",
                "rank": 1
            }
        ]
    }
    ```"""
    resp = ResponseParser.parse_response(markdown_json)
    assert resp.summary == "Markdown wrapped."
    assert resp.recommendations[0].restaurant_name == "Rest B"

def test_response_parser_invalid_json():
    invalid_json = "{ malformed json }"
    try:
        ResponseParser.parse_response(invalid_json)
    except ValueError as e:
        assert "not valid JSON" in str(e)
    else:
        raise AssertionError("Expected ValueError for invalid JSON")

def test_response_parser_schema_mismatch():
    mismatch_json = """
    {
        "summary": "Missing recommendations entirely"
    }
    """
    try:
        ResponseParser.parse_response(mismatch_json)
    except ValueError as e:
        assert "schema validation failed" in str(e) or "validation failed" in str(e)
    else:
        raise AssertionError("Expected ValueError for schema validation failure")


# -----------------
# HallucinationGuard Tests
# -----------------
def test_hallucination_guard():
    # Response contains one valid restaurant, one case-insensitive match, and one hallucinated
    raw_response = RecommendationResponse(
        summary="A mix of real and fake spots",
        recommendations=[
            Recommendation(
                restaurant_name="Rest A",
                cuisine=["Italian"],
                rating=4.5,
                estimated_cost="₹400 for two",
                explanation="Authentic pasta",
                rank=1
            ),
            Recommendation(
                restaurant_name="rest b",
                cuisine=["North Indian"],
                rating=4.2,
                estimated_cost="₹800 for two",
                explanation="Great curry",
                rank=2
            ),
            Recommendation(
                restaurant_name="Rest Hallucinated",
                cuisine=["Chinese"],
                rating=4.0,
                estimated_cost="₹1000 for two",
                explanation="Does not exist",
                rank=3
            )
        ],
        meta={}
    )
    
    protected_response = HallucinationGuard.protect(raw_response, fixture_candidates)
    
    # Rest Hallucinated should be dropped, rest b should be standardized to Rest B
    assert len(protected_response.recommendations) == 2
    assert protected_response.recommendations[0].restaurant_name == "Rest A"
    assert protected_response.recommendations[0].rank == 1
    
    assert protected_response.recommendations[1].restaurant_name == "Rest B"
    assert protected_response.recommendations[1].rank == 2


# -----------------
# GroqClient Tests
# -----------------
@patch("app.llm.groq_client.Groq")
def test_groq_client_init_and_missing_key(mock_groq_class):
    with patch("app.llm.groq_client.get_settings") as mock_settings:
        mock_settings.return_value.groq_api_key = ""
        client = GroqClient(api_key="")
        assert client.client is None
        
        try:
            client.complete([])
        except ValueError as e:
            assert "API key is not configured" in str(e)
        else:
            raise AssertionError("Expected ValueError when API key is missing")

@patch("app.llm.groq_client.Groq")
def test_groq_client_successful_complete(mock_groq_class):
    mock_instance = MagicMock()
    mock_groq_class.return_value = mock_instance
    
    mock_choice = MagicMock()
    mock_choice.message.content = '{"status": "success"}'
    mock_instance.chat.completions.create.return_value.choices = [mock_choice]
    
    client = GroqClient(api_key="test_key", default_model="llama-3.3-70b-versatile")
    res = client.complete([{"role": "user", "content": "hi"}])
    
    assert res == '{"status": "success"}'
    
    mock_instance.chat.completions.create.assert_called_once_with(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": "hi"}],
        response_format={"type": "json_object"},
        temperature=0.3,
        timeout=30.0
    )

@patch("app.llm.groq_client.Groq")
def test_groq_client_fallback_retry(mock_groq_class):
    mock_instance = MagicMock()
    mock_groq_class.return_value = mock_instance
    
    req = httpx.Request("POST", "https://api.groq.com")
    error_instance = APIConnectionError(request=req)
    
    mock_choice = MagicMock()
    mock_choice.message.content = '{"status": "fallback_success"}'
    
    mock_instance.chat.completions.create.side_effect = [
        error_instance,
        MagicMock(choices=[mock_choice])
    ]
    
    client = GroqClient(
        api_key="test_key",
        default_model="llama-3.3-70b-versatile",
        fallback_model="llama-3.1-8b-instant"
    )
    
    res = client.complete([{"role": "user", "content": "hi"}])
    assert res == '{"status": "fallback_success"}'
    
    assert mock_instance.chat.completions.create.call_count == 2
    
    calls = mock_instance.chat.completions.create.call_args_list
    assert calls[0][1]["model"] == "llama-3.3-70b-versatile"
    assert calls[1][1]["model"] == "llama-3.1-8b-instant"

@patch("app.llm.groq_client.Groq")
def test_groq_client_double_failure(mock_groq_class):
    mock_instance = MagicMock()
    mock_groq_class.return_value = mock_instance
    
    req = httpx.Request("POST", "https://api.groq.com")
    error_instance = APIConnectionError(request=req)
    
    mock_instance.chat.completions.create.side_effect = [
        error_instance,
        error_instance
    ]
    
    client = GroqClient(
        api_key="test_key",
        default_model="llama-3.3-70b-versatile",
        fallback_model="llama-3.1-8b-instant"
    )
    
    try:
        client.complete([{"role": "user", "content": "hi"}])
    except APIConnectionError:
        pass
    else:
        raise AssertionError("Expected APIConnectionError to propagate")
        
    assert mock_instance.chat.completions.create.call_count == 2


if __name__ == "__main__":
    print("Running LLM Integration unit tests...")
    
    test_prompt_builder_structure()
    test_response_parser_valid()
    test_response_parser_markdown_cleaning()
    test_response_parser_invalid_json()
    test_response_parser_schema_mismatch()
    test_hallucination_guard()
    test_groq_client_init_and_missing_key()
    test_groq_client_successful_complete()
    test_groq_client_fallback_retry()
    test_groq_client_double_failure()
    
    print("All LLM unit tests passed successfully!")
