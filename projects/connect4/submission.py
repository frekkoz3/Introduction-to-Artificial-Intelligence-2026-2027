import numpy as np

class Agent():

  def __init__(self, game): # DO NOT CHANGE THE DEFINITION
    self.env = game # this is Connect 4

  def act(self, game): # DO NOT CHANGE THE DEFINITION
    """
    Core function called from the runner in order to take an action.
    Remember, actions are just integers between 0 and 6.
    """
    return np.random.choice(game.get_legal_actions())