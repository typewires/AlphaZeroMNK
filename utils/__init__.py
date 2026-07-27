"""Everything the m,n,k arena needs, in one package.

    from utils import mnk, random_agent, think3_fast, MiniMax_depth_mnk
    from utils import run_match, play_arena

The GUI names (play_arena, mnk_gui, play_mouse, AGENTS, label) are loaded
lazily, so `import utils` still works on a machine without tkinter or
turtle -- the headless match cells do not drag the GUI in.
"""

from utils.mnk_simple_env import mnk, action_space, observation_space
from utils.search_core import copy_env, candidate_moves
from utils.agent_random import random_agent
from utils.agent_think3 import think3_fast
from utils.agent_minimax import MiniMax_depth_mnk, max_payoff_mnk
from utils.mnk_match import run_match, play_game_number

_GUI = {"play_arena", "mnk_gui", "play_mouse", "AGENTS", "label",
        "minimax_agent"}


def __getattr__(name):
    """Import the GUI only when one of its names is actually asked for."""
    if name in _GUI:
        from utils import gui
        return getattr(gui, name)
    raise AttributeError(f"module 'utils' has no attribute {name!r}")


def __dir__():
    return sorted(set(globals()) | _GUI)


__all__ = [
    # engine
    "mnk", "action_space", "observation_space",
    # search helpers
    "copy_env", "candidate_moves",
    # agents
    "random_agent", "think3_fast", "MiniMax_depth_mnk", "max_payoff_mnk",
    # headless match
    "run_match", "play_game_number",
    # GUI (lazy)
    "play_arena", "mnk_gui", "play_mouse", "AGENTS", "label", "minimax_agent",
]
