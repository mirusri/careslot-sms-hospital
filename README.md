# CareSlot – SMS Hospital Appointment Portal

A student/demo appointment scheduling web application for Senthil Multi-Speciality Hospital (SMS Hospitals), Erode.

## Included
- Hospital profile and contact details
- Department directory and seeded doctor directory
- Patient registration and login
- Appointment request form
- Patient appointment list
- Admin appointment review and status changes
- SQLite default database (starts without installing MySQL)
- Optional MySQL connection using `DATABASE_URL`

## Important data note
Hospital identity, address, phone/email and the listed department/doctor names are seeded from details supplied for this project and public-facing hospital information. Verify all information, doctor affiliations, current schedules, fees and appointment availability directly with the hospital before real use. This is not an official SMS Hospitals system and is not connected to the hospital. Use demo data only; do not enter real patient medical information.

## Windows setup (Python 3.12 recommended)
Open PowerShell in this folder and run:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000

If PowerShell blocks activation, run:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.\.venv\Scripts\Activate.ps1
```

## Demo administrator
Email: `admin@careslot.demo`
Password: `CareSlotDemo123!`

Change this demo password and `SECRET_KEY` before deployment. Demo admin is created automatically in a fresh database.

## MySQL (optional)
The app uses SQLite by default. To use MySQL, create the database using `mysql_schema.sql`, then set the environment variable before starting Flask:

```powershell
$env:DATABASE_URL="mysql+pymysql://USERNAME:PASSWORD@HOST:3306/careslot_sms"
$env:SECRET_KEY="replace-with-a-long-random-secret"
python app.py
```

Do not commit credentials to GitHub. Configure them in your hosting provider's environment-variable settings.

## Render deployment
1. Push this folder to a GitHub repository. Do not upload `.venv`, `.venv312`, `.env`, or database files.
2. Create a Render Web Service connected to the repository.
3. Build command: `pip install -r requirements.txt`
4. Start command: `gunicorn app:app`
5. Set environment variables `SECRET_KEY` and (if using hosted MySQL) `DATABASE_URL`.
6. Deploy. The public URL is provided by Render after a successful deployment.

SQLite on an ephemeral hosting filesystem may reset. Use a persistent hosted database for production.
