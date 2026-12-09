# IT Support Ticket Management System

A local Flask and SQLite demo for DevOps practice. No authentication or production security controls are included.

## Run locally

Create and activate a Python virtual environment, install dependencies from requirements.txt, and run app.py. Open http://localhost:8000.

## Configuration

- PORT: defaults to 8000.
- DATABASE_PATH: defaults to tickets.db alongside app.py. The parent directory must exist and be writable.
- GET /health: returns HTTP 200 when the database is accessible, otherwise 503.

The database is created automatically. For container persistence, mount a writable directory and set DATABASE_PATH to a file inside it.

Docker, Git, registry and pipeline configuration are intentionally left for the learner. Do not commit the generated database, virtual environment or Python cache files.
