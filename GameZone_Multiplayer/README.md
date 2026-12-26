# GameZone Multiplayer Arena

A small Flask + Flask-SocketIO browser game room project for up to two players per room.

## Run locally (Windows)

1. Install Python 3.10 or newer.
2. Extract this ZIP.
3. Open PowerShell in the extracted `GameZone_Multiplayer` folder.
4. Create and activate a virtual environment:

   ```powershell
   py -m venv .venv
   .venv\Scripts\activate
   ```

5. Install packages:

   ```powershell
   pip install -r requirements.txt
   ```

6. Start:

   ```powershell
   python app.py
   ```

7. Open `http://127.0.0.1:5000` in your browser. For testing on two devices on the same Wi-Fi, use the computer's local IPv4 address and allow Python through Windows Firewall.

## Deploy on Render (free web service)

1. Create a GitHub repository, for example `GameZone-Multiplayer`.
2. Upload the extracted project files. Keep `app.py`, `requirements.txt`, `render.yaml`, `templates/` and `static/` at the repository root.
3. Sign in to Render and choose **New + → Blueprint** (or create a **Web Service** connected to this repository).
4. If using Blueprint, Render reads `render.yaml`. If creating manually:
   - Runtime: Python
   - Build command: `pip install -r requirements.txt`
   - Start command: `gunicorn --worker-class gthread --threads 100 --bind 0.0.0.0:$PORT app:app`
   - Choose the Free instance.
5. Add an environment variable `SECRET_KEY` with a long random value.
6. Deploy. Open the `onrender.com` URL after the build succeeds.

## Test multiplayer

1. Open the deployed URL on device/browser A and enter a player name.
2. Press **Create room** and share the 6-digit code.
3. Open the same URL on device/browser B, enter a name and the code, then press **Join room**.
4. Choose a game on either device. Both clients receive the same round.
5. Each player submits an answer; correct answers earn 10 XP. Press **Next round** to continue.

## Important notes

- The current build is a starter arcade: 25 listed mini-game challenges share a simple answer/score round engine. Some game titles are challenge themes rather than full classic arcade implementations.
- Room state is held in server memory. It resets when the service restarts or spins down, and it is not shared across multiple server instances.
- Render free services may sleep after inactivity, so the first visit can take a little while to wake up. Free-tier availability and limits can change.
- This starter does not include permanent accounts, database-backed leaderboards, or anti-cheat. Do not store personal or sensitive information.
