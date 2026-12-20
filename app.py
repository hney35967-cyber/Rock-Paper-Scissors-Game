"""Rock, Paper, Scissors (plus Lizard and Spock): play against the computer.

Run locally:  streamlit run app.py

Classic rules: Rock beats Scissors, Scissors beats Paper, Paper beats Rock.
Same choice = Draw.
"""

import html
import random
from collections import Counter

import streamlit as st

st.set_page_config(page_title="Rock, Paper, Scissors", page_icon="✊")

# ---------------------------------------------------------------------------
# Game data
# ---------------------------------------------------------------------------
EMOJI = {"Rock": "🪨", "Paper": "📄", "Scissors": "✂️", "Lizard": "🦎", "Spock": "🖖"}

# The rulebook: RULES[winner][loser] = the verb describing the win.
# Classic mode only uses Rock/Paper/Scissors; Lizard-Spock mode uses all five.
RULES = {
    "Rock":     {"Scissors": "crushes", "Lizard": "crushes"},
    "Paper":    {"Rock": "covers", "Spock": "disproves"},
    "Scissors": {"Paper": "cuts", "Lizard": "decapitates"},
    "Lizard":   {"Spock": "poisons", "Paper": "eats"},
    "Spock":    {"Scissors": "smashes", "Rock": "vaporizes"},
}

MODES = {
    "Classic (3 choices)": ["Rock", "Paper", "Scissors"],
    "Lizard-Spock (5 choices)": ["Rock", "Paper", "Scissors", "Lizard", "Spock"],
}
MATCH_FORMATS = {"Endless (quit any time)": None, "Best of 3": 3, "Best of 5": 5, "Best of 7": 7}
STRATEGIES = {
    "Random": "The computer picks completely at random.",
    "Adaptive": "The computer studies your habits and tries to counter your favourite move.",
}
ADAPTIVE_STRENGTH = 0.6  # Adaptive computer uses its strategy 60% of the time, else random
DEFAULT_SETTINGS = {
    "player_name": "You",
    "mode": "Classic (3 choices)",
    "match_format": "Endless (quit any time)",
    "strategy": "Random",
}
MAX_HISTORY_SHOWN = 10

CSS = """
.arena{display:flex;align-items:center;justify-content:center;gap:.75rem;margin:.25rem 0 1rem}
.box{flex:1;max-width:250px;text-align:center;padding:1rem .5rem;border-radius:16px;
 border:3px solid rgba(128,128,128,.45);background:rgba(128,128,128,.10);animation:pop .35s ease-out}
.box .who{font-weight:600;opacity:.75;font-size:.95rem;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.box .emoji{font-size:clamp(2.6rem,10vw,4rem);line-height:1.25}
.box .name{font-size:1.1rem;font-weight:700}
.box .tag{font-size:.85rem;font-weight:700;margin-top:.25rem;min-height:1.3em}
.box.win{border-color:#2ea043;background:rgba(46,160,67,.16)}
.box.lose{border-color:#da3633;background:rgba(218,54,51,.14)}
.box.draw{border-color:#d29922;background:rgba(210,153,34,.16)}
.vs{font-weight:800;font-size:1.2rem;opacity:.6}
@keyframes pop{0%{transform:scale(.85);opacity:.3}100%{transform:scale(1);opacity:1}}
"""


# ---------------------------------------------------------------------------
# Game logic (plain Python, no Streamlit)
# ---------------------------------------------------------------------------
def decide_winner(user, computer):
    """Compare two choices. Returns 'user', 'computer' or 'draw'."""
    if user not in RULES or computer not in RULES:
        raise ValueError(f"Unknown choice: {user!r} vs {computer!r}.")
    if user == computer:
        return "draw"
    elif computer in RULES[user]:  # e.g. user=Rock, computer=Scissors
        return "user"
    else:
        return "computer"


def describe_win(winner, loser):
    """'Rock crushes Scissors'."""
    return f"{winner} {RULES[winner][loser]} {loser}"


def get_computer_choice(choices, strategy, history):
    """Pick the computer's move.

    Random:   uniform random choice.
    Adaptive: sometimes finds the player's most-played move and plays
              something that beats it (the rest of the time it's random, so it
              can still be beaten).
    """
    if strategy == "Adaptive" and history and random.random() < ADAPTIVE_STRENGTH:
        counts = Counter(r["user"] for r in history)
        favourite = max(choices, key=lambda c: (counts[c], random.random()))
        counters = [c for c in choices if favourite in RULES[c]]
        return random.choice(counters)
    return random.choice(choices)


