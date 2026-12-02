from connect4.runner import play
from connect4.submission import Agent
from connect4.game import Connect4
from argparse import ArgumentParser
import random

if __name__ == '__main__':
    parser = ArgumentParser(description="Test Console for Connect4 project")
    parser.add_argument('--pve', type=bool, default=False, required=False, help="Human vs Ai enabled")
    args = parser.parse_args()
    pve = args.pve

    game = Connect4()

    if pve:
        agent = Agent(game)
        p1 = random.randint(0, 1)
        player_map = {p1 : ["human"], (1-p1) : ["agent", agent]}
    else:
        agent1 = Agent(game)
        agent2 = Agent(game)
        player_map = {0 : ["agent", agent1], 1 : ["agent", agent2]}

    play(player_map, wait_in_the_end=True)