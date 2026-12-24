# LawConnect – Law Management Website

A simple, vibrant full-stack student project using HTML, CSS, JavaScript, Python (Flask) and SQLite3.

## Features
- Separate client and advocate registration/login.
- Client selects a case category, enters a description and submits a request.
- General legal information and potentially relevant Acts are displayed by category (reference only).
- Client can browse advocate contact details and track submitted cases.
- Advocates see pending requests, accept/reject them and view accepted/solved case history.
- Advocates can mark accepted cases as solved.
- Both roles have a small scripted demo chatbot (not real AI).

## Run locally
1. Install Python 3.10+.
2. Open a terminal in this project folder.
3. Create/activate a virtual environment (optional but recommended).
4. Install dependencies:
   `pip install -r requirements.txt`
5. Start:
   `python app.py`
6. Visit `http://127.0.0.1:5000`

The SQLite database `law_management.db` is created automatically on first run.

## Demo logins
- Client: `client@demo.com` / `client123`
- Advocate: `advocate@demo.com` / `advocate123`
- Additional advocate: `rahul@demo.com` / `advocate123`
- Additional advocate: `meera@demo.com` / `advocate123`

You can also register new accounts from the Register page.

## Important
This is an educational prototype. Legal information is illustrative and may be incomplete or outdated. It is not legal advice. Verify legislation and current sections with official sources and a qualified advocate. Before deployment, set a strong `SECRET_KEY`, disable Flask debug mode, add CSRF protection, validation/rate limiting, HTTPS, privacy controls and proper case confidentiality/authorization checks.
