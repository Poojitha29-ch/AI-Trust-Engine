# main.py - UPDATED WITH BETTER ERROR HANDLING
from flask import Flask, request, jsonify
from flask_cors import CORS
from trust_engine import TrustEngine
import google.generativeai as genai
import os
import traceback
from dotenv import load_dotenv

load_dotenv()
app = Flask(__name__)
# Fix CORS - allow all origins for development
CORS(app, resources={r"/*": {"origins": "*"}})

# Initialize Gemini
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    print("⚠️ CRITICAL: GEMINI_API_KEY not found in .env file!")
    print("Create a .env file with: GEMINI_API_KEY=your_key_here")
else:
    try:
        genai.configure(api_key=GEMINI_API_KEY)
        print("✅ Gemini API configured successfully")
    except Exception as e:
        print(f"❌ Gemini configuration failed: {e}")

# Initialize trust engine
trust_engine = TrustEngine()

def generate_answer(question):
    """Generate AI answer using Gemini with better prompting"""
    try:
        if not GEMINI_API_KEY:
            return "API Error: Please configure Gemini API key in .env file"
        
        # Better system prompt to ensure relevant answers
        prompt = f"""You are a helpful, accurate, and concise assistant. 
        Answer the following question directly and specifically.
        If you don't know the answer, say so honestly.
        
        Question: {question}
        
        Answer: """
        
        # Use a more reliable model configuration
        model = genai.GenerativeModel(
            model_name=model_name="gemini-1.5-flash-latest"


            generation_config={
                "temperature": 0.3,  # Lower temperature for more focused answers
                "top_p": 0.8,
                "top_k": 40,
                "max_output_tokens": 300,
            }
        )
        
        response = model.generate_content(prompt)
        
        if not response or not response.text:
            return "Error: No response from AI model"
        
        return response.text.strip()
        
    except Exception as e:
        error_msg = f"AI Generation Error: {str(e)}"
        print(error_msg)
        traceback.print_exc()
        return error_msg

@app.route('/ask', methods=['POST', 'OPTIONS'])
def ask():
    """Handle ask requests with better error handling"""
    if request.method == 'OPTIONS':
        # Handle preflight requests
        response = jsonify({})
        response.headers.add('Access-Control-Allow-Origin', '*')
        response.headers.add('Access-Control-Allow-Headers', 'Content-Type')
        response.headers.add('Access-Control-Allow-Methods', 'POST')
        return response
    
    try:
        data = request.get_json(silent=True) or {}
        question = data.get('question', '').strip()
        
        print(f"📥 Received question: {question[:50]}...")
        
        if not question:
            return jsonify({
                "error": "No question provided",
                "status": "error"
            }), 400
        
        # Generate answer
        answer = generate_answer(question)
        print(f"📤 Generated answer: {answer[:50]}...")
        
        # Evaluate trust
        try:
            confidence, reasons, risk_flags = trust_engine.evaluate_response(question, answer)
        except Exception as e:
            print(f"Trust evaluation error: {e}")
            confidence, reasons, risk_flags = 70, ["Trust evaluation skipped"], []
        
        # Get sources
        try:
            sources = trust_engine.get_sources(question, answer)
        except:
            sources = []
        
        response_data = {
            "question": question,
            "answer": answer,
            "confidence": confidence,
            "reasons": reasons,
            "risk_flags": risk_flags,
            "sources": sources,
            "status": "success"
        }
        
        print(f"✅ Response ready with confidence: {confidence}%")
        
        # Add CORS headers to response
        response = jsonify(response_data)
        response.headers.add('Access-Control-Allow-Origin', '*')
        return response
        
    except Exception as e:
        error_data = {
            "error": f"Server error: {str(e)}",
            "status": "error",
            "traceback": traceback.format_exc() if app.debug else None
        }
        print(f"❌ Server error: {e}")
        traceback.print_exc()
        return jsonify(error_data), 500

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "service": "Trust Engine API",
        "ai_provider": "Google Gemini",
        "gemini_configured": bool(GEMINI_API_KEY),
        "endpoint": "http://localhost:5000",
        "frontend_url": "http://localhost:8000 or file://"
    })

@app.route('/test', methods=['GET'])
def test():
    """Test endpoint to verify AI is working"""
    test_question = "What is the capital of France?"
    answer = generate_answer(test_question)
    
    return jsonify({
        "test_question": test_question,
        "test_answer": answer,
        "ai_working": "Paris" in answer if answer else False,
        "gemini_api_key_present": bool(GEMINI_API_KEY)
    })

@app.route('/')
def index():
    return jsonify({
        "message": "🚀 Trust Engine API is running!",
        "version": "1.0",
        "endpoints": {
            "POST /ask": "Ask a question",
            "GET /health": "Health check",
            "GET /test": "Test AI connection"
        },
        "instructions": {
            "frontend": "Make sure frontend connects to http://localhost:5000",
            "cors": "CORS is enabled for all origins"
        }
    })

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    print(f"🔌 Starting server on port {port}...")
    print(f"🌐 Frontend should connect to: http://localhost:{port}")
    print(f"📡 Test API at: http://localhost:{port}/health")
    app.run(host='0.0.0.0', port=port, debug=True)