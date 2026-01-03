from flask import Flask, request, jsonify
from flask_cors import CORS
import os
from dotenv import load_dotenv
from trust_engine import generate_answer, evaluate_trust

load_dotenv()
app = Flask(__name__)
CORS(app)

@app.route('/ask', methods=['POST'])
def ask():
    data = request.json
    question = data.get('question', '').strip()
    if not question:
        return jsonify({"error": "No question provided"}), 400
    
    answer = generate_answer(question)
    trust = evaluate_trust(question, answer)
    
    return jsonify({
        "answer": answer,
        "trust": trust
    })

@app.route('/')
def index():
    return "Trust Engine API running! Use /ask endpoint."

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)