def match_target():
    """Wins needed to take the match, or None for an endless game."""
    best_of = MATCH_FORMATS[st.session_state.match_format]
    return None if best_of is None else best_of // 2 + 1


# ---------------------------------------------------------------------------
# Game state (Streamlit reruns the script on every click, so the score lives
# in st.session_state to survive between rounds)
# ---------------------------------------------------------------------------
def reset_game():
    st.session_state.wins = 0
    st.session_state.losses = 0
    st.session_state.draws = 0
    st.session_state.streak = 0
    st.session_state.best_streak = 0
    st.session_state.history = []
    st.session_state.last_round = None
    st.session_state.finished = False


def init_state():
    for key, value in DEFAULT_SETTINGS.items():
        if key not in st.session_state:
            st.session_state[key] = value
    if "wins" not in st.session_state:
        reset_game()


def player_name():
    return st.session_state.player_name.strip() or "You"


def play_round(user_choice):
    """Button callback: play one round and update score, streak and match."""
    state = st.session_state
    computer_choice = get_computer_choice(MODES[state.mode], state.strategy, state.history)
    result = decide_winner(user_choice, computer_choice)

    if result == "user":
        state.wins += 1
        state.streak += 1
        state.best_streak = max(state.best_streak, state.streak)
    elif result == "computer":
        state.losses += 1
        state.streak = 0
    else:
        state.draws += 1  # a draw doesn't break a win streak

    round_info = {"user": user_choice, "computer": computer_choice, "result": result}
    state.last_round = round_info
    state.history.append(round_info)

    target = match_target()
    if target is not None and (state.wins >= target or state.losses >= target):
        state.finished = True  # someone has won the match


def finish_game():
    """Button callback: the player quits and wants the final score."""
    st.session_state.finished = True


# ---------------------------------------------------------------------------
# Display helpers
# ---------------------------------------------------------------------------
def box_html(css_class, who, emoji, name, tag=""):
    return (f'<div class="box {css_class}"><div class="who">{html.escape(who)}</div>'
            f'<div class="emoji">{emoji}</div><div class="name">{name}</div>'
            f'<div class="tag">{tag}</div></div>')


def show_arena(round_info):
    """Two boxes side by side: the player's move vs the computer's move."""
    st.markdown(f"<style>{CSS}</style>", unsafe_allow_html=True)
    player = player_name()
    if round_info is None:
        left = box_html("", player, "❓", "Your move")
        right = box_html("", "Computer", "❓", "Waiting...")
    else:
        user, computer, result = round_info["user"], round_info["computer"], round_info["result"]
        tags = {"user": ("win", "lose", "🏆 WINNER", "💥 LOST"),
                "computer": ("lose", "win", "💥 LOST", "🏆 WINNER"),
                "draw": ("draw", "draw", "🤝 DRAW", "🤝 DRAW")}
        left_class, right_class, left_tag, right_tag = tags[result]
        left = box_html(left_class, player, EMOJI[user], user, left_tag)
        right = box_html(right_class, "Computer", EMOJI[computer], computer, right_tag)
    st.markdown(f'<div class="arena">{left}<div class="vs">VS</div>{right}</div>',
                unsafe_allow_html=True)


def show_round_message(round_info):
    user, computer, result = round_info["user"], round_info["computer"], round_info["result"]
    if result == "user":
        st.success(f"🎉 {describe_win(user, computer)}. Point for **{player_name()}**!")
    elif result == "computer":
        st.error(f"🤖 {describe_win(computer, user)}. Point for the **computer**.")
    else:
        st.info("🤝 Same choice. No points this round.")


def show_scoreboard():
    state = st.session_state
    rounds = state.wins + state.losses + state.draws
    cols = st.columns(4)
    cols[0].metric("Rounds", rounds)
    cols[1].metric(player_name(), state.wins)
    cols[2].metric("Computer", state.losses)
    cols[3].metric("Draws", state.draws)
    streak_cols = st.columns(2)
    streak_cols[0].metric("🔥 Win streak", state.streak)
    streak_cols[1].metric("⭐ Best streak", state.best_streak)


