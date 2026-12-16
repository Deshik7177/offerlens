# OfferLens

A college project for screening English job and internship ads. [Try the live demo](https://offerlens-tan.vercel.app).

Local reports use a single SQLite database. The Vercel deployment saves each report as a separate SQLite file in private Blob storage. Production requires a private Blob store connected to the project and a stable FLASK_SECRET environment variable.

## Run on Windows

With Python 3.12 installed, open PowerShell in this folder. Skip the first two commands if the environment already exists.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m unittest -v
.\.venv\Scripts\python.exe app.py
```

Open http://127.0.0.1:5000 and choose Try random ad, then Check advertisement. Each cycle includes 15 examples, including a ₹2,000 request for guaranteed placement. Expand Report suspicious advertisement and save a reason. To inspect local reports after the first submission use

```powershell
.\.venv\Scripts\python.exe -m sqlite3 instance/reports.sqlite "SELECT created,company,reason,score FROM reports"
```

## How it works

Flask renders Jinja forms. The screening module uses a multinomial Naive Bayes classifier with equal priors and add-one smoothing trained on 16 synthetic examples. Its output contributes 0–20 points. Each missing company field adds 6 points. Website and email domain disagreement adds 10. Phrase rules add points once per category (payment 45, promise 25, skipped interview 20, sensitive details 35, urgency 10). The total is capped at 100. Moderate starts at 30 and high at 60.

Company detection works best with a Company label or a recognized business suffix. Optional fields override automatic extraction. No external registry or website is consulted. Negation, quoted warnings and salary language can cause errors. Scores are heuristic screening signals, never proof of fraud. The sample data provides no validated accuracy estimate.

Only reported ads are stored in SQLite. Reports are unverified and do not retrain the classifier. Use fictional data for demonstrations. Keep the server local. Restarting invalidates open report forms.


