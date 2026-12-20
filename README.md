# ✊ Rock, Paper, Scissors

Play Rock, Paper, Scissors against the computer, built with Python and [Streamlit](https://streamlit.io).

🔗 **Live app:** `https://rock-paper-scissors.streamlit.app` *(replace with your real URL after deploying)*
💻 **Source:** `https://github.com/<your-username>/rock-paper-scissors`

## How the game works

You pick Rock, Paper or Scissors. The computer picks one at random. Both choices are shown and the winner is announced.

| You | Computer | Result |
|---|---|---|
| Rock | Scissors | You win |
| Scissors | Paper | You win |
| Paper | Rock | You win |
| Same as the computer | | Draw |
| Anything else | | Computer wins |

You can play as many rounds as you like. A live scoreboard tracks rounds, your wins, the computer's wins and draws, and a history shows your recent rounds. Click **Quit and show final score** to see your totals, your win rate and the overall winner, then **Play again** to start fresh.

## Run it locally

```bash
git clone https://github.com/<your-username>/rock-paper-scissors.git
cd rock-paper-scissors
pip install -r requirements.txt
streamlit run app.py
```

Your browser opens at `http://localhost:8501`.

## Project files

| File | Purpose |
|---|---|
| `app.py` | The whole game: logic and Streamlit interface |
| `requirements.txt` | Python dependencies (`streamlit`) |
| `README.md` | This file |

## What this project practises

| Goal | Where to find it in `app.py` |
|---|---|
| **Random module** | `get_computer_choice()` uses `random.choice()` |
| **Conditional statements** | `decide_winner()` compares the two choices with `if / elif / else`; `play_round()` and the result screens branch on the outcome |
| **Loops** | Buttons are created in a `for` loop over `CHOICES`; the round history is displayed with a `for` loop. Streamlit re-runs the script on every click, which is what lets you play round after round |
| **Input handling** | Choices come from buttons, so invalid input is impossible, and `decide_winner()` still raises a clear `ValueError` for anything unexpected |
| **Game logic** | The `BEATS` dictionary is the rulebook: each choice beats exactly one other |
| **State** | `st.session_state` remembers the score between rounds |

## Deploy to Streamlit Community Cloud

**1. Push the files to GitHub.** Create an empty repository named `rock-paper-scissors` on github.com (no README or .gitignore, since they're already here), then from this folder run:

```bash
git init
git add .
git commit -m "Add Rock, Paper, Scissors Streamlit app"
git branch -M main
git remote add origin https://github.com/<your-username>/rock-paper-scissors.git
git push -u origin main
```

**2. Deploy the app** (free):

1. Go to [share.streamlit.io](https://share.streamlit.io) and sign in with GitHub.
2. Click **Create app** and choose your `rock-paper-scissors` repository and the `main` branch.
3. Set **Main file path** to `app.py`.
4. Open **Advanced settings** (or the app URL field) and set the custom URL to `rock-paper-scissors`, so the app is named after the repository. If that name is taken, add something unique such as your username.
5. Click **Deploy**.

Your app will be live at `https://rock-paper-scissors.streamlit.app`. Every `git push` to `main` redeploys it automatically.

## Ideas to extend it

- Add a "best of 5" match mode.
- Add Lizard and Spock (each choice then beats two others, so `BEATS` would hold a list of two choices instead of one).
- Show a win/loss chart over the session.
