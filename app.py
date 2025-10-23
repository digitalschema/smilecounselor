import os
import re
import sqlite3
from flask import Flask, request, jsonify, render_template
import openai
from datetime import datetime
from essay import generate_college_essay

openai.api_key = os.getenv("OPENAI_API_KEY")
app = Flask(__name__)

# Function to save the profile and recommendations to the database

def save_profile_to_db(profile_data, ip_address):
    conn = sqlite3.connect('smile_mentor.db')
    cursor = conn.cursor()
    # Compute the current timestamp in ISO format (e.g. "2025-04-15 07:23:59")
    current_time = datetime.now().isoformat(' ')
    cursor.execute('''INSERT INTO profiles (
                         name, location, education_experience, language,
                         school_subjects, book_titles, hobbies, digital_skills,
                         last_writing, interest_in, detailed_comments,
                         book_recommendations, research_questions, places_to_visit,
                         entrepreneurship_opportunities, essay, ip_address, created_at
                     ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                   (
                        profile_data['name'],
                        profile_data['location'],
                        profile_data['education_experience'],
                        profile_data['language'],
                        ', '.join(profile_data['school_subjects']),
                        ', '.join(profile_data['book_titles']),
                        profile_data['hobbies'],
                        profile_data['digital_skills'],
                        profile_data['last_writing'],
                        profile_data['interest_in'],
                        profile_data['detailed_comments'],
                        profile_data['book_recommendations'],
                        profile_data['research_questions'],
                        profile_data['places_to_visit'],
                        profile_data['entrepreneurship_opportunities'],
                        profile_data['essay'],
                        ip_address,
                        current_time
                   ))
    conn.commit()
    conn.close()


# Helper function to construct the prompt
def construct_prompt(profile):
    return f"""
    Based on this student profile, provide feedback in English for {profile['name']}.

    Student Profile:
    - Name: {profile['name']}
    - Location: {profile['location']}
    - Grade Level: {profile['education_experience']}
    - Subjects: {', '.join(profile['school_subjects'])}
    - Books: {', '.join(profile['book_titles'])}
    - Hobbies: {profile['hobbies']}
    - Skills: {profile['digital_skills']}
    - Writing Topic: {profile['last_writing']}
    - Interests: {profile['interest_in']}
    
    Provide each section in this format:
    **Detailed Comments**: Provide detailed comments on {profile['name']}'s current skills, interests, and areas for growth.
    **Book Recommendations**: Recommend five books relevant to {profile['name']}'s interests and {profile['book_titles']}.
    **Research Questions**: List five complex and AI-integrating research questions based on {profile['name']}'s interests.
    **Places to Visit**: Recommend five places that closely align with {profile['location']} and {profile['name']}'s interests, engaging them in local community-driven activities.
    **Entrepreneurship Opportunities**: Suggest five innovative entrepreneurial ideas integrating AI and {profile['name']}'s skills.
    """

# Helper function to get recommendations
def get_recommendations(prompt):
    try:
        response = openai.ChatCompletion.create(
            model="gpt-4",
            messages=[{"role": "user", "content": prompt}],
            request_timeout=180
        )
        result = response.choices[0].message.content.strip()
        print("API Response:", result)  # Debugging
        return parse_response(result)

    except Exception as e:
        print("Error in get_recommendations:", e)
        return {section: "No information available due to an error." for section in [
            "detailed_comments", "book_recommendations", "research_questions", 
            "places_to_visit", "entrepreneurship_opportunities"
        ]}

# Helper function to parse the response from OpenAI
def parse_response(response_text):
    patterns = {
        'detailed_comments': re.compile(r"(?i)Detailed Comments[:\s]*(.*?)(?=\n\*\*|$)", re.DOTALL),
        'book_recommendations': re.compile(r"(?i)Book Recommendations[:\s]*(.*?)(?=\n\*\*|$)", re.DOTALL),
        'research_questions': re.compile(r"(?i)Research Questions[:\s]*(.*?)(?=\n\*\*|$)", re.DOTALL),
        'places_to_visit': re.compile(r"(?i)Places to Visit[:\s]*(.*?)(?=\n\*\*|$)", re.DOTALL),
        'entrepreneurship_opportunities': re.compile(r"(?i)Entrepreneurship Opportunities[:\s]*(.*?)(?=\n\*\*|$)", re.DOTALL)
    }
    sections = {}
    for section, pattern in patterns.items():
        match = pattern.search(response_text)
        sections[section] = match.group(1).strip() if match else "No information available."
    return sections

@app.route('/', methods=['GET', 'POST'])
def home():
    if request.method == 'POST':
        user_profile = {
            "name": request.form.get('name', 'Student'),
            "location": request.form.get('location', 'Not specified'),
            "education_experience": request.form.get('education_experience', 'Not specified'),
            "language": request.form.get('language', 'English'),
            "school_subjects": [request.form.get('subject1', ''), request.form.get('subject2', '')],
            "book_titles": [request.form.get('book1', ''), request.form.get('book2', '')],
            "hobbies": request.form.get('hobbies', 'Not specified'),
            "digital_skills": request.form.get('digital_skills', 'Not specified'),
            "last_writing": request.form.get('last_writing', 'Not specified'),
            "interest_in": request.form.get('interest_in', 'Not specified')
        }

        # Capture user IP address
        ip_address = request.headers.get('X-Forwarded-For', request.remote_addr)

        # Generate prompt and get recommendations
        prompt = construct_prompt(user_profile)
        response_data = get_recommendations(prompt)
        response_data["profile"] = user_profile

        # Generate the essay and add it to the response data
        try:
            essay_content = generate_college_essay(user_profile)
            response_data['essay'] = essay_content
        except Exception as e:
            print("Error generating essay:", e)
            response_data['essay'] = "Essay generation failed."

        # Save profile and feedback to database
        save_profile_to_db({**user_profile, **response_data}, ip_address)

        return jsonify(response_data)

    return render_template('form.html')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)

