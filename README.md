# TechPal AI: PC Troubleshooting Assistant

A local app that helps home users and students find computer problems, try safe fixes, and hand a clear report to a technician.

![Dashboard](docs/dashboard.png)

## Features

- Dashboard showing processor, memory and storage use
- Guided troubleshooters for **Network**, **Slow PC** and **Storage**: automatic checks, follow-up questions and next steps
- Printable technician report
- Windows driver problem scan
- DNS cache repair, only after you confirm
- Symptom assistant (TF-IDF + Logistic Regression) with local history
- Ctrl+K search, light and dark themes

## Built with

Python, scikit-learn, psutil, SQLite, HTML, CSS and JavaScript.

## Run it (Windows)

Install Python 3.10 or newer, then double-click `run.bat`. The first run needs internet to install packages.

## Run the tests

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

## Design decisions

- **Rules for troubleshooting, not the model.** The classifier got 27 of 56 examples right (48%) in leave-one-out testing, so the guided troubleshooters use readable rules instead.
- **Local first.** The server only listens on this PC, and requests need a one-time token. The network check contacts public addresses to test your connection.
- **Safe by default.** Checks only read information. The one repair needs confirmation.

## Limitations

The model uses a small hand-written dataset. The app does not detect malware, measure temperature or identify faulty hardware.

## Next steps

Audio and battery troubleshooters, better training data, and a one-click installer.
