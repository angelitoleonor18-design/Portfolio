from flask import Flask, request, jsonify, send_from_directory
import json
import os
from pathlib import Path
from datetime import datetime
import smtplib
from email.message import EmailMessage

BASE_DIR = Path(__file__).resolve().parent
app = Flask(__name__, static_folder=str(BASE_DIR), template_folder=str(BASE_DIR))
SUBMISSIONS_FILE = BASE_DIR / 'submissions.json'

@app.route('/api/contact', methods=['POST'])
def api_contact():
    try:
        data = request.get_json(force=True)
    except Exception:
        data = request.form.to_dict()

    name = data.get('name', '').strip()
    email = data.get('email', '').strip()
    message = data.get('message', '').strip()

    if not name or not email or not message:
        return jsonify({'success': False, 'error': 'All fields are required.'}), 400

    entry = {
        'name': name,
        'email': email,
        'message': message,
        'time': datetime.utcnow().isoformat() + 'Z'
    }

    # Email configuration (use environment variables for secrets)
    SMTP_HOST = os.getenv('SMTP_HOST')
    SMTP_PORT = int(os.getenv('SMTP_PORT', '0')) if os.getenv('SMTP_PORT') else None
    SMTP_USER = os.getenv('SMTP_USER')
    SMTP_PASS = os.getenv('SMTP_PASS')
    EMAIL_TO = os.getenv('EMAIL_TO') or os.getenv('ADMIN_EMAIL')
    CONTACT_MODE = os.getenv('CONTACT_MODE', 'save')  # 'save' or 'email'

    # If mode is 'email' and SMTP config is available, send email instead of saving.
    if CONTACT_MODE.lower() == 'email' and SMTP_HOST and SMTP_PORT and EMAIL_TO:
        try:
            msg = EmailMessage()
            msg['Subject'] = f'New contact from {name}'
            msg['From'] = SMTP_USER or email
            msg['To'] = EMAIL_TO
            body = f"Name: {name}\nEmail: {email}\nTime: {entry['time']}\n\nMessage:\n{message}"
            msg.set_content(body)

            # Choose secure connection based on port
            if SMTP_PORT == 465:
                server = smtplib.SMTP_SSL(SMTP_HOST, SMTP_PORT, timeout=10)
            else:
                server = smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=10)
                server.ehlo()
                # Try STARTTLS when using common submission ports
                try:
                    server.starttls()
                    server.ehlo()
                except Exception:
                    pass

            if SMTP_USER and SMTP_PASS:
                server.login(SMTP_USER, SMTP_PASS)

            server.send_message(msg)
            server.quit()
        except Exception as e:
            return jsonify({'success': False, 'error': 'Failed to send email.'}), 500

        return jsonify({'success': True, 'sent_via': 'email'})

    # Otherwise persist to submissions.json (default behaviour)
    submissions = []
    if SUBMISSIONS_FILE.exists():
        try:
            with SUBMISSIONS_FILE.open('r', encoding='utf-8') as f:
                submissions = json.load(f)
        except Exception:
            submissions = []

    submissions.append(entry)

    try:
        with SUBMISSIONS_FILE.open('w', encoding='utf-8') as f:
            json.dump(submissions, f, ensure_ascii=False, indent=2)
    except Exception:
        return jsonify({'success': False, 'error': 'Failed to save submission.'}), 500

    return jsonify({'success': True, 'saved': True})


@app.route('/_diag', methods=['GET'])
def diag():
    return jsonify({
        'CONTACT_MODE': os.getenv('CONTACT_MODE'),
        'SMTP_HOST': os.getenv('SMTP_HOST'),
        'SMTP_PORT': os.getenv('SMTP_PORT'),
        'SMTP_USER': bool(os.getenv('SMTP_USER')),
        'EMAIL_TO': os.getenv('EMAIL_TO'),
        'BASE_DIR': str(BASE_DIR)
    })


@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'ok'})


@app.route('/', defaults={'path': 'index.html'})
@app.route('/<path:path>')
def serve_file(path):
    candidate = (BASE_DIR / path).resolve()
    if candidate.is_relative_to(BASE_DIR) and candidate.is_file():
        return send_from_directory(str(BASE_DIR), path)
    return send_from_directory(str(BASE_DIR), 'index.html')


if __name__ == '__main__':
    # Use environment variable to control debug mode so the reloader
    # doesn't spawn a child that may lose inline PowerShell env vars.
    DEBUG_MODE = os.getenv('FLASK_DEBUG', '0') == '1'
    port = int(os.getenv('PORT', '5000'))
    app.run(host='0.0.0.0', port=port, debug=DEBUG_MODE)
