"""
    COPY THIS CODE INSIDE `submission.py` (IN THE SAME FOLDER AS THIS ONE).
    Remove this comment and add instead a line with written only:
        -`name`, `surname`, `student id`
    COMPLETE THE REQUIRED PARTS. YOU CAN CHANGE WHATEVER YOU LIKE, BUT:

    - you must not change the definitions of the methods
    - you must not access or modify internal game attributes (e.g., overwriting `game.board` or `game.winner`) to cheat or bypass turn order
    - always run lookahead simulations on a copy of the board rather than calling game.act() on the live game instance
    - your agent must play fairly as either Player A (1) or Player B (2), since your submission will be evaluated across matches playing both first and second
    - you must document and explain your design choices with clear comments throughout your code
    - you must not use only LLM / agents to solve the task. If you do it, we will know and assign 0 points to your work

    In order to obtain the maximum point finding the optimal solution is sufficient.
    The ones that do the best in terms of performances will get additional points.
"""

class Agent():

  def __init__(self, game): # DO NOT CHANGE THE DEFINITION
    self.env = game # this is Connect 4

  def act(self, game): # DO NOT CHANGE THE DEFINITION
    """
    Core function called from the runner in order to take an action.
    Remember, actions are just integers between 0 and 6.
    """
    pass