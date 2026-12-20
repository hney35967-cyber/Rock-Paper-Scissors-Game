"""Rock, Paper, Scissors: play against the computer.

Run locally:  streamlit run app.py

Rules:
    Rock beats Scissors, Scissors beats Paper, Paper beats Rock.
    Same choice = Draw.
"""

import random

import streamlit as st

st.set_page_config(page_title="Rock, Paper, Scissors", page_icon="✊")

CHOICES = ["Rock", "Paper", "Scissors"]
EMOJI = {"Rock": "🪨", "Paper": "📄", "Scissors": "✂️"}

# Each choice beats exactly one other choice: this dictionary IS the rulebook.
BEATS = {"Rock": "Scissors", "Scissors": "Paper", "Paper": "Rock"}

MAX_HISTORY_SHOWN = 10


# ---------------------------------------------------------------------------
# Game logic (plain Python, no Streamlit)
# ---------------------------------------------------------------------------
def get_computer_choice():
    """The computer picks Rock, Paper or Scissors at random."""
    return random.choice(CHOICES)


def decide_winner(user, computer):
    """Compare two choices. Returns 'user', 'computer' or 'draw'."""
    if user not in CHOICES or computer not in CHOICES:
        raise ValueError(f"Choices must be one of {CHOICES}, got {user!r} and {computer!r}.")
    if user == computer:
        return "draw"
    elif BEATS[user] == computer:  # e.g. user=Rock, computer=Scissors
        return "user"
    else:
        return "computer"


# ---------------------------------------------------------------------------
# Game state (Streamlit reruns the script on every click, so the score
# lives in st.session_state to survive between rounds)
# ---------------------------------------------------------------------------
def reset_game():
    st.session_state.wins = 0
    st.session_state.losses = 0
    st.session_state.draws = 0
    st.session_state.history = []
    st.session_state.last_round = None
    st.session_state.finished = False


def init_state():
    if "wins" not in st.session_state:
        reset_game()


def play_round(user_choice):
    """Button callback: play one round and update the score."""
    computer_choice = get_computer_choice()
    result = decide_winner(user_choice, computer_choice)

    if result == "user":
        st.session_state.wins += 1
    elif result == "computer":
        st.session_state.losses += 1
    else:
        st.session_state.draws += 1

    round_info = {"user": user_choice, "computer": computer_choice, "result": result}
    st.session_state.last_round = round_info
    st.session_state.history.append(round_info)


def finish_game():
    """Button callback: the player quits and wants the final score."""
    st.session_state.finished = True


# ---------------------------------------------------------------------------
# Screens
# ---------------------------------------------------------------------------
def show_round_result(round_info):
    user, computer, result = round_info["user"], round_info["computer"], round_info["result"]
    choices_line = (f"You chose {EMOJI[user]} **{user}**, "
                    f"the computer chose {EMOJI[computer]} **{computer}**.")
    if result == "user":
        st.success(f"{choices_line}\n\n🎉 {user} beats {computer}. **You win this round!**")
    elif result == "computer":
        st.error(f"{choices_line}\n\n🤖 {computer} beats {user}. **The computer wins this round.**")
    else:
        st.info(f"{choices_line}\n\n🤝 Same choice. **It's a draw!**")


def show_scoreboard():
    state = st.session_state
    rounds = state.wins + state.losses + state.draws
    col_rounds, col_wins, col_losses, col_draws = st.columns(4)
    col_rounds.metric("Rounds", rounds)
    col_wins.metric("You", state.wins)
    col_losses.metric("Computer", state.losses)
    col_draws.metric("Draws", state.draws)


def show_history():
    history = st.session_state.history
    if not history:
        return
    with st.expander("Round history"):
        # Loop over the most recent rounds, newest first.
        numbered = list(enumerate(history, start=1))
        for number, r in reversed(numbered[-MAX_HISTORY_SHOWN:]):
            outcome = {"user": "You win", "computer": "Computer wins", "draw": "Draw"}[r["result"]]
            st.write(f"**Round {number}:** {EMOJI[r['user']]} {r['user']} vs "
                     f"{EMOJI[r['computer']]} {r['computer']} → {outcome}")


def show_game():
    st.title("✊ Rock, Paper, Scissors")
    st.write("Choose your move. The computer picks at random. "
             "Play as many rounds as you like, then quit to see your final score.")

    for column, choice in zip(st.columns(3), CHOICES):
        column.button(
            f"{EMOJI[choice]} {choice}",
            key=f"play_{choice}",
            on_click=play_round,
            args=(choice,),
            use_container_width=True,
        )

    if st.session_state.last_round is None:
        st.info("Make your first move!")
    else:
        show_round_result(st.session_state.last_round)

    st.subheader("Scoreboard")
    show_scoreboard()
    show_history()

    st.divider()
    st.button("🏁 Quit and show final score", key="quit", on_click=finish_game)


def show_final_score():
    state = st.session_state
    rounds = state.wins + state.losses + state.draws

    st.title("🏁 Final score")
    show_scoreboard()

    if rounds == 0:
        st.info("You didn't play any rounds this time.")
    else:
        win_rate = state.wins / rounds * 100
        st.write(f"You won **{win_rate:.0f}%** of your {rounds} round{'s' if rounds != 1 else ''}.")
        if state.wins > state.losses:
            st.success("🏆 You beat the computer overall. Well played!")
            st.balloons()
        elif state.losses > state.wins:
            st.error("🤖 The computer won overall. Better luck next time!")
        else:
            st.info("🤝 It finished level. A tie overall!")

    st.button("🔄 Play again", key="play_again", on_click=reset_game)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
init_state()
if st.session_state.finished:
    show_final_score()
else:
    show_game()
