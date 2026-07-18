"""
Minimal Flask wrapper around your existing Gemini logic.

Your current app.py runs once, prints to the console, and exits — there's
nothing for a browser to talk to. This turns the same logic into a small
web server with one endpoint, POST /api/tailor, and serves the frontend
files next to it.

Install:
    pip install flask google-genai python-dotenv

Run:
    python server_example.py

Then open http://localhost:5000
"""

import os
from flask import Flask, request, jsonify, send_from_directory
from google import genai
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__, static_folder=".", static_url_path="")
client = genai.Client()

SYSTEM_INSTRUCTION = """
You are a strict and professional resume editor. Your job is to tailor the user's authentic experience
to match the provided Job Description.

RULES:
1. You are an EDITOR, not a generator. Do NOT invent or make up any new technical skills, certificates, or achievements.
2. Rewrite the existing bullet points to use strong action verbs and align them closely with keywords in the job description.
3. If the job description asks for a skill that the user completely lacks (e.g., automated testing/PyTest), DO NOT add it to the resume. Instead, list it at the very bottom under a clear section named "🚨 Missing Skills / Gaps to Address".
"""


@app.route("/")
def index():
    return send_from_directory(".", "index.html")


@app.route("/api/tailor", methods=["POST"])
def tailor():
    payload = request.get_json(silent=True) or {}
    resume = (payload.get("resume") or "").strip()
    job_description = (payload.get("job_description") or "").strip()

    if not resume or not job_description:
        return jsonify(error="Both 'resume' and 'job_description' are required."), 400

    full_prompt = f"""
{SYSTEM_INSTRUCTION}

---
USER RESUME EXPERIENCE:
{resume}

---
TARGET JOB DESCRIPTION:
{job_description}
"""

    try:
        response = client.models.generate_content(
            model="gemini-3.1-flash-lite",
            contents=full_prompt,
        )
        return jsonify(tailored_text=response.text)
    except Exception as exc:  # surface the real error to the frontend during dev
        return jsonify(error=str(exc)), 500


if __name__ == "__main__":
    app.run(debug=True, port=5001)
