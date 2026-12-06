# StudyMate

StudyMate is a desktop study planner built with Python and Tkinter. It uses a calm charcoal, deep red, and warm neutral color scheme to help you plan with focus.

## Features

- Dashboard with task summaries and a current-week calendar
- Weekly calendar with previous/next week navigation
- Add, complete, reopen, and delete tasks with subject, due date, and estimated study minutes
- Save and revisit study notes
- Progress summaries and completed-task counts by subject
- Local JSON persistence with validation and error messages

## Run

You need Python 3.9 or newer. Tkinter comes with most Python installations. The analytics chart uses Matplotlib.

```powershell
python -m pip install -r requirements.txt
python main.py
```

On Windows, `py main.py` also works. Data is stored in `studymate_data.json` beside the application files.

## Project structure

```text
studymate/
├── main.py   # The app: window, pages, tasks, notes, and entry point           
├── storage.py   # Loads and saves data to the JSON file
├── studymate_data.json  # Created locally when tasks or notes are saved
├── requirments.txt  # Lists the Matplotlib dependency
└── README.md  # This file

```

## Technologies

- Python
- Tkinter and ttk
- Matplotlib for the embedded weekly analytics graph
- JSON and pathlib for local storage

## Future improvements

- Task editing, recurring sessions, and reminders
- Search, categories, and note organization
- Weekly study-hour charts and streaks
- Export and backup options
- More keyboard navigation and accessibility settings
- AI study assistant– suggest study plans, summarise notes, and answer questions based on the user's tasks
- Package as a real desktop application – create a standalone installer (.exe / .dmg) so it runs without installing Python
- Mobile version – rebuild the interface for Android and iOS 
- App store release– publish the mobile version on the Google Play Store and Apple App Store, and the desktop version as a downloadable installer