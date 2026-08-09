# Alan Leonor — Digital Portfolio (Flask)

This project is a simple static portfolio site enhanced with a minimal Flask backend that serves the files and provides a contact API endpoint.

## Run locally

1. Create and activate a virtual environment (recommended):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. Install dependencies:

```powershell
pip install -r requirements.txt
```

3. Run the app:

```powershell
python app.py
```

4. Open http://127.0.0.1:5000 in your browser.

## Deploy anywhere

The app is now root-safe and platform-friendly:

- Use the Flask app directly with `python app.py`
- Or use a production WSGI server such as Gunicorn:

```powershell
python -m gunicorn wsgi:application
```

- The contact form can be pointed to a custom API URL by setting `window.CONTACT_API_URL` before the page loads, or by deploying the backend behind the same origin.

Contact submissions are stored in `submissions.json` in the project root.
