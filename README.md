# EduNexus

Smart campus portal for a kindergarten school: admission applications, automatic document verification (OCR), staff review, FAQ chatbot and contact inquiries.

- Backend: Django + Django REST Framework (`backend/edunexus`)
- Frontend: React + Vite (`frontend`)

## 1. Backend setup

Use the same Python version as the project author (Python 3.13) if you can.

```
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
cd edunexus
python manage.py migrate
python manage.py loaddata faqs.json
python manage.py createsuperuser
python manage.py runserver
```

The backend must run on http://127.0.0.1:8000 because the frontend calls that address (`frontend/src/api/axios.js`).

Notes:
- `pip install` downloads EasyOCR and PyTorch, which is a large download.
- The first document upload downloads the OCR models, so internet is needed once. The first check is slow; later ones are fast.
- The database and uploaded documents are not in the repository. Each person starts with an empty database.
- `loaddata faqs.json` loads the FAQ and chatbot answers.

## 2. Frontend setup

In a second terminal:

```
cd frontend
npm install
npm run dev
```

Open the address that Vite prints (usually http://localhost:5173).

## 3. Accounts

- Staff: the account created with `createsuperuser`. Staff pages are under `/admin` on the website.
- Parent: register a normal account on the Register page.
- Django admin panel: http://127.0.0.1:8000/admin/

## 4. Quick test

1. Log in as a parent and submit a new application with a CNIC photo and a birth certificate photo (JPG or PNG).
2. Open the application: documents show Checking, then Verified, Manual Review or Not Verified.
3. Log in as staff, open Admin Queue, review the application, then approve or reject it with a message.
4. Send an inquiry from the Contact page and read it under Admin, Inquiries.
5. Ask the chatbot a question such as "What are the school timings?"

Do not use real CNIC or birth certificate images for testing, and never commit uploaded files.