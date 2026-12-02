import pygame
from connect4.game import *

def get_human_action(game : Connect4):
    """
    Helper function to experiment with the game from here
    """
    while True:
        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                game.close()
                return None

            if event.type == pygame.MOUSEBUTTONDOWN:
                x, y = event.pos

                # Ignore clicks on the top information bar.
                if y < SELECTION_BAR_HEIGHT:
                    continue

                column = x // CELL_SIZE

                if column in game.get_legal_actions():
                    return column

        game.render()

def play(player_map : dict =  { 0 : ["human"], 1 : ["human"]}, wait_in_the_end = True):
    """
    You pass as a simple dict with keys 0 and 1 the agents playing
    """

    game = Connect4(render_mode=RenderMode.HUMAN)
    
    player_map = player_map

    p = 0
    while not game.some_one_won and not game.is_draw():
        
        action = np.random.choice(game.get_legal_actions()) 

        if player_map[p][0] == "human":
            action = get_human_action(game)

        if player_map[p][0] == "agent":
            action = player_map[p][1].act(game)

        p = p + 1
        p = p % 2

        game.act(action)
        game.render()

    game.render()

    if wait_in_the_end:
        import time
        time.sleep(4)
    
    game.close()
    return 

if __name__ == '__main__':

    play()