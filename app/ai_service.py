import os
import json
from google.genai import Client
from google.genai import types
from dotenv import load_dotenv

load_dotenv()

# Read the API key from the environment variables
api_key = os.getenv("GEMINI_API_KEY")
client = Client(api_key=api_key) if api_key else None

def generate_quiz(content, num_questions, question_type="multiple_choice", difficulty="Medium"):
    if question_type == "short_answer":
        prompt = f"""
        Generate {num_questions} {difficulty} difficulty short answer questions based on the following content.
        Return ONLY a valid JSON object. Do not include any introductory text or markdown backticks.
        The answer should be a concise 1-4 word phrase.
        
        Format:
        {{
            "quiz": [
                {{
                    "question": "Question text",
                    "answer": "Correct Answer"
                }}
            ]
        }}

        Content:
        {content}
        """
    else:
        prompt = f"""
        Generate {num_questions} {difficulty} difficulty multiple choice questions based on the following content.
        Return ONLY a valid JSON object. Do not include any introductory text or markdown backticks.
        
        Format:
        {{
            "quiz": [
                {{
                    "question": "Question text",
                    "options": ["A", "B", "C", "D"],
                    "answer": "Correct Option"
                }}
            ]
        }}

        Content:
        {content}
        """

    if not client:
        return {"quiz": [], "error": "Gemini API key is missing. Please add GEMINI_API_KEY to your .env file."}

    try:
        # Upgraded to the new 2.5 flash model
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json"
            )
        )

        # Clean the response just in case the AI wraps it in backticks
        clean_text = response.text.strip()
        if clean_text.startswith("```"):
            clean_text = clean_text.split("```")[1]
            if clean_text.startswith("json"):
                clean_text = clean_text[4:]
        
        return json.loads(clean_text)

    except Exception as e:
        print(f"ERROR IN AI SERVICE: {e}")
        return {"quiz": [], "error": str(e)}