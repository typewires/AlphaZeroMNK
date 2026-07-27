"""utils/gui.py - play_arena: the turtle board plus a Player 1 / Player 2 chooser.

The board itself is not reimplemented here; it is utils/mnk_env.py.
The agent roster is defined below so this package is self-contained.
"""
from __future__ import annotations

import tkinter as tk
import turtle as t

# the existing GUI, imported unchanged
from utils.mnk_env import mnk_gui, play_mouse          # noqa: F401
from utils.agent_random import random_agent
from utils.agent_think3 import think3_fast
from utils.agent_minimax import MiniMax_depth_mnk

DEPTH, RADIUS = 3, 1


def minimax_agent(env):
    """Tournament settings: depth 3 (4 plies), radius-1 candidate filter."""
    return MiniMax_depth_mnk(env, depth=DEPTH, radius=RADIUS)


AGENTS = {
    "random":  dict(fn=random_agent,  label="random"),
    "think3":  dict(fn=think3_fast,   label="think3 (3-ply tactics)"),
    "minimax": dict(fn=minimax_agent, label="minimax d3 (4 plies), radius 1"),
}


def label(name):
    return AGENTS[name]["label"]

CHOICES = ["human", "random", "think3", "minimax"]

BACKDROP = "#1d2b33"        # same palette as utils/mnk_env.py
TITLE    = "#F4E4B8"
BUTTON   = "#B6925A"
INK      = "#3A2A12"


def _agent_fn(name):
    return None if name == "human" else AGENTS[name]["fn"]


def _pretty(name):
    return "you (mouse)" if name == "human" else label(name)


def play_arena(player1="human", player2="minimax", cols=6, rows=6, k=4,
               preview_pause=0.25):
    """Open the board with a Player 1 / Player 2 chooser.

    player1 is black and moves first. Either side can be "human", "random",
    "think3" or "minimax", and either can be changed mid-game from the
    dropdowns; the change takes effect on the next move.

    Click an empty intersection to place a stone when it is a human's turn.
    'r' or the New game button restarts, 'q' or Esc quits.
    """
    env = mnk_gui(cols=cols, rows=rows, k=k)
    env.reset()
    env.render()                       # forces the board to be drawn

    root = t.Screen()._root
    state = {"p1": tk.StringVar(master=root, value=player1),
             "p2": tk.StringVar(master=root, value=player2),
             "busy": False}

    # ---------------- control bar ----------------
    bar = tk.Frame(root, bg=BACKDROP, pady=6)
    try:                               # put it above the board if we can
        holder = t.Screen().getcanvas().master
        bar.pack(side="top", fill="x", before=holder)
    except Exception:
        bar.pack(side="top", fill="x")

    def _label(txt):
        tk.Label(bar, text=txt, bg=BACKDROP, fg=TITLE,
                 font=("Arial", 12, "bold")).pack(side="left")

    def _menu(var):
        m = tk.OptionMenu(bar, var, *CHOICES)
        m.configure(bg=BUTTON, fg=INK, activebackground=BUTTON,
                    highlightthickness=0, relief="flat", width=8,
                    font=("Arial", 11, "bold"))
        m["menu"].configure(bg=BUTTON, fg=INK)
        m.pack(side="left", padx=(4, 16))

    _label("  Player 1  (black, first) ")
    _menu(state["p1"])
    _label("Player 2  (white) ")
    _menu(state["p2"])

    status = tk.Label(bar, text="", bg=BACKDROP, fg=TITLE,
                      font=("Arial", 12, "bold"))

    def current_name():
        return state["p1"].get() if env.turn == "X" else state["p2"].get()

    def update_status():
        if env.done:
            if env.reward == 0:
                msg = "Draw. Board full, no line of four."
            else:
                who = "Black" if env.reward == 1 else "White"
                name = state["p1"].get() if env.reward == 1 else state["p2"].get()
                msg = f"{who} wins!  ({_pretty(name)})"
        else:
            who = "Black" if env.turn == "X" else "White"
            msg = f"{who} to move: {_pretty(current_name())}"
            if state["busy"]:
                msg += "   thinking..."
        status.config(text=msg)
        root.update_idletasks()

    # ---------------- game flow ----------------
    def engine_step():
        """Play one engine move, then queue the next one."""
        if env.done or state["busy"]:
            return
        name = current_name()
        fn = _agent_fn(name)
        if fn is None:                        # a human is to move; wait
            update_status()
            return
        state["busy"] = True
        update_status()
        move = fn(env)                        # the search runs here
        env.preview(move, pause=preview_pause)
        env.step(move)
        env.render()
        state["busy"] = False
        update_status()
        if not env.done:
            root.after(120, engine_step)

    def on_click(px, py):
        if env.done or state["busy"] or _agent_fn(current_name()) is not None:
            return
        from mnk_utils.mnk_env import _nearest_intersection
        cell = _nearest_intersection(px, py, env.xs, env.ys)
        if cell is None:
            return
        move = env.cell_to_move(*cell)
        if move not in env.validinputs:
            return
        env.step(move)
        env.render()
        update_status()
        if not env.done:
            root.after(120, engine_step)

    def new_game():
        for attr in ("stone_pen", "ghost_pen", "status_pen"):
            pen = getattr(env, attr, None)
            if pen is not None:
                try:
                    pen.clear()
                except Exception:
                    pass
        env.reset()
        env.last_move = None
        state["busy"] = False
        if getattr(env, "bg_pen", None) is not None:
            env._paint_static_board()
            env._update_status()
        else:
            env.showboard = False
            env.render()
        t.onscreenclick(on_click)
        t.onkeypress(new_game, "r")
        t.listen()
        update_status()
        root.after(200, engine_step)

    def quit_game():
        try:
            t.bye()
        except Exception as exc:
            print(f"exit turtle: {exc}")

    tk.Button(bar, text="New game", command=new_game, bg=BUTTON, fg=INK,
              relief="flat", font=("Arial", 11, "bold"),
              padx=12).pack(side="left")
    status.pack(side="left", padx=18)

    t.onscreenclick(on_click)
    t.onkeypress(new_game, "r")
    t.onkeypress(quit_game, "q")
    t.onkeypress(quit_game, "Escape")
    t.listen()
    try:
        root.protocol("WM_DELETE_WINDOW", quit_game)
    except Exception:
        pass

    update_status()
    root.after(300, engine_step)

    # In Jupyter with `%gui tk`, tk already has an event loop and calling
    # mainloop() would fight it. In a plain script we need our own.
    import sys as _sys
    gui_tk_active = False
    if "IPython" in _sys.modules:
        try:
            ip = _sys.modules["IPython"].get_ipython()
            gui_tk_active = getattr(ip, "active_eventloop", None) == "tk"
        except Exception:
            gui_tk_active = False
    if not gui_tk_active:
        try:
            t.mainloop()
        except Exception:
            pass
    return env


if __name__ == "__main__":
    play_arena("human", "minimax")
