# GameZone Cartoon Arcade

## Run locally
```bash
pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:5000

## Render deployment
- Upload the contents of this folder to your GitHub repository root, OR set Render Root Directory to `GameZone_Cartoon_Arcade` if the folder is nested.
- Build command: `pip install -r requirements.txt`
- Start command: `gunicorn --worker-class gthread --threads 100 --bind 0.0.0.0:$PORT app:app`
- Add environment variable `SECRET_KEY` with a long random value.

## Gameplay notes
- Solo arcade mini-games run in the browser.
- Real-time room multiplayer is implemented for Tic Tac Toe and Rock Paper Scissors.
- Other mini-games are playable solo in this starter release.
- Room state is temporary and resets when the server restarts. For larger public use, add persistent storage and a production Socket.IO deployment setup.