def show_history():
    history = st.session_state.history
    if not history:
        return
    icons = {"user": "✅ Win", "computer": "❌ Loss", "draw": "➖ Draw"}
    with st.expander("Round history"):
        numbered = list(enumerate(history, start=1))
        for number, r in reversed(numbered[-MAX_HISTORY_SHOWN:]):
            st.write(f"**Round {number}:** {EMOJI[r['user']]} {r['user']} vs "
                     f"{EMOJI[r['computer']]} {r['computer']} → {icons[r['result']]}")


def show_rules(choices):
    with st.expander("📖 Rules"):
        for winner in choices:
            for loser, verb in RULES[winner].items():
                if loser in choices:
                    st.write(f"{EMOJI[winner]} **{winner}** {verb} {EMOJI[loser]} **{loser}**")
        st.write("Same choice = draw.")


def show_move_stats(choices):
    """Text bar chart of how often the player picked each move."""
    counts = Counter(r["user"] for r in st.session_state.history)
    total = sum(counts.values())
    if total == 0:
        return
    st.subheader("Your moves")
    lines = []
    for choice in choices:
        share = counts[choice] / total * 100
        lines.append(f"{EMOJI[choice]} {choice:<9} {'█' * round(share / 5):<20} "
                     f"{counts[choice]} ({share:.0f}%)")
    st.code("\n".join(lines), language=None)


def show_settings():
    with st.sidebar:
        st.header("⚙️ Settings")
        st.text_input("Your name", key="player_name", max_chars=15)
        st.selectbox("Game mode", list(MODES), key="mode", on_change=reset_game)
        st.selectbox("Match format", list(MATCH_FORMATS), key="match_format", on_change=reset_game)
        st.selectbox("Computer style", list(STRATEGIES), key="strategy", on_change=reset_game)
        st.caption(STRATEGIES[st.session_state.strategy])
        st.caption("Changing mode, match format or computer style restarts the score.")
        st.button("🔄 Reset score", key="reset", on_click=reset_game)


# ---------------------------------------------------------------------------
# Screens
# ---------------------------------------------------------------------------
def show_game():
    state = st.session_state
    choices = MODES[state.mode]

    st.title("✊ Rock, Paper, Scissors")
    target = match_target()
    if target is None:
        st.caption(f"{state.mode} · endless play · quit any time to see your final score")
    else:
        st.caption(f"{state.mode} · {state.match_format}: first to {target} wins takes the match")

    show_arena(state.last_round)
    if state.last_round is None:
        st.info("Make your first move!")
    else:
        show_round_message(state.last_round)

    st.write("**Choose your move:**")
    for start in range(0, len(choices), 3):  # buttons in rows of up to 3
        for column, choice in zip(st.columns(3), choices[start:start + 3]):
            column.button(f"{EMOJI[choice]} {choice}", key=f"play_{choice}",
                          on_click=play_round, args=(choice,), width="stretch")

    st.subheader("Scoreboard")
    show_scoreboard()
    show_history()
    show_rules(choices)

    st.divider()
    st.button("🏁 Quit and show final score", key="quit", on_click=finish_game)


def show_final_score():
    state = st.session_state
    choices = MODES[state.mode]
    rounds = state.wins + state.losses + state.draws
    target = match_target()
    match_decided = target is not None and (state.wins >= target or state.losses >= target)

    st.title("🏆 Match over" if match_decided else "🏁 Final score")
    show_arena(state.last_round)
    show_scoreboard()

    if rounds == 0:
        st.info("You didn't play any rounds this time.")
    else:
        win_rate = state.wins / rounds * 100
        st.write(f"{player_name()} won **{win_rate:.0f}%** of {rounds} round{'s' if rounds != 1 else ''}.")
        score = f"{state.wins}–{state.losses}"
        if state.wins > state.losses:
            st.success(f"🏆 {player_name()} beat the computer ({score}). Well played!")
            st.balloons()
        elif state.losses > state.wins:
            st.error(f"🤖 The computer won ({score}). Better luck next time!")
        else:
            st.info(f"🤝 It finished level ({score}). A tie overall!")
        show_move_stats(choices)

    st.button("🔄 Play again", key="play_again", on_click=reset_game)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
init_state()
show_settings()
if st.session_state.finished:
    show_final_score()
else:
    show_game()
