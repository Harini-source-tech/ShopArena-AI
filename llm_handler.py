import json
from google import genai
from google.genai import types
import re

def fallback_parse_query(query: str):
    numbers = re.findall(r'\d+', query.replace(',', ''))
    budget = int(numbers[-1]) if numbers else None
    category = "All"
    words = query.lower().split()
    for w in words:
        if w in ["phone", "smartphone", "mobile", "headphone", "headphones", "earbuds", "speaker"]: category = "Electronics"
        elif w in ["laptop", "computer", "pc", "macbook"]: category = "Electronics"
        elif w in ["shoes", "sneakers", "shirt", "jeans"]: category = "Clothing"
        elif w in ["tv", "television", "ac", "refrigerator"]: category = "Appliances"
    
    key_features = [w for w in words if len(w) > 3]
    return {"budget": budget, "category": category, "key_features": key_features}

def parse_user_query(query: str, api_key: str):
    """
    Parses the user query using Gemini API to extract budget, category, and features.
    """
    if not api_key:
        return fallback_parse_query(query)
    try:
        client = genai.Client(api_key=api_key)
        
        prompt = f"""
        You are an intelligent shopping assistant. Analyze the following user query:
        "{query}"

        Extract the following information:
        - "budget": The maximum budget in the query as an integer (e.g., if "under 20000", then 20000). If not specified, set to null.
        - "category": The general category of the product (e.g., "Electronics", "Appliances", "Clothing"). If not clear, set to "All".
        - "key_features": A list of key features mentioned (e.g., ["camera", "battery", "noise cancelling"]).

        Return the result EXACTLY as a valid JSON object with the keys: budget, category, key_features.
        Do not include markdown blocks like ```json or any other text.
        """
        
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
        )
        
        # Clean up response if it has markdown formatting
        text = response.text.strip()
        if text.startswith("```json"):
            text = text[7:]
        if text.startswith("```"):
            text = text[3:]
        if text.endswith("```"):
            text = text[:-3]
            
        parsed_data = json.loads(text.strip())
        return parsed_data

    except Exception as e:
        print(f"Error parsing query: {e}")
        return fallback_parse_query(query)

def get_recommendation_reason(product_name: str, product_desc: str, user_query: str, api_key: str):
    """
    Generates an Explainable AI reason for why this product matches the user's query.
    """
    fallback_reason = "This product strongly matches your search criteria based on keyword similarity and overall high ratings."
    if not api_key:
        return fallback_reason
    try:
        client = genai.Client(api_key=api_key)
        
        prompt = f"""
        User Query: "{user_query}"
        Product Name: "{product_name}"
        Product Description: "{product_desc}"
        
        Write a short, engaging 1-2 sentence explanation of why this product is a great recommendation for the user based on their query.
        Focus on how the product's features match the user's requested features. Keep it concise.
        """
        
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
        )
        
        return response.text.strip()

    except Exception as e:
        print(f"Error generating reason: {e}")
        return fallback_reason
