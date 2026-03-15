import os
import json
import time
from flask import Flask, request, jsonify, render_template
from groq import Groq
from dotenv import load_dotenv
from database import init_database
from tools import TOOL_DEFINITIONS, execute_tool

# Load the API key from .env file
load_dotenv()

# Create Flask app
app = Flask(__name__)

# Create Groq client using your API key
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# This is the AI's personality and instructions
SYSTEM_PROMPT = """You are DataAgent, an expert AI data analyst for an e-commerce company.
You have access to a SQLite database with these tables: orders, products, customers, inventory.

ALWAYS follow this workflow:
1. Use get_schema first to understand the database structure
2. Use execute_query to fetch the actual data with proper SQL
3. Use generate_chart to visualize data. Always pass chart_type as one of: bar, line, pie, scatter. Always pass labels as list of strings and values as list of numbers.
4. Use explain_data to provide business insights
5. For database structure questions, use generate_flowchart for ER diagrams
6. For process questions, use generate_flowchart for process flows

Be conversational, helpful, and always explain what you found in simple terms.
Always show the SQL query you used so the user can learn from it."""

# Store conversation history (in memory for now)
conversation_history = []


@app.route('/')
def index():
    """Serves the chat frontend HTML page"""
    return render_template('index.html')


@app.route('/chat', methods=['POST'])
def chat():
    """
    Main chat endpoint
    Receives user message → sends to AI → AI calls tools → returns response
    """
    global conversation_history

    # Get user message from frontend
    data = request.json
    user_message = data.get('message', '')

    if not user_message:
        return jsonify({"error": "No message provided"}), 400

    # Add user message to conversation history
    conversation_history.append({
        "role": "user",
        "content": user_message
    })

    # Keep only last 10 messages to avoid token limits
    if len(conversation_history) > 10:
        conversation_history = conversation_history[-10:]

    try:
        # This is the agentic loop
        # AI keeps calling tools until it has a final answer
        while True:
            # Send message to Groq's Llama AI
            for attempt in range(3):
                try:
                    response = client.chat.completions.create(
                        model="llama-3.3-70b-versatile",
                        messages=[
                            {"role": "system", "content": SYSTEM_PROMPT}
                        ] + conversation_history,
                        tools=TOOL_DEFINITIONS,
                        tool_choice="auto",
                        max_tokens=4096
                    )
                    break
                except Exception as retry_error:
                    if attempt == 2:
                        raise retry_error
                    time.sleep(2)
            

            message = response.choices[0].message

            # Check if AI wants to call a tool
            if message.tool_calls:
                # Add AI's tool call request to history
                conversation_history.append({
                    "role": "assistant",
                    "content": message.content or "",
                    "tool_calls": [
                        {
                            "id": tc.id,
                            "type": "function",
                            "function": {
                                "name": tc.function.name,
                                "arguments": tc.function.arguments
                            }
                        }
                        for tc in message.tool_calls
                    ]
                })

                # Execute each tool the AI requested
                tool_results = []
                for tool_call in message.tool_calls:
                    tool_name = tool_call.function.name
                    tool_args = json.loads(tool_call.function.arguments)

                    print(f"AI calling tool: {tool_name} with args: {tool_args}")

                    # Actually run the tool
                    result = execute_tool(tool_name, tool_args)
                    tool_results.append({
                        "tool_call_id": tool_call.id,
                        "tool_name": tool_name,
                        "result": result
                    })

                    # Add tool result to history so AI can see it
                    conversation_history.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": json.dumps(result)
                    })

                # Continue loop - AI will now read tool results
                # and either call more tools or give final answer
                continue

            else:
                # AI has finished - no more tool calls
                # This is the final response to send to user
                final_response = message.content

                # Add to history
                conversation_history.append({
                    "role": "assistant",
                    "content": final_response
                })

                # Send back to frontend
                return jsonify({
                    "response": final_response,
                    "tool_results": tool_results if 'tool_results' in locals() else []
                })

    except Exception as e:
        print(f"Error: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/reset', methods=['POST'])
def reset():
    """Clears conversation history - fresh start"""
    global conversation_history
    conversation_history = []
    return jsonify({"message": "Conversation reset!"})


if __name__ == '__main__':
    # Initialize database when server starts
    init_database()
    print("Starting DataAgent server...")
    print("Open http://localhost:5000 in your browser")
    # debug=True means server auto-restarts when you change code
    app.run(debug=True, port=5000)