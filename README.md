# Samundar Resorts & Restaurant

Local hotel reservation website built with FastAPI, server-rendered HTML, and SQLite for development.

## Local setup

1. Copy `.env.example` to `.env` and update `SECRET_KEY` if desired.
2. Create and activate a virtual environment.
3. Install dependencies with `pip install -r requirements.txt`.
4. Start the local server with `uvicorn app.main:app --reload`.
5. Open `http://127.0.0.1:8000`.

The first release uses a mock payment flow. Real payment credentials are not required.

The default SQLite database is created as `samundar_resorts.db` in the project root. The application uses SQLAlchemy, so it can later be moved to MySQL by changing `DATABASE_URL` to a MySQL connection string and migrating the data/schema as part of that phase.
