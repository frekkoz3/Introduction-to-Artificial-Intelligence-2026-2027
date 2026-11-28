# Logic Project : Planning, Localization, Mapping

Welcome to the **Logic Project**! In this project, you will implement **planning, localization and mapping** using logic in a simple grid world environment. Multiple tasks that will be better described really soon.

The goal of this project is not simply to find a solution, but to represent the problem using logic and reason about the available information.

You are free to choose your logical representation and the solver you prefer (e.g., PySAT, Z3, or another suitable solver).

---

## Overview & Problem Definition

The environment represents a grid world containing obstacles (walls) and free tiles where to move.

The 3 main tasks to solve (using logic) are:

1. **Planning** : given a starting point and a goal point, find the path that connects the two. Are you able to find the quickest path?
2. **Localization** : given the map of the grid, perceiving the environment and moving, are you able to locate yourself?
3. **Mapping** : not knowing the map of the grid, perceiving the environment and moving, are you able to create a map of the grid world?

### 1. Planning

**Available information**:

* The complete grid map
* The initial position of the agent
* The goal position
* The available actions

**Objective**:

Find a sequence of actions that moves the agent from its initial position to the goal position without crossing walls or leaving the grid.\
You should aim to find an optimal solution, minimizing the total number of actions.

**Possible logical approach**:

You can formulate planning as a bounded satisfiability problem.

For example, introduce propositional variables representing the agent's position at each time step:

$$
At(x, y, t)
$$

You can then encode:

* The initial position
* The relationship between actions and position transitions
* The impossibility of moving through walls
* The requirement that the agent occupies exactly one position at each time step
* The goal condition

One possible strategy is to incrementally increase the planning horizon until a satisfying model is found.

### 2. Localization

**Available information**:

* The complete grid map
* The agent's movement actions
* Local observations of the environment

**Unknown information**:

* The initial position of the agent

**Objective**:

Determine the actual position of the agent using observations and movements.\
You cannot directly access the agent's position. You must infer it from the information provided by the environment. Notice: this is Python, so you could **theoretically** access them, **but**, if you do we known and then no points are assigned!

**Possible logical approach**:

Maintain a set of candidate positions representing all locations where the agent could currently be.\
Initially, every traversable cell may be considered a candidate.\
After each observation, eliminate candidates whose expected neighborhood does not match the observed neighborhood.\
After executing an action, update the candidate positions according to the movement rules.\
Repeat this process until only one candidate position remains.

You may also consider choosing actions strategically to distinguish between candidate positions as efficiently as possible.

### 3. Mapping 

**Available information**:

* The dimensions of the grid
* The initial position of the agent
* The agent's movement actions
* Local observations of the environment

**Unknown information**:

* The layout of the grid, including walls and free cells

**Objective**:

Reconstruct the complete grid map by exploring the environment and collecting local observations.\
You must maintain your own representation of the map.\
Again, you cannot directly access the map. You must infer it from the information provided by the environment. Notice again: this is Python, so you could **theoretically** access them, **but**, if you do we known and then no points are assigned!

For convenience, use the following convention:

| Value | Meaning |
| :---: | :---: |
| -1 | Unknown cell (but it means outside cell in the `env.perceive()` output)| 
| 0  | Free cell |
| 1  | Wall |

**Possible logical approach**:

Start with a completely unknown map.\
Whenever you perceive the environment, update the corresponding neighboring cells in your internal representation.\
You must also reason about which cells are known, which are still unknown, and where the agent can move to discover new information.\
You can formulate constraints relating observations, positions, and the possible map configurations.\
The task is complete when the entire map has been reconstructed correctly, including both walls and free cells.\
You may revisit previously explored locations whenever necessary.

Important: These are suggestions, not prescribed implementations. You are expected to design your own logical representation and explain the reasoning behind your choices.

---

## Environment Interaction

In order to interact with the environment you can use the simple interface: 

```python
neighborhood = env.perceive() # this is the Von-Neumann neighborhood of radius 1
action = something # here is up to you 
env.act(action) # update the environment based on your action
```

The neighborhood is returned as a list of four values, following this order:

| Index | Direction |
|:---:|:---:|
| 0 | UP |
| 1 | DOWN |
| 2 | LEFT |
| 3 | RIGHT |

Each value represents:
- `-1`: Outside the grid
- `0`: Free cell
- `1`: Wall

The `env.act(action)` method returns:
- `True` if the movement was successfully executed.
- `False` if the movement was illegal (e.g., attempting to cross a wall or leave the grid).

An illegal action does not change the agent's position.

The interfaces present also the utilities methods:

```
env.get_observation()
env.is_goal()
```

Unlike a purely simulated environment, `env.act(action)` directly updates the internal state of the environment. Therefore, you should be careful when testing your algorithms. So: `env.perceive()` provides information about the current position, `env.act(action)` changes the actual position if the action is legal.

In order to render the environment, each task has its unique protocol to follow:

1. **Planning** : nothing to add, plain `env.render()`
2. **Localization** : pass the list of tuples containing the possible position you think you are in, `env.render(possible_positions)`
3. **Mapping** : pass the list of list (grid) containing the values of the different tiles mapped until now, `env.render(known_map)` 

---

## Actions

The action space consists of 4 discrete actions:

| Action ID | Action Name | Description |
| :---: | :---: | :---: |
| `0` | `UP` | Move up 1 cell | 
| `1` | `DOWN` | Move down 1 cell |
| `2` | `LEFT` | Move left 1 cell |
| `3` | `RIGHT` | Move right 1 cell |

---

## Example

```bash
cd projects
py -m logic.environment
```

Use this example just to explore the 3 different environment for the three different tasks.

---

## Your work

You must implement a file named `submission.py` where you implement the solutions (following the structure present in `example.py`). In order to make it easier for you, you can literally copy and paste the code in `example.py` to begin with. Later modified where needed!

Once you have solved the various tasks (but also once at the time) you will be able to visualize what you're doing in the following way:

```bash
cd projects
py -m logic.submission 
```

**It is important that you add** your `name` `surname` and `student id` in the header of the file (first line in the format NAME SURNAME STUDENT-ID). Later you will upload the file to Teams.

Really important thing: you can change whatever you like, **but**:

- you **must not change** the definitions of the methods
- you **can use PySat, PyZ3 or any other SAT solvers**, but you need to use logic
- you **must not access internal environment attributes or information that is explicitly defined as unknown for the task you are solving**
- you must **describe your decision with comments** here and there
- you must **not use only LLM / agents** to solve the task. If you do it, we will know and assign 0 points to your work

The assignments will be evaluated based on the respect of the rules and the overall results.
