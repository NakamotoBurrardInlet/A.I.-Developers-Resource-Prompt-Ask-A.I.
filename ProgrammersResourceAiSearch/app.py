import os
import google.generativeai as genai # type: ignore
import markdown # type: ignore
from flask import Flask, render_template, request, abort # type: ignore
from dotenv import load_dotenv # type: ignore

# Load environment variables from .env file
load_dotenv()

app = Flask(__name__)

# --- Gemini API Configuration ---
try:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY not found in environment variables.")
    genai.configure(api_key=api_key)
    # Using a fast and capable model
    model = genai.GenerativeModel('gemini-1.5-flash')
except Exception as e:
    # Handle initialization errors gracefully
    print(f"Error initializing Gemini API: {e}")
    model = None

# --- Prompt Engineering: Mapping actions to instructions for the AI ---
PROMPT_TEMPLATES = {
    "search_term": "Act as a programming thesaurus and dictionary. Explain the following term in detail, providing context, use cases, and a simple analogy: ",
    "explain_error": "Act as an expert software engineer. Analyze the following error message, explain what it means in simple terms, list the most common causes, and suggest how to debug it: ",
    "fix_code": "Act as a senior software developer. Analyze the following code, identify any bugs or inefficiencies, and provide a corrected and improved version. Explain your changes clearly. Here is the code: ",
    "fetch_resources": "Act as a helpful programming assistant. Provide a curated list of high-quality online resources (tutorials, documentation, articles, videos) for learning about the following topic: ",
    "browse_online": "Please provide a comprehensive summary and key takeaways from the latest online information and discussions regarding the following programming topic: ",
    "find_help": "Act as a developer community guide. Based on the following question or problem, suggest the best online communities (e.g., specific Stack Overflow tags, subreddits, Discord servers) to find help: ",
    "create_code": "Act as a proficient code generator. Write a well-documented, functional code snippet in a suitable language to accomplish the following task: ",
    "give_idea": "Act as a creative tech visionary. Brainstorm and describe a unique and interesting programming project idea based on the following theme or technology: ",
    "code_snippets": "Act as a code library. Provide a useful and practical code snippet related to the following topic or task. Include comments to explain how it works: ",
    "learn_to_code": "Act as a programming mentor. Create a mini-lesson plan for a beginner to start learning the following programming language or concept. Include key topics and suggested first steps: ",
    "online_lessons": "Act as an educational guide. Recommend a few of the best online courses or platforms (like Coursera, Udemy, freeCodeCamp) to learn about the following subject, and explain why each is a good choice: "
}

@app.route('/')
def index():
    """Renders the main page with the user interface."""
    # Pass the keys of the prompt templates to the template
    actions = {key: ' '.join(key.split('_')).title() for key in PROMPT_TEMPLATES.keys()}
    return render_template('index.html', actions=actions)

@app.route('/process', methods=['POST'])
def process():
    """Processes the user's request and gets a response from Gemini."""
    if not model:
        # If the model failed to initialize, show an error page
        abort(500, description="The AI model could not be initialized. Please check the API key and server logs.")
        
    user_input = request.form.get('user_input', '').strip()
    action = request.form.get('action', '')

    if not user_input or not action:
        return "Error: Input and action are required.", 400

    # Get the prompt template from our dictionary
    prompt_template = PROMPT_TEMPLATES.get(action)
    if not prompt_template:
        return "Error: Invalid action selected.", 400

    # Construct the final prompt
    full_prompt = f"{prompt_template}\n\n---\n\n{user_input}"

    try:
        # Generate content using the Gemini API
        response = model.generate_content(full_prompt)
        
        # Convert the Markdown response to HTML for safe rendering
        # Using extensions for better code block and table rendering
        html_response = markdown.markdown(response.text, extensions=['fenced_code', 'tables'])
        
    except Exception as e:
        print(f"An error occurred during Gemini API call: {e}")
        html_response = f"<p>Sorry, an error occurred while processing your request: {e}</p>"

    # Render the result page with the generated response
    action_title = ' '.join(action.split('_')).title()
    return render_template('result.html', user_input=user_input, action=action_title, response=html_response)

# Custom error handler for 500 Internal Server Error
@app.errorhandler(500)
def internal_server_error(e):
    return render_template('error.html', error_message=e.description), 500


if __name__ == '__main__':
    app.run(debug=True, port=40911)