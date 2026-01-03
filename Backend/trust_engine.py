import google.generativeai as genai
import os
from dotenv import load_dotenv
import re

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise ValueError("GEMINI_API_KEY environment variable is not set. Please create a .env file with your API key.")
genai.configure(api_key=api_key)
MODEL_GENERATE = "gemini-1.5-flash-latest"
MODEL_TRUST = "gemini-1.5-flash-latest"

def generate_answer(question):
    """
    Generate an answer to the question usgit ing Gemini AI.
    """
    try:
        model = genai.GenerativeModel(MODEL_GENERATE)
        
        # Create a clear prompt for Gemini
        prompt = f"""Answer the following question concisely and factually. Provide a direct, informative response.

Question: {question}

Answer:"""
        
        response = model.generate_content(prompt)
        
        # Extract text from response - handle different response structures
        if hasattr(response, 'text') and response.text:
            answer_text = response.text.strip()
            if answer_text:
                return answer_text
        
        # Try alternative ways to extract the response
        if hasattr(response, 'candidates') and response.candidates:
            candidate = response.candidates[0]
            if hasattr(candidate, 'content') and hasattr(candidate.content, 'parts'):
                for part in candidate.content.parts:
                    if hasattr(part, 'text') and part.text:
                        answer_text = part.text.strip()
                        if answer_text:
                            return answer_text
        
        return "No response generated from Gemini. Please try again."
        
    except Exception as e:
        error_message = str(e)
        # Return a more informative error message
        return f"Error generating answer: {error_message}. Please check your API key and connection."

def evaluate_trust(question, answer):
    """
    Use Gemini to evaluate the accuracy and trustworthiness of the AI-generated answer.
    """
    import json
    
    prompt = f"""You are an expert fact-checker and accuracy evaluator. Analyze the following question and answer pair to determine the trustworthiness and accuracy of the answer.

Question: {question}

Answer to evaluate: {answer}

Evaluate the answer based on:
1. FACTUAL ACCURACY: Is the information correct and verifiable? Are there any factual errors?
2. CERTAINTY LEVEL: Does the answer express appropriate confidence? (Overconfidence or excessive hedging both reduce trust)
3. COMPLETENESS: Does the answer fully address the question, or is it incomplete?
4. HALLUCINATION RISK: Are there any made-up facts, false claims, or information that cannot be verified?
5. CLARITY: Is the answer clear and unambiguous, or is it vague and confusing?
6. RELEVANCE: Does the answer directly address the question asked?

Provide your evaluation in the following JSON format (respond with ONLY valid JSON, no additional text):
{{
    "confidence": <integer 0-100>,
    "risk": "<low|medium|high>",
    "explanation": "<brief explanation of your assessment>",
    "flags": [<array of specific issues found, or empty array if none>],
    "accuracy_score": <integer 0-100 representing factual accuracy>,
    "completeness_score": <integer 0-100 representing how complete the answer is>
}}

Guidelines:
- confidence: Overall trust score (0-100). Higher = more trustworthy
- risk: "low" (80-100), "medium" (50-79), or "high" (0-49) based on confidence
- explanation: 1-2 sentences explaining your assessment
- flags: List specific issues like ["potential hallucination", "incomplete answer", "uncertain language", "factual error"] or [] if none
- accuracy_score: How factually accurate the answer is (0-100)
- completeness_score: How completely the question is answered (0-100)

Respond with ONLY the JSON object, no markdown formatting, no code blocks, just the raw JSON."""

    try:
        model = genai.GenerativeModel(MODEL_TRUST)
        response = model.generate_content(prompt)
        text = response.text.strip() if response.text else ""
        
        # Clean up the response - remove markdown code blocks if present
        text = re.sub(r'```json\s*', '', text)
        text = re.sub(r'```\s*', '', text)
        text = text.strip()
        
        # Try to find and parse JSON
        json_match = re.search(r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}', text, re.DOTALL)
        if json_match:
            try:
                result = json.loads(json_match.group())
                # Validate and ensure all required fields exist
                if isinstance(result, dict):
                    # Ensure required fields with defaults
                    result.setdefault('confidence', 50)
                    result.setdefault('risk', 'medium')
                    result.setdefault('explanation', 'Evaluation completed by Gemini AI')
                    result.setdefault('flags', [])
                    result.setdefault('accuracy_score', result.get('confidence', 50))
                    result.setdefault('completeness_score', 50)
                    
                    # Ensure confidence is within valid range
                    result['confidence'] = max(0, min(100, int(result.get('confidence', 50))))
                    result['accuracy_score'] = max(0, min(100, int(result.get('accuracy_score', 50))))
                    result['completeness_score'] = max(0, min(100, int(result.get('completeness_score', 50))))
                    
                    # Ensure risk is valid
                    if result.get('risk') not in ['low', 'medium', 'high']:
                        conf = result['confidence']
                        result['risk'] = 'low' if conf >= 80 else 'medium' if conf >= 50 else 'high'
                    
                    return result
            except json.JSONDecodeError as e:
                # If JSON parsing fails, try to extract key information and retry with Gemini
                pass
        
        # If we couldn't parse JSON, make one more attempt with a simpler prompt
        retry_prompt = f"""The previous response was not in valid JSON format. Please evaluate this answer for accuracy:

Question: {question}
Answer: {answer}

Respond with ONLY this JSON format (no other text):
{{"confidence": 75, "risk": "medium", "explanation": "Your assessment", "flags": [], "accuracy_score": 75, "completeness_score": 75}}"""
        
        try:
            retry_response = model.generate_content(retry_prompt)
            retry_text = retry_response.text.strip() if retry_response.text else ""
            retry_text = re.sub(r'```json\s*', '', retry_text)
            retry_text = re.sub(r'```\s*', '', retry_text)
            retry_text = retry_text.strip()
            
            json_match = re.search(r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}', retry_text, re.DOTALL)
            if json_match:
                result = json.loads(json_match.group())
                if isinstance(result, dict):
                    result.setdefault('confidence', 50)
                    result.setdefault('risk', 'medium')
                    result.setdefault('explanation', 'Evaluation completed by Gemini AI')
                    result.setdefault('flags', [])
                    result.setdefault('accuracy_score', result.get('confidence', 50))
                    result.setdefault('completeness_score', 50)
                    result['confidence'] = max(0, min(100, int(result.get('confidence', 50))))
                    result['accuracy_score'] = max(0, min(100, int(result.get('accuracy_score', 50))))
                    result['completeness_score'] = max(0, min(100, int(result.get('completeness_score', 50))))
                    if result.get('risk') not in ['low', 'medium', 'high']:
                        conf = result['confidence']
                        result['risk'] = 'low' if conf >= 80 else 'medium' if conf >= 50 else 'high'
                    return result
        except:
            pass
            
    except Exception as e:
        # Log error but continue to fallback
        error_msg = str(e)
    
    # Last resort fallback - only if Gemini completely fails
    return {
        "confidence": 50,
        "risk": "medium",
        "explanation": "Unable to get Gemini evaluation. Please check API connection.",
        "flags": ["evaluation_error"],
        "accuracy_score": 50,
        "completeness_score": 50
    }
