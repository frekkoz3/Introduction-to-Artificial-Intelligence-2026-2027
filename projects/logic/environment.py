from enum import Enum, IntEnum
import numpy as np
import pygame

Task = Enum('Task', [('PLANNING', 0), ('LOCALIZATION', 1), ('MAPPING', 2)])
Action = IntEnum('Action', [('UP', 0), ('DOWN', 1), ('LEFT', 2), ('RIGHT', 3)])
RenderMode = Enum('RenderMode', [('HUMAN', "human"), ('RGB_ARRAY', "rgb_array")])

CELL_SIZE = 35
WALL_COLOR = (65, 68, 75)
TILE_COLOR = (235, 235, 235)
GRID_COLOR = (155, 155, 155)
DOT_COLOR = (255, 205, 40)
UNKNOWN_COLOR = (160, 160, 160)
RED = (220, 65, 65)
GREEN = (65, 180, 95)

class GridWorld:
    """
    Fixed-layout Grid World for performing planning, localization and mapping with logic.
    
    The main interface to use:
        -> env.perceive()
        -> env.act(action)
    
    Look at the signature of env.perceive() and env.act() to understand better the interface.

    Actions:
        0 = UP
        1 = DOWN
        2 = LEFT
        3 = RIGHT
    """

    metadata = {"render_modes": ["human", "rgb_array"], "render_fps": 50}

    def __init__(self, task : Task = Task.PLANNING, render_mode : RenderMode = RenderMode.HUMAN):
        self.task = task
        self.render_mode = render_mode
        self.cell_size = CELL_SIZE
        if task == Task.PLANNING:
            self._init_planning()
        elif task == Task.LOCALIZATION:
            self._init_localization()
        elif task == Task.MAPPING:
            self._init_mapping()
        self.position = self.starting_position
        self.window = None
        self.canvas = None
        self.clock = None
        self._setup_window()

    def _init_planning(self):
        """
        Internal module to initialize the system in order to provide an 
        environment where to perform the planning task with logic (using pyZ3).
        """
        self.layout = [
        #0123456789ABCDE   (x)  
        ".#.###.#.#.#.#.",  # 0
        "...#...#...#.#.",  # 1
        ".#.#.#.#.#...#.",  # 2
        "...#.#.#.#.#.#.",  # 3   
        ".#.#.#...#.....",  # 4 
        ".....#.##...#..",  # 5
        ]
        self.grid_width = 15
        self.grid_height = 6
        self.starting_position = (0, 0)
        self.goal_position = (14, 5)
        self.walls = set()
        self.tiles = set()
        for y, row in enumerate(self.layout):
            for x, ch in enumerate(row):
                if ch == "#":
                    self.walls.add((x, y))
                else:
                    self.tiles.add((x, y))
        self.map = [[0 if self.layout[y][x] == '.' else 1 for x in range (self.grid_width)] for y in range (self.grid_height)]
        return

    def _init_localization(self):
        """
        Internal module to initialize the system in order to provide an 
        environment where to perform the localization task with logic (using pyZ3).
        """
        self.layout = [
        #0123456789ABCDE   (x)  
        "###############",  # 0
        "#..#.#.#...#..#",  # 1
        "#..#.....#.#..#",  # 2
        "#....#.#.#.#..#",  # 3   
        "#..#...#.#....#",  # 4 
        "###############",  # 5
        ]
        self.grid_width = 15
        self.grid_height = 6
        self.starting_position = (7, 2) # this is the position to find in the end
        self.goal_position = (14, 5) # no real goal position in the localization task
        self.walls = set()
        self.tiles = set()
        for y, row in enumerate(self.layout):
            for x, ch in enumerate(row):
                if ch == "#":
                    self.walls.add((x, y))
                else:
                    self.tiles.add((x, y))
        self.map = [[0 if self.layout[y][x] == '.' else 1 for x in range (self.grid_width)] for y in range (self.grid_height)]
        return

    def _init_mapping(self):
        """
        Internal module to initialize the system in order to provide an 
        environment where to perform the mapping task with logic (using pyZ3).
        Here we assume to know the initial position.
        """
        self.layout = [
        #0123456789ABCDE   (x)  
        "###############",  # 0
        "#..#.#.#......#",  # 1
        "#..#.....#.#..#",  # 2
        "#....#.#.#.#..#",  # 3   
        "#..#...#.#.#..#",  # 4 
        "###############",  # 5
        ]
        self.grid_width = 15
        self.grid_height = 6
        self.starting_position = (1, 1) # we know where we start
        self.goal_position = (14, 5) # no real goal position in the mapping task
        self.walls = set()
        self.tiles = set()
        for y, row in enumerate(self.layout):
            for x, ch in enumerate(row):
                if ch == "#":
                    self.walls.add((x, y))
                else:
                    self.tiles.add((x, y))
        self.map = [[0 if self.layout[y][x] == '.' else 1 for x in range (self.grid_width)] for y in range (self.grid_height)]
        return

    def _legal(self, position : tuple[int, int] | None = None, action : Action = Action.LEFT):
        """
        Internal helper to find out if an action is legal or not wrt position provided.
        If position is None, return if the action is legal wrt the actual internal position.
        """
        position = self.position if position is None else position
        x, y = position
        movements = {
                        Action.LEFT : (x - 1, y),
                        Action.UP : (x, y -1),
                        Action.RIGHT : (x + 1, y),
                        Action.DOWN : (x, y +1)
                    }
        n_pos = movements[action]
        nx, ny = n_pos
        return  not((nx < 0) or (nx >= self.grid_width) or (ny < 0) or (ny >= self.grid_height)) and (n_pos in self.tiles)

    def perceive(self, position : tuple[int, int] | None = None):
        """
        Returns the von neuman neighborhood (radius 1) of the position required.
        If position is None, returns the von neuman neighborhood of the actual internal position.
        The neighborhood is returned in the format:
        0. UP
        1. DOWN
        2. LEFT
        3. RIGHT

        The possible values are:
        -1 : Illegal cell
         0 : Free cell
         1 : Wall cell 
        """
        neighborhood = []
        position = self.position if position is None else position
        x, y = position
        movements = {   
                        Action.UP : (x, y -1),
                        Action.DOWN : (x, y +1),
                        Action.LEFT : (x - 1, y),
                        Action.RIGHT : (x + 1, y),
                    }
        for movement in movements:
            nx, ny = movements[movement]
            if not (0 <= nx < self.grid_width and
                0 <= ny < self.grid_height):
                neighborhood.append(-1)

            elif (nx, ny) in self.walls:
                neighborhood.append(1)

            else:
                neighborhood.append(0)

        return neighborhood

    def act(self, action : Action = Action.LEFT):
        """
        Perform given action in the environment.
        Return False if the action is illegal.
        """
        x, y = self.position
        movements = {
                        Action.LEFT : (x - 1, y),
                        Action.UP : (x, y -1),
                        Action.RIGHT : (x + 1, y),
                        Action.DOWN : (x, y +1)
                    }
        if self._legal(action=action):
            self.position = movements[action]
            return True
        else:
            return False

    def get_observation(self):
        """
        Not really used by logic search, but implemented as usual.
        Look at the signature of self.perceive() for the LOCALIZATION
        and MAPPING tasks.
        """
        if self.task == Task.PLANNING:
            return {
                    'starting_position' : self.starting_position,
                    'walls' : self.walls,
                    'tiles' : self.tiles
                    }
        if self.task == Task.LOCALIZATION:
            return self.perceive()
        if self.task == Task.MAPPING:
            return self.perceive()

    def is_goal(self):
        """
        Valid only for the PLANNING task.
        """
        return self.position == self.goal_position

    def reset(self, task: None | Task = None):
        self.task = self.task if task is None else task

        if self.task == Task.PLANNING:
            self._init_planning()
        elif self.task == Task.LOCALIZATION:
            self._init_localization()
        elif self.task == Task.MAPPING:
            self._init_mapping()

        self.position = self.starting_position
        return self.get_observation()

    # Pygame Backbone for Visualization
    def _setup_window(self):
        if not pygame.get_init():
            pygame.init()
        if not pygame.display.get_init():
            pygame.display.init()
        if not pygame.font.get_init():
            pygame.font.init()

        width = self.grid_width * self.cell_size
        height = self.grid_height * self.cell_size

        if self.render_mode == RenderMode.HUMAN:
            if self.window is None:
                self.window = pygame.display.set_mode((width, height))
                pygame.display.set_caption(f"Taxi Search World - {self.task}")
                self.clock = pygame.time.Clock()
        else:
            if self.canvas is None:
                self.canvas = pygame.Surface((width, height))

    def _render_frame(self, possible_positions : list[tuple[int, int]] | None = None, known_map : list[list[int]] | None = None):
        """
        Minimal rendering function.
        Based on the task that we are solving.

        If the task is PLANNING, no further arguments are required.

        If the task if LOCALIZATION, the list of possible positions are required.

        If the task is MAPPING, the proposed grid (list[list[int]]]) is required,
        following the format : -1 for unknown tiles, 0 for free tiles, 1 for walls.
        """
        surface = self.window if self.render_mode == RenderMode.HUMAN else self.canvas
        surface.fill((245, 245, 245))

        positions = possible_positions if self.task == Task.LOCALIZATION else [self.position]
        if (possible_positions is None) and (self.task == Task.LOCALIZATION):
            raise TypeError("Rendering in LOCALIZATION task requires list of possible locations provided in the format [(x, y)]")
        
        map = known_map if self.task == Task.MAPPING else self.map
        if (known_map is None) and (self.task == Task.MAPPING):
            raise TypeError("Rendering in MAPPING task requires grid of possible values provided in the format [[-1, 0, 1 ...]]")

        cs = self.cell_size

        # Draw roads and walls.
        for y, row in enumerate(map):
            for x, ch in enumerate(row):
                rect = (x * cs, y * cs, cs, cs)

                if map[y][x] == 1:
                    color = WALL_COLOR
                elif map[y][x] == 0:
                    color = TILE_COLOR
                else:
                    color = UNKNOWN_COLOR

                pygame.draw.rect(surface, color, rect)
                pygame.draw.rect(surface, (190, 190, 190), rect, width=1)

        # Draw starting and arrival position
        sx, sy = self.starting_position
        s_rect = (sx * cs, sy * cs, cs, cs)
        pygame.draw.rect(surface, GREEN, s_rect)

        if self.task == Task.PLANNING:
            gx, gy = self.goal_position
            g_rect = (gx * cs, gy * cs, cs, cs)
            pygame.draw.rect(surface, RED, g_rect)                       

        for position in positions:
            # Draw actual position of the dot
            x, y = position
            inset = max(2, cs // 4)
            rect = (
                x * cs + inset,
                y * cs + inset,
                cs - 2 * inset,
                cs - 2 * inset,
            )
            pygame.draw.rect(surface, DOT_COLOR, rect)          
                
        return np.transpose(
            pygame.surfarray.array3d(surface),
            (1, 0, 2),
        ).astype(np.uint8)

    def render(self, possible_positions : list[tuple[int, int]] | None = None, known_map : list[list[int]] | None = None):
        """
        Minimal rendering function.
        Based on the task that we are solving.

        If the task is PLANNING, no further arguments are required.

        If the task if LOCALIZATION, the list of possible positions are required.

        If the task is MAPPING, the proposed grid (list[list[int]]) is required,
        following the format : -1 for unknown tiles, 0 for free tiles, 1 for walls.
        """
        if self.render_mode == RenderMode.HUMAN:
            self._render_frame(possible_positions, known_map)
            pygame.display.flip()
            self.clock.tick(self.metadata["render_fps"])
            return True

        return self._render_frame(possible_positions, known_map)

    def close(self):
        if self.window is not None or self.canvas is not None:
            pygame.quit()
            self.window = None
            self.canvas = None
            self.clock = None

    def get_initial_information(self):
        """
        Returns the initial information available to the agent
        for the current task.

        Information is task-dependent:
            PLANNING: complete map, initial position, goal position.
            LOCALIZATION: complete map.
            MAPPING: initial position and grid dimensions.
        """
        if self.task == Task.PLANNING:
            return {
                    'starting_position' : self.starting_position,
                    'goal_position' : self.goal_position,
                    'walls' : self.walls,
                    'tiles' : self.tiles,
                    'map' :  [row.copy() for row in self.map]
                    }
        if self.task == Task.LOCALIZATION:
            return {
                    'map' :  [row.copy() for row in self.map]
                    }
        if self.task == Task.MAPPING:
            return {
                    'starting_position' : self.starting_position,
                    'grid_width' : self.grid_width,
                    'grid_height' : self.grid_height
                    }

if __name__ == '__main__':

    time_steps_to_visualize = 100

    import random 
    # PLANNING ENVIRONMENT
    env = GridWorld(task=Task.PLANNING)
    c = 0
    while c < time_steps_to_visualize:
        env.render()
        env.act(random.randint(0, 3))
        c += 1
    env.close()

    # LOCALIZATION ENVIRONMENT
    env = GridWorld(task=Task.LOCALIZATION)

    possible_positions=[(2, 2), (3, 3), (4, 4)] # random possible location
    
    c = 0
    while c < time_steps_to_visualize:
        env.render(possible_positions=possible_positions) 
        c += 1
    env.close()

    # MAPPING ENVIRONMENT
    env = GridWorld(task=Task.MAPPING)

    known_map = [[-1 for _ in range (15)] for _ in range (6)] # random known map
    known_map[0][0] = 1
    known_map[1][0] = 1
    known_map[1][1] = 0

    c=0
    while c < time_steps_to_visualize:
        env.render(known_map=known_map)
        c += 1
    env.close()