# Basket_back
Basketball Analytics backend
An academic data analytics platform that ingests basketball game data, calculates traditional and advanced metrics, and provides insights into player impact beyond basic statistics. Focus on demonstrating data pipeline design, statistical analysis, and visualization techniques.

## Development setup

Follow these steps after cloning the repository to get a local development environment running.

1. Clone the repository

   git clone <repo-url>
   cd Basket_back

2. Create a Python virtual environment

   python -m venv venv

3. Activate the virtual environment

   - PowerShell (Windows):
     .\venv\Scripts\Activate.ps1

   - Command Prompt (Windows):
     venv\Scripts\activate

   - macOS / Linux:
     source venv/bin/activate

4. Install Python dependencies

   - If a `requirements.txt` file exists:
     pip install -r requirements.txt

   - Otherwise install the primary dependencies directly:
     pip install fastapi uvicorn sqlalchemy psycopg2-binary python-dotenv

5. PostgreSQL (database)

   - Download and install PostgreSQL from https://www.postgresql.org/.
   - During installation set a password for the `postgres` superuser. Default port is 5432.
   - Create a development database (example using `psql`):

     psql -U postgres -W -c "CREATE DATABASE basket_db;"

   - Create a `.env` file in the project root (or update your environment) with a DATABASE_URL, for example:

     DATABASE_URL=postgresql://postgres:your_password@localhost:5432/basket_db

   - You can also create the database using pgAdmin or any other Postgres client if preferred.

6. Run the application (example)

   - With the virtual environment active, start the FastAPI server (adjust import path if necessary):

     uvicorn app.main:app --reload

Notes

- Replace `<repo-url>` and `your_password` with the actual repository URL and your Postgres password.
- If the project later adds migrations or seed data, run those steps after creating the database.
