# Challenges I Faced While Building This Project

- **Starting from an empty folder:** I had to create the app structure from the PRD.
- **Choosing how to save information:** The PRD did not select a database, so I used SQLite for local use.
- **Connecting AI services:** Groq needed a working model setting, and Beyond Presence needed its own documented video-agent setup.
- **Handling resume data:** Groq returns structured information, while the database needs text, so the data had to be converted to JSON before saving.
- **Keeping information between screens:** Streamlit refreshes the app during use, so interview details and page navigation had to be preserved.
- **Making uploads reliable on Windows:** Database connections needed to close properly so they would not lock files.
- **Testing video interviews:** The app can create an avatar interviewer and retrieve a transcript, but testing a real call still requires a person, camera, and microphone.
