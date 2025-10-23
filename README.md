# SMILE Mentor - Student Profile & Mentoring System

## Overview
SMILE Mentor is a Flask-based web application that provides personalized educational recommendations for students using OpenAI's GPT API.

## Features
- **Student Profiling**: Collect comprehensive information about students including education, interests, hobbies, and goals
- **AI-Powered Recommendations**:
  - Personalized book recommendations
  - Research questions tailored to interests
  - Places to visit for educational enrichment
  - Entrepreneurship opportunities
  - College essay generation
- **SQLite Database**: Stores student profiles and recommendations

## Technology Stack
- **Backend**: Flask (Python)
- **Database**: SQLite
- **AI Integration**: OpenAI GPT API
- **Frontend**: HTML templates with Flask rendering

## Project Structure
```
.
├── app.py                  # Main Flask application
├── essay.py               # College essay generation module
├── view_records.py        # Database viewer utility
├── templates/             # HTML templates
├── requirements.txt       # Python dependencies
└── smile_mentor.db       # SQLite database (not in git)
```

## Installation

### Prerequisites
- Python 3.8+
- OpenAI API key

### Setup
1. Clone the repository:
   ```bash
   git clone https://github.com/digitalschema/smile-mentor.git
   cd smile-mentor
   ```

2. Create virtual environment:
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Set up environment variables:
   ```bash
   export OPENAI_API_KEY="your-api-key-here"
   ```

5. Run the application:
   ```bash
   python app.py
   ```

6. Access the application at `http://localhost:5000`

## Database Schema

### Profiles Table
Stores comprehensive student information including:
- Personal details (name, location, language)
- Education experience
- School subjects and interests
- Hobbies and digital skills
- Last writing sample
- Detailed comments
- AI-generated recommendations
- College essay

## API Endpoints

- `GET /` - Student profile form
- `POST /submit` - Submit student profile and generate recommendations
- Additional endpoints for viewing and managing profiles

## Configuration

The application uses:
- **Port**: 5000 (default Flask port)
- **Database**: SQLite (smile_mentor.db)
- **OpenAI Model**: Configured in the application code

## Production Deployment

Currently running at: https://smilecounselor.seedsofempowerment.org/

### Systemd Service
Managed by `smile-flask-new.service` on production server.

## Security Notes
- ⚠️ Never commit `.env` files or API keys to the repository
- ⚠️ Database file is excluded from git (contains user data)
- ⚠️ Ensure OpenAI API key is properly secured in production

## Contributing
This is a private educational tool. Contact the repository owner for contribution guidelines.

## License
Proprietary - All rights reserved

## Support
For issues or questions, contact: digitalschema

---

**Last Updated**: October 23, 2025
**Version**: 1.0
**Status**: Production Active
