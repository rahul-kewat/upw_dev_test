Python AI processor

Setup

1. Create a virtualenv and install:

   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt

2. Set environment variables:

   export OPENAI_API_KEY=your_key
   export DJANGO_SECRET_KEY=dev

3. Run the Django app:

   cd python
   python manage.py runserver 0.0.0.0:8000

The endpoint is POST /process and accepts multipart form field `file` containing CSV.
