from flask import Flask, render_template, request, jsonify, session
import meeting_bot
import os
import secrets

app = Flask(__name__)
app.secret_key = secrets.token_hex(16)  # Secure secret key for sessions

@app.route('/')
def index():
    # Reset session on reload
    session.clear()
    session['state'] = meeting_bot.STATE_COLLECTING_NAME
    session['user_data'] = {}
    return render_template('index.html')

@app.route('/api/chat', methods=['POST'])
def chat():
    user_input = request.json.get('message', '')
    
    # Initialize session if needed
    if 'state' not in session:
        session['state'] = meeting_bot.STATE_COLLECTING_NAME
        session['user_data'] = {}
        
        # If it's the very first load, we might want to send the greeting.
        # But the frontend usually requests the initial greeting or we send it on first user interaction?
        # Better: The frontend can send an empty message or a specific "start" signal, 
        # OR we can just process the input normally.
        # Let's assume the user sends a message. 
        # Wait, for the VERY first message (Greeting), the bot usually speaks first.
        # Let's handle a special "init" signal.
    
    current_state = session['state']
    user_data = session['user_data']

    if user_input == "__INIT__":
        response = meeting_bot.get_initial_message()
        return jsonify({'response': response})

    # Process the message
    response_text, new_state, new_user_data = meeting_bot.process_message(current_state, user_data, user_input)

    # Update session
    session['state'] = new_state
    session['user_data'] = new_user_data

    return jsonify({'response': response_text})

if __name__ == '__main__':
    app.run(debug=True, port=5000)
