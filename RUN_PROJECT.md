# Run AI Interviewer on Windows

## 1. Open a terminal in the project folder

In VS Code, choose **Terminal → New Terminal**. Copy and run:

```powershell
cd "C:\Users\Huzaif\Desktop\AI_Interviewer"
```

## 2. Install the project requirements

Run this once, or again after the project requirements change:

```powershell
python -m pip install -r requirements.txt
```

Wait until it finishes before continuing.

## 3. Start the app

Run:

```powershell
python -m streamlit run app.pypython -m streamlit run app.py
```

The app should open in your browser. If it does not, copy the local address shown in the terminal (usually `http://localhost:8501`) into your browser.

## 4. Stop the app

When you are finished, click inside the terminal and press **Ctrl+C**.

## Important

- Keep the `.env` file in the project folder. It holds private API settings; do not share it.
- If Python is not installed or the `python` command is not recognized, install Python first, then reopen VS Code.
- Do not close the terminal while you are using the app.
