# Address-book
# 1. Create and activate virtual environment
python -m venv venv

# On Windows:
venv\Scripts\activate

# On Mac/Linux:
source venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the application
uvicorn app.main:app --reload

# 4. Access the API
# Open browser: http://127.0.0.1:8000/docs

# 5. Run with custom host/port
uvicorn app.main:app --host 0.0.0.0 --port 8080 --reload