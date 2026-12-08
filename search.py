from collections import deque
from copy import deepcopy
# from labyrinth import grid
import time
import visualise as show

actions = [
    (-1, 0), 
    (1, 0), 
    (0,-1), 
    (0,1)
]

class Position: 
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def to_tuple(self) -> tuple: 
        return (self.x,self.y)

    def __eq__(self, other):
        if not isinstance(other, Position):
            return NotImplemented
        return (self.x == other.x and self.y == other.y)

    def __add__(self, other): 

        if isinstance(other, Position):
            return Position(self.x + other.x, self.y + other.y)

        if isinstance(other, tuple):
            return Position(self.x + other[0], self.y + other[1])


class Labyrinth:
    def __init__(self, grid: list[list[int]] | list[int], n: int | None = None): 

        # self.grid is always list[list[int]]

        # Assign n 
        if n is None and isinstance(grid[0], list):
            n_rows = len(grid)
            n_cols = len(grid[0]) #TO-DO: Check that all rows are the same size

            if n_cols == n_rows: 
                self.n = n_cols

            #TO-DO: else: return error 
        else: 
            self.n = n 

        # Assign grid 
        if isinstance(grid[0], int): 
            matrix = []
            for i in range(0, len(grid), n): 
                matrix.append(grid[i:i+n])
            self.grid = matrix
        else: 
            self.grid = grid

        # nxn cells
        self.n_cells = self.n * self.n


    # Used to write value = labyrinth[pos]
    def __getitem__(self, pos: Position) -> int:
        return self.grid[pos.x][pos.y]

    # Used to write labyrinth[pos] = 2 
    def __setitem__(self, pos: Position, value: int) -> None:
        self.grid[pos.x][pos.y] = value


    def is_wall(self, pos: Position) -> bool: 
        return self.grid[pos.x][pos.y] == 1

    def is_inside(self, pos: Position) -> bool:
        return (0 <= pos.x < len(self.grid) and 0 <= pos.y < len(self.grid[pos.x]))


class State:
    # lab: Labyrinth = None

    def __init__(self, agent_position: Position, lab: Labyrinth):
        self.agent_position = agent_position 
        self.lab = lab

        # Only inisitalise labyrinth once
        # if State.lab == None:
        #    State.lab = lab

    # define comparison of two states
    def __eq__(self, other):
        # sanity check whether other is a State object 
        if not isinstance(other, State):
            return NotImplemented
        return (self.agent_position == other.agent_position)

    # TO DO: remove is_goal and use operator overloading instead
    # def is_goal(self, goal: Position) -> bool:
    #    return self.agent_position == goal

    
def transition(current_state: State, action: tuple) -> State:

    newPos = Position(current_state.agent_position.x + action[0], current_state.agent_position.y + action[1])

    if current_state.lab.is_inside(newPos):
        if current_state.lab.is_wall(newPos): 
            return None
        else: 
            return State(newPos, current_state.lab)
    else: 
        return None

## Search Algorithms

class Search: 
    def __init__(self, start: Position, goal: Position, labyrinth: Labyrinth):
        self.start_state = State(start, labyrinth)
        self.goal_state = State(goal, labyrinth)
        self.labyrinth = labyrinth 

    @staticmethod
    def BFS(start: Position | list[Position], goal: Position | list[Position], labyrinth: Labyrinth) -> bool: 
        queue = deque()

        # Turn start and goal into a list if not already given as such 
        starts = [start] if isinstance(start, Position) else start
        goals = [goal] if isinstance(goal, Position) else goal


        # Store only coordinate tuples for the path reconstruction
        previous = {}

        # Add all start states to queue 
        for start in starts:

           start_state = State(start, labyrinth)

           queue.append(start_state)

           # Set predecessor of all starting states to None
           previous[start_state.agent_position.to_tuple()] = None

        goal_states = []
        for goal in goals: 
            goal_states.append(State(goal, labyrinth))

        previous_position = None

        while queue: 
            state = queue.popleft()
            if state in goal_states:
                return True

            for action in actions: 

                newState = transition(state, action)

                if newState: 

                    newStateCoord = newState.agent_position.to_tuple()

                    if newStateCoord not in previous:
                        previous[newStateCoord] = state.agent_position.to_tuple()
                        queue.append(newState)
        return False

    def DFS(self): 
        stack = []

        stack.append(self.start_state)

        previous = {self.start_state.agent_position.to_tuple(): None}
    
        previous_position = None

        while stack: 
            state = stack.pop()
            if state == self.goal_state: 
                return True

            state_coordinates = state.agent_position.to_tuple()

            for action in actions:
                new_state = transition(state, action)

                if new_state:
                    new_state_coordinates = new_state.agent_position.to_tuple()

                    if new_state_coordinates not in previous:
                        previous[new_state_coordinates] = state_coordinates
                        stack.append(new_state)

        return False


    def is_cycle(self, state: State): 
        pass

    def DLS(self, limit: int): 

        depth = 0 

        current_path = []

        stack = [] 

        stack.append(self.start_state)

        result = False

        while stack: 
            state = stack.pop()
            if state is self.goal_state: 
                return state
            # Cut off
            if depth > limit: 
                return False
            elif not self.is_cycle(state):

                # Append all children 
                for action in actions:
                    new_state = transition(state, action)

                    if new_state:
                        new_state_coordinates = new_state.agent_position.to_tuple()
    
                        if new_state_coordinates not in current_path:
                            stack.append(new_state)
        return result




def flood_fill_helper(position: Position, labyrinth: Labyrinth): 
    from labyrinth import coord_to_index

    # 0: Empty 
    # 1: Wall
    # 2: Filled

    # Try all directions 
    for dir in actions: 

        new_position = position + dir

        # bound check 
        if not labyrinth.is_inside(new_position):
            continue

        if labyrinth[new_position] == 1 or labyrinth[new_position] == 2: 
            continue 
        if labyrinth[new_position] == 0: 
            labyrinth[new_position] = 2
            flood_fill_helper(new_position, labyrinth)
        
def flood_fill(start: Position, labyrinth: Labyrinth) -> Labyrinth: 

    # TO-DO: [SANITY CHECK] start is inside and empty

    labyrinth_copy = deepcopy(labyrinth)
    curr_position = start 

    labyrinth_copy[start] = 2 # Fill current position
    flood_fill_helper(start, labyrinth_copy)

    return labyrinth_copy

