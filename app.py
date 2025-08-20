import os
import logging
from flask import Flask, render_template, request, jsonify, session
from openai import OpenAI

# Configure logging for debugging
logging.basicConfig(level=logging.DEBUG)

# Initialize Flask app
app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_SECRET", "dev-secret-key")

# Initialize OpenAI client
# The newest OpenAI model is "gpt-4o" which was released May 13, 2024.
# Do not change this unless explicitly requested by the user
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "your-openai-api-key")
openai_client = OpenAI(api_key=OPENAI_API_KEY)

# In-memory storage for conversation history (per session)
conversation_store = {}

@app.route('/')
def index():
    """Render the main chat interface"""
    # Initialize session conversation if not exists
    if 'session_id' not in session:
        import uuid
        session['session_id'] = str(uuid.uuid4())
    
    session_id = session['session_id']
    if session_id not in conversation_store:
        conversation_store[session_id] = []
    
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    """Handle chat messages and return AI responses"""
    try:
        data = request.get_json()
        user_message = data.get('message', '').strip()
        
        if not user_message:
            return jsonify({'error': 'Message cannot be empty'}), 400
        
        session_id = session.get('session_id')
        if not session_id:
            return jsonify({'error': 'Session not found'}), 400
        
        # Get conversation history for this session
        if session_id not in conversation_store:
            conversation_store[session_id] = []
        
        conversation_history = conversation_store[session_id]
        
        # Add user message to history
        conversation_history.append({
            'role': 'user',
            'content': user_message,
            'timestamp': __import__('datetime').datetime.now().isoformat()
        })
        
        # Prepare messages for OpenAI API (include conversation context)
        messages = [
            {
                "role": "system",
                "content": "You are a helpful and friendly AI assistant. You remember our conversation history and can refer to previous messages when relevant. Keep your responses concise but informative."
            }
        ]
        
        # Add conversation history (limit to last 20 messages to avoid token limits)
        for msg in conversation_history[-20:]:
            if msg['role'] == 'user':
                messages.append({
                    "role": "user",
                    "content": str(msg['content'])
                })
            elif msg['role'] == 'assistant':
                messages.append({
                    "role": "assistant", 
                    "content": str(msg['content'])
                })
        
        # Get AI response from OpenAI
        response = openai_client.chat.completions.create(
            model="gpt-4o",
            messages=messages,
            max_tokens=500,
            temperature=0.7
        )
        
        ai_response = response.choices[0].message.content
        
        # Add AI response to history
        conversation_history.append({
            'role': 'assistant',
            'content': ai_response,
            'timestamp': __import__('datetime').datetime.now().isoformat()
        })
        
        # Update conversation store
        conversation_store[session_id] = conversation_history
        
        return jsonify({
            'response': ai_response,
            'success': True
        })
        
    except Exception as e:
        app.logger.error(f"Error in chat endpoint: {str(e)}")
        return jsonify({
            'error': 'Sorry, I encountered an error processing your message. Please try again.',
            'success': False
        }), 500

@app.route('/history')
def get_history():
    """Get conversation history for the current session"""
    try:
        session_id = session.get('session_id')
        if not session_id or session_id not in conversation_store:
            return jsonify({'history': []})
        
        history = conversation_store[session_id]
        return jsonify({'history': history})
        
    except Exception as e:
        app.logger.error(f"Error getting history: {str(e)}")
        return jsonify({'error': 'Failed to retrieve conversation history'}), 500

@app.route('/clear', methods=['POST'])
def clear_history():
    """Clear conversation history for the current session"""
    try:
        session_id = session.get('session_id')
        if session_id and session_id in conversation_store:
            conversation_store[session_id] = []
        
        return jsonify({'success': True, 'message': 'Conversation history cleared'})
        
    except Exception as e:
        app.logger.error(f"Error clearing history: {str(e)}")
        return jsonify({'error': 'Failed to clear conversation history'}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
