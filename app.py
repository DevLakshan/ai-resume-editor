import os
from google import genai
from dotenv import load_dotenv


load_dotenv()


client = genai.Client()


sample_resume = """
- Developed a student management system using Java and MySQL.
- Handled basic bug fixing and UI adjustments.
- Familiar with Python basics and HTML/CSS.
"""

sample_job_description = """
Looking for a Junior Software Engineer. Must have experience with Python, 
relational databases (SQL), and automated testing frameworks like PyTest. 
Good communication skills are required.
"""


system_instruction = """
You are a strict and professional resume editor. Your job is to tailor the user's authentic experience 
to match the provided Job Description.

RULES:
1. You are an EDITOR, not a generator. Do NOT invent or make up any new technical skills, certificates, or achievements.
2. Rewrite the existing bullet points to use strong action verbs and align them closely with keywords in the job description.
3. If the job description asks for a skill that the user completely lacks (e.g., automated testing/PyTest), DO NOT add it to the resume. Instead, list it at the very bottom under a clear section named "🚨 Missing Skills / Gaps to Address".
"""

full_prompt = f"""
{system_instruction}

---
USER RESUME EXPERIENCE:
{sample_resume}

---
TARGET JOB DESCRIPTION:
{sample_job_description}
"""

print("Processing your resume with Gemini... Please wait...\n")

try:
    
    response = client.models.generate_content(
        model='gemini-3.1-flash-lite',
        contents=full_prompt
    )
    print("====== TAILORED RESUME OUTPUT ======")
    print(response.text)
except Exception as e:
    print(f"Some Error in here: {e}")