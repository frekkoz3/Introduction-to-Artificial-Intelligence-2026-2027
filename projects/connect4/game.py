import pygame
import numpy as np
from enum import Enum

RenderMode = Enum('RenderMode', [('HUMAN', "human"), ('RGB_ARRAY', "rgb_array")])

CELL_SIZE = 120
SELECTION_BAR_HEIGHT = CELL_SIZE
BOARD_HEIGHT = CELL_SIZE * 6
BOARD_WIDTH = CELL_SIZE * 7

BACKGROUND_COLOR = (18, 24, 38)

BOARD_COLOR = (30, 105, 205)
BOARD_BORDER_COLOR = (65, 145, 235)

EMPTY_CELL_COLOR = (17, 35, 65)

PLAYER_A_COLOR = (235, 55, 65)
PLAYER_B_COLOR = (255, 205, 45)

TEXT_COLOR = (245, 248, 255)
SECONDARY_TEXT_COLOR = (165, 180, 205)

WIN_COLOR = (255, 255, 255)

FPS = 60

class Connect4:

    def __init__(self, render_mode : RenderMode = RenderMode.HUMAN):
        self.board = np.zeros((6, 7), dtype=np.int8) # 1 goes for player A, 2 for player B
        self.player_turn = 0 # 0 goes for player A, 1 for player B
        self.latest_action = None
        self.latest_disk = None
        self.some_one_won = False
        self.winner = None
        self.winning_connection = None
        self.render_mode = render_mode
        self.window = None
        self.canvas = None
        self.clock = None
        self.font = None
        self._setup_window()

    
    def act(self, action: int):
        assert 0 <= action < 7

        if self.some_one_won or len(self.get_legal_actions()) == 0:
            return False

        if not self._legal(action):
            return False

        row = 5

        while self.board[row, action] != 0:
            row -= 1

        self.board[row, action] = self.player_turn + 1

        self.latest_action = action
        self.latest_disk = (row, action)

        # Check victory before changing the player.
        self.is_goal()

        self.player_turn = (self.player_turn + 1) % 2

        return True
    
    def is_goal(self, action: int | None = None):
        """
        Check whether the last played move resulted in a win.

        If action is provided, it is always inteded as the column index.
        """

        if action is None:
            if self.latest_disk is None:
                return False
            row, col = self.latest_disk
        else:
            if not (0 <= action < 7):
                return False

            # Find the topmost occupied disk in this column.
            occupied = np.where(self.board[:, action] != 0)[0]

            if len(occupied) == 0:
                return False

            row, col = occupied[0]

        player = self.board[row, col]

        if player == 0:
            return False

        directions = [
            (0, 1),   # Horizontal
            (1, 0),   # Vertical
            (1, 1),   # Diagonal
            (1, -1),  # Anti-diagonal
        ]

        for dr, dc in directions:
            connection = [(row, col)]

            # Search in both directions.
            for sign in (-1, 1):
                r, c = row + sign * dr, col + sign * dc

                while ( 0 <= r < 6 and 0 <= c < 7 and self.board[r, c] == player):
                    connection.append((r, c))
                    r += sign * dr
                    c += sign * dc

            if len(connection) >= 4:
                self.some_one_won = True
                self.winner = self.player_turn
                self.winning_connection = connection
                return True

        return False

    def is_draw(self):
        return (
            not self.some_one_won
            and len(self.get_legal_actions()) == 0
        )

    def _legal(self, action):
        return self.board[0, action] == 0

    def get_legal_actions(self):
        legals = []
        for action in range (0, 7):
            if self._legal(action):
                legals.append(action)
        return np.array(legals).flatten()

    def get_observations(self):
        return self.board.copy()

    def render(self, text : str = ""):
        """
            Minimal rendering function.
        """
        if self.render_mode == RenderMode.HUMAN:
            self._render_frame(text)
            pygame.display.flip()
            self.clock.tick(FPS)
            return True

        return self._render_frame(text)
    
    # Pygame Backbone for Visualization
    def _setup_window(self):
        if not pygame.get_init():
            pygame.init()
        if not pygame.display.get_init():
            pygame.display.init()
        if not pygame.font.get_init():
            pygame.font.init()

        self.font = pygame.font.SysFont("Arial", 30, bold=True)
        self.small_font = pygame.font.SysFont("Arial", 19)

        width = BOARD_WIDTH
        height = BOARD_HEIGHT + SELECTION_BAR_HEIGHT

        if self.render_mode == RenderMode.HUMAN:
            if self.window is None:
                self.window = pygame.display.set_mode((width, height))
                pygame.display.set_caption(f"Connect Four")
                self.clock = pygame.time.Clock()
        else:
            if self.canvas is None:
                self.canvas = pygame.Surface((width, height))

    def _render_frame(self, text : str = ""):
        """
            Minimal rendering function.
        """
        surface = self.window if self.render_mode == RenderMode.HUMAN else self.canvas

        surface.fill(BACKGROUND_COLOR)

        self._render_top_bar(surface, text)

        cs = CELL_SIZE

        # Board background
        board_rect = pygame.Rect(8, SELECTION_BAR_HEIGHT + 8, BOARD_WIDTH - 16, BOARD_HEIGHT - 16)

        pygame.draw.rect(surface, BOARD_BORDER_COLOR, board_rect, border_radius=18)
        pygame.draw.rect(surface, BOARD_COLOR, board_rect.inflate(-6, -6), border_radius=15 )

        # Highlight the column under the mouse.
        if self.render_mode == RenderMode.HUMAN and not self.some_one_won:
            mouse_x, mouse_y = pygame.mouse.get_pos()

            if (SELECTION_BAR_HEIGHT <= mouse_y < SELECTION_BAR_HEIGHT + BOARD_HEIGHT and 0 <= mouse_x < BOARD_WIDTH):
                col = mouse_x // cs

                if self._legal(col):
                    highlight = pygame.Surface((cs, BOARD_HEIGHT - 20), pygame.SRCALPHA)

                    highlight.fill((255, 255, 255, 25))

                    surface.blit(highlight, (col * cs, SELECTION_BAR_HEIGHT + 10))

        # Draw cells and disks.
        for y in range(6):
            for x in range(7):

                center = (x * cs + cs // 2, SELECTION_BAR_HEIGHT + y * cs + cs // 2)

                radius = int(cs * 0.39)

                # Empty cell / hole.
                pygame.draw.circle(surface, (15, 65, 135), center, radius + 3)

                pygame.draw.circle(surface, EMPTY_CELL_COLOR, center, radius)

                disk = self.board[y, x]

                if disk != 0:

                    color = PLAYER_A_COLOR if disk == 1 else PLAYER_B_COLOR

                    self._draw_disk(surface, center, radius, color)

        # Highlight winning connection.
        if self.winning_connection is not None:

            for row, col in self.winning_connection:

                center = (col * cs + cs // 2, SELECTION_BAR_HEIGHT + row * cs + cs // 2)

                pygame.draw.circle(surface, WIN_COLOR, center, int(cs * 0.40), width=5)

        return np.transpose(
            pygame.surfarray.array3d(surface),
            (1, 0, 2),
        ).astype(np.uint8)

    def _render_top_bar(self, surface, text=""):

        pygame.draw.rect(surface, (25, 32, 49), (0, 0, BOARD_WIDTH, SELECTION_BAR_HEIGHT))

        pygame.draw.line(surface, (55, 70, 95), (0, SELECTION_BAR_HEIGHT - 2), (BOARD_WIDTH, SELECTION_BAR_HEIGHT - 2), width=2)

        if self.some_one_won:

            player = "A" if self.winner == 0 else "B"
            message = f"PLAYER {player} WINS!"

            indicator_color = PLAYER_A_COLOR if self.winner == 0 else PLAYER_B_COLOR

        elif self.is_draw():

            message = "IT'S A DRAW!"
            indicator_color = SECONDARY_TEXT_COLOR

        elif text:

            message = text
            indicator_color = PLAYER_A_COLOR if self.player_turn == 0 else PLAYER_B_COLOR

        elif self.latest_action is not None:

            player = "A" if self.board[self.latest_disk] == 1 else "B"

            message = f"Player {player} played column {self.latest_action}"
            indicator_color = PLAYER_A_COLOR if self.board[self.latest_disk] == 1 else PLAYER_B_COLOR

        else:

            player = "A" if self.player_turn == 0 else "B"

            message = f"Player {player}'s turn"
            indicator_color = PLAYER_A_COLOR if self.player_turn == 0 else PLAYER_B_COLOR

        # Player indicator
        pygame.draw.circle(surface, indicator_color, (45, SELECTION_BAR_HEIGHT // 2), 15)

        pygame.draw.circle(surface, (255, 255, 255), (45, SELECTION_BAR_HEIGHT // 2), 15, width=2)

        # Text
        font = self.font

        # Prevent long custom messages from overflowing.
        while font.size(message)[0] > BOARD_WIDTH - 110 and font.get_height() > 16:
            font = pygame.font.SysFont("Arial", font.get_height() - 2, bold=True)

        text_surface = font.render(message, True, TEXT_COLOR)

        text_rect = text_surface.get_rect(center=(BOARD_WIDTH // 2 + 20, SELECTION_BAR_HEIGHT // 2))

        surface.blit(text_surface, text_rect)

    def _draw_disk(self, surface, center, radius, color):

        x, y = center

        # Shadow
        pygame.draw.circle(surface, (10, 20, 35), (x + 3, y + 5), radius)

        # Main disk
        pygame.draw.circle(surface, color, center, radius)

        # Subtle outer border
        pygame.draw.circle(surface, tuple(max(0, c - 45) for c in color), center, radius, width=3)

        # Small highlight
        pygame.draw.ellipse(
            surface,
            tuple(min(255, c + 55) for c in color),
            (x - radius * 0.55, y - radius * 0.65, radius * 0.85, radius * 0.40)
        )

    def reset(self):
        self.board = np.zeros((6, 7), dtype=np.int8)

        self.player_turn = 0

        self.latest_action = None
        self.latest_disk = None

        self.some_one_won = False
        self.winner = None
        self.winning_connection = None

        return self.get_observations()

    def get_winner(self):
        return self.winner

    def close(self):
        if self.window is not None or self.canvas is not None:
            pygame.quit()
            self.window = None
            self.canvas = None
            self.clock = None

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

if __name__ == '__main__':

    game = Connect4(render_mode=RenderMode.HUMAN)

    player_map = { 0 : "human", 1 : "human"}
    p = 0
    while not game.some_one_won and not game.is_draw():
        
        action = np.random.choice(game.get_legal_actions()) if player_map[p] == "random" else get_human_action(game)

        p = p + 1
        p = p % 2

        game.act(action)
        game.render()

    game.render()
    import time
    time.sleep(4)
    
    game.close()