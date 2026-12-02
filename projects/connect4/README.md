# Connect 4 Project

Welcome to the **Connect 4 Project**! In this project, you will implement an autonomous agent capable of playing **Connect 4** against other agents (or human players).

The goal of this project is to design and implement a decision-making strategy that chooses optimal moves given the current state of the game.

---

## Overview & Problem Definition

The environment implements the classic **Connect 4** on a vertical grid of **6 rows and 7 columns**.

* **Players**: Two players alternate turns dropping colored disks into one of the 7 columns:
  * **Player A** (Red disk, represented as `1` on the board, turn index `0`)
  * **Player B** (Yellow disk, represented as `2` on the board, turn index `1`)
* **Gravity Rule**: When a player selects a column, their disk falls to the lowest unoccupied row in that column
* **Winning Condition**: The first player to connect **4 or more** of their own disks consecutively in a **horizontal, vertical, or diagonal** line wins the game
* **Draw Condition**: If all 42 cells are filled and neither player has connected 4 disks, the game ends in a **draw**

**Objective**

Given the current board configuration and available legal moves, your agent must select a valid column index (`0` to `6`) to maximize its chances of winning (or forcing a draw) while preventing the opponent from completing a line of four.

> **Important**: You must not modify the internal state of the real game environment directly during your search/simulations. Always work on copies of the board (such as the array returned by `game.get_observations()`).

---

## State Representation & Environment Interaction

You can interact with the `Connect4` class using the following interface:

```python
from connect4.game import Connect4, RenderMode

game = Connect4(render_mode=RenderMode.HUMAN)  # or RenderMode.RGB_ARRAY for headless execution
board = game.get_observations()                # 6x7 NumPy array (dtype=np.int8)
legal_actions = game.get_legal_actions()       # 1D NumPy array of valid column indices
game.act(action)                               # Drop a disk into the chosen column
game.render()                                  # Update the display (or return an RGB frame)
```

---

## Board Representation

`game.get_observations()` returns a copy of the 6 x 7 NumPy matrix (`dtype`=`np.int8`), where row 0 is the top row and row 5 is the bottom row.

Each element can have one of the following values with the corresponding meaning:

| Value | Meaning |
| ---   | ---     |
| `0`   | Empty cell |
| `1`   | Player A's disk |
| `2`   | Player B's disk |

---

## Action Space

An action is an integer representing the column index where the disk will be dropped.

An action is legal if the top cell of that column (`board[0, action]`) is empty (`0`).

---

## Utility Methods

| Method | Description |
| ---    | ---         |
| `game.act(action)` | Executes action for the current player, updates the board, checks for a win, and switches `player_turn`. Returns `True` if the move was valid and applied, `False` otherwise. |
| `game.get_legal_actions()` | Returns a 1D NumPy array containing all column indices (`0–6`) that are not yet full. |
| `game.get_observations()` | Returns a `.copy()` of the current `6 x 7` board array. |
| `game.is_goal(action=None)` | Checks if the last move (or the topmost disk in `action`) created a line of 4+ disks. |
| `game.is_draw()` | Returns `True` if no legal moves remain and nobody has won. |
| `game.get_winner()` | Returns `0` if Player A won, `1` if Player B won, or `None` if there is no winner yet. |
| `game.reset()` | Resets the board and game flags to the initial state and returns the initial observation. | 
| `game.render(text="")` | Renders the current board state. Accepts an optional status string `text` displayed in the top bar. |
| `game.close()` | Closes the Pygame window and releases resources. |

---

## Human Testing

You can try the game loop directly to test human vs. human (or human vs. random) play via the Pygame interface

```bash
cd projects
py -m connect4.runner
```

---

## Your Work

You must implement a file named `submission.py` where you implement the solutions (following the structure present in `example.py`). In order to make it easier for you, you can literally copy and paste the code in `example.py` to begin with. Later modified where needed!

**It is important that you add** your `name` `surname` and `student id` in the header of the file (first line in the format NAME SURNAME STUDENT-ID). Later you will upload the file to Teams.

Once implemented, you can run and visualize your agent against other agents or a human player using:

```bash
cd projects
py -m connect4.test
```

You can also use

```bash
cd projects
py -m connect4.test --pve True
```

in order to play against your own implementation.

Really important thing: you can change whatever you like, **but**:

- you **must not change** the definitions of the methods
- you must **not access or modify internal game attributes** (e.g., overwriting `game.board` or `game.winner`) to cheat or bypass turn order
- always run **lookahead simulations on a copy of the board** rather than calling game.act() on the live game instance
- your agent must play fairly as **either Player A (1) or Player B (2)**, since your submission will be evaluated across matches playing both first and second
- you must **document and explain your design choices** with clear comments throughout your code
- you must **not use only LLM / agents** to solve the task. If you do it, we will know and assign 0 points to your work
