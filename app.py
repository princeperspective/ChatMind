import os
import logging
import uuid
from datetime import datetime
from flask import Flask, render_template, request, jsonify, session
from dotenv import load_dotenv
import google.generativeai as genai

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.DEBUG)

# Flask app setup
app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_SECRET", "dev-secret-key")

# Initialize Google API client
GOOGLE_API_KEY = os.environ.get("GOOGLE_API_KEY")
if not GOOGLE_API_KEY:
    raise ValueError("Missing GOOGLE_API_KEY in .env file!")

genai.configure(api_key=GOOGLE_API_KEY)

# Use Gemini model
model = genai.GenerativeModel("gemini-1.5-flash")

# In-memory conversation store
conversation_store = {}

@app.route('/')
def index():
    if 'session_id' not in session:
        session['session_id'] = str(uuid.uuid4())
    
    session_id = session['session_id']
    if session_id not in conversation_store:
        conversation_store[session_id] = []
    
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    try:
        data = request.get_json()
        user_message = data.get('message', '').strip()
        
        if not user_message:
            return jsonify({'error': 'Message cannot be empty'}), 400
        
        session_id = session.get('session_id')
        if not session_id:
            return jsonify({'error': 'Session not found'}), 400
        
        if session_id not in conversation_store:
            conversation_store[session_id] = []
        
        conversation_history = conversation_store[session_id]
        
        # Add user message
        conversation_history.append({
            'role': 'user',
            'content': user_message,
            'timestamp': datetime.now().isoformat()
        })
        
        # Prepare history as a single prompt for Gemini
        history_text = "You are a helpful and friendly AI assistant. and your name is ChatMind. \n\n"
        for msg in conversation_history[-20:]:
            role = "User" if msg['role'] == "user" else "Assistant"
            history_text += f"{role}: {msg['content']}\n"
        
        # Generate response from Gemini
        response = model.generate_content(history_text)
        ai_response = response.text.strip()
        
        # Save assistant response
        conversation_history.append({
            'role': 'assistant',
            'content': ai_response,
            'timestamp': datetime.now().isoformat()
        })
        
        return jsonify({'response': ai_response, 'success': True})
    
    except Exception as e:
        app.logger.error(f"Error in chat endpoint: {str(e)}")
        return jsonify({'error': 'Something went wrong.', 'success': False}), 500

@app.route('/history')
def get_history():
    try:
        session_id = session.get('session_id')
        if not session_id or session_id not in conversation_store:
            return jsonify({'history': []})
        return jsonify({'history': conversation_store[session_id]})
    except Exception as e:
        app.logger.error(f"Error getting history: {str(e)}")
        return jsonify({'error': 'Failed to retrieve history'}), 500

@app.route('/clear', methods=['POST'])
def clear_history():
    try:
        session_id = session.get('session_id')
        if session_id in conversation_store:
            conversation_store[session_id] = []
        return jsonify({'success': True, 'message': 'History cleared'})
    except Exception as e:
        app.logger.error(f"Error clearing history: {str(e)}")
        return jsonify({'error': 'Failed to clear history'}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
