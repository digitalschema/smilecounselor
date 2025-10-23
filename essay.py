import os
from flask import Flask, request, jsonify
import openai

app = Flask(__name__)

# Set up OpenAI API
openai.api_key = os.getenv("OPENAI_API_KEY")

# Load descriptions and samples from "essay.txt" and "sample.txt"
try:
    with open("essay.txt", "r") as essay_file:
        leadership_description = essay_file.read()
except FileNotFoundError:
    leadership_description = "No description of leadership potential available."

try:
    with open("sample.txt", "r") as sample_file:
        sample_essay = sample_file.read()
except FileNotFoundError:
    sample_essay = "No sample essay available."

def generate_college_essay(user_profile):
    name = user_profile.get('name', 'Student')
    location = user_profile.get('location', 'Unknown Location')
    education_experience = user_profile.get('education_experience', 'Not specified')
    subjects = ', '.join(user_profile.get('school_subjects', ['Not specified']))
    books = ', '.join(user_profile.get('book_titles', ['Not specified']))
    hobbies = user_profile.get('hobbies', 'No hobbies specified')
    digital_skills = user_profile.get('digital_skills', 'No digital skills specified')
    interests = user_profile.get('interest_in', 'No interests specified')

    # Construct the prompt with essay description and sample included
    prompt = f"""
    Use the following student profile, leadership description, and sample essay to create a compelling, unique college essay:
    
    **Leadership Description:**
    {leadership_description}

    **Sample Essay Excerpt for Style Reference:**
    {sample_essay[:500]}... (truncated for brevity)

    Now, write a unique, first-person essay for the student. Start with an engaging hook that differs from previous essays to make each one distinctive and attention-grabbing. 

    **Student Profile:**
    - Name: {name}
    - Location: {location}
    - Education Experience: {education_experience}
    - Subjects: {subjects}
    - Books: {books}
    - Hobbies: {hobbies}
    - Digital Skills: {digital_skills}
    - Interests: {interests}

    **Guidelines for the Essay:**
    - Reflect on the student's interests and background in a way that aligns with the themes of global leadership and self-discovery.
    - Aim for a word count of at least 600 words.
    - Use a first-person perspective, focusing on the student’s personal growth, aspirations, and the unique experiences that have shaped their global outlook.
    - Open with a varied, creative hook for each version to ensure originality in every essay.
    """

    try:
        response = openai.ChatCompletion.create(
            model="gpt-4",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=1500,
            temperature=0.85  # Set higher to encourage more creative openings
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        raise Exception(f"Error generating essay: {str(e)}")

@app.route('/essay', methods=['POST'])
def essay_endpoint():
    user_profile = request.get_json()  # Fetch user profile from JSON payload

    try:
        essay_content = generate_college_essay(user_profile)
        return jsonify({"essay": essay_content})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(port=5001, debug=True)

