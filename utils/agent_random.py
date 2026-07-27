from random import choice


def random_agent(env):
    """Simplest possible agent: pick any legal move at random."""
    return choice(env.validinputs)
