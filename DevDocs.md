# Spiral Galaxies - Developer Documentation

### Core Data Models

#### `Cell` Class
```python
class Cell:
    def __init__(self, row, col)
```

Represents a single grid cell with the following attributes:
- `row`, `col`: Grid position (0 to GRID_SIZE-1)
- `walls`: Dictionary with keys `"top"`, `"bottom"`, `"left"`, `"right"` (boolean values)

The `walls` dictionary tracks which edges of the cell have boundaries drawn. Walls are syncd with adjacent cells (e.g., cell[1][1].walls["bottom"] is always equal to cell[2][1].walls["top"]).

#### `Star` Class
```python
class Star:
    def __init__(self, board_r, board_c)
```

Represents a star position in board coordinates:
- `r`, `c`: Position in board space (0 to GRID_SIZE)
- Board coordinates use half-integer values to represent positions between cells
- Examples: 
  - (2.5, 2.5) = center of cell [2][2]
  - (2.0, 2.0) = corner shared by cells [1][1], [1][2], [2][1], [2][2]
  - (2.0, 2.5) = edge between cells [1][2] and [2][2]

#### `GameState` Class
```python
class GameState:
    def __init__(self)
```

Manages game timing and solve state:
- `start_time`: Timestamp when current puzzle started
- `elapsed_time`: Current time elapsed in seconds
- `is_solved`: Boolean flag indicating if puzzle is solved
- `frozen_time`: Time when puzzle was solved (stops timer)

Methods:
- `reset_timer()`: Resets all timer values for new puzzle
- `update()`: Updates elapsed time or freezes it if solved
- `get_time_string()`: Returns formatted time as "MM:SS"


### Puzzle Generation

The puzzle generation system uses a symmetric region-growing algorithm to ensure all generated puzzles are valid and solvable.

#### `generate_valid_stars()`
Main function loop for puzzle generation, run's build_symmetric_puzzle until a valid star configuration is generated (one with more than 1 star)

#### `build_symmetric_puzzle()`
Core generation algorithm:
1. Randomly selects 3-7 star positions (not on boundaries, minimum 1.5 units apart)
2. Calls `grow_symmetric_regions()` to expand symmetric regions around each star
3. Validates that regions cover entire grid
4. Returns stars if successful, None otherwise

#### `grow_symmetric_regions(stars)`
Grows regions symmetrically around each star to partition the grid:

Algorithm:
1. Initialize each star's region with cells it touches (via `get_cells_touching_star()`)
2. For up to 1000 rounds:
   - Each star attempts to claim adjacent cell pairs
   - For each candidate cell adjacent to a star's region:
     - Calculate symmetric partner using `get_symmetric_cell()`
     - If both cell and partner are unassigned, claim both
3. Returns list of regions (one per star)

This algorithm is meant to be used in a loop since it is possible for it to fail to generate a valid partition after 1000 rounds,
requiring a seed reset

#### `get_cells_touching_star(star)`
Determines which grid cells a star position touches:
- Center position (r.5, c.5): 1 cell
- Corner position (r, c): up to 4 cells
- Edge position (r, c.5) or (r.5, c): 2 cells

Returns: List of (row, col) tuples

#### `get_symmetric_cell(cell, star)`
Calculates the 180-degree rotational partner of a cell around a star:
1. Converts cell position to board coordinates (r+0.5, c+0.5)
2. Applies rotation formula: (2\*star.r - cell_r, 2\*star.c - cell_c)
3. Converts back to grid coordinates
4. Returns partner if valid, None if out of bounds

#### `get_adjacent_cells(region)`
Returns all cells adjacent to any cell in the region that are not already in the region.

### Win Condition Validation

The win condition checker verifies that player-drawn walls create a valid puzzle solution.

#### `check_win()`
Main validation function. Checks four conditions:
1. Number of regions equals number of stars
2. Each region contains exactly one star
3. No region has internal walls
4. Each region is symmetric around its star

Returns: bool True if solved

#### `get_regions()`
Uses flood-fill algorithm to partition grid into regions based on walls:
1. Maintains visited array
2. For each unvisited cell, starts DFS traversal
3. DFS only crosses edges where walls are False
4. Each connected component becomes a region

Returns: List of regions, where each region is a list of (row, col) tuples

#### `find_star_in_region(region)`
Identifies which star belongs to a region:
1. For each star, determines which cells it touches
2. If any touched cell is in the region, this star belongs to it

Returns: the matching star or None

#### `is_symmetric_around_star(region, star)`
Validates 180-degree rotational symmetry:
1. For each cell in region:
   - Convert to board coordinates
   - Apply rotation around star center
   - Check if rotated position is also in region
Returns: bool True only if all cells have symmetric partners

#### `has_internal_walls(region)`
Checks for walls between cells that are both in the same region:
1. For each cell in region:
   - Check all four neighbors
   - If neighbor is in same region AND there's a wall between them, invalid
2. Returns True if any internal walls found

This prevents the puzzle solving when players draw unnecessary walls in addition to the ones needed for the solution.

### Grid Management

#### `initialize_grid()`
Creates a 5x5 grid with only boundary walls:
1. Creates Cell objects for each position
2. Sets boundary walls (top row, bottom row, left column, right column) to True
3. Every other wall should be False

#### `reset_grid()`
Clears all user-drawn walls while preserving boundary walls.

#### `new_puzzle()`
Generates a new puzzle and resets game state:
1. Calls `generate_valid_stars()`
2. Calls `reset_grid()` to clear walls
3. Calls `game_state.reset_timer()` to reset timer

### User Interface

#### Input Handling

**`toggle_wall(mouse_pos)`**
Handles wall drawing/erasing:
1. Converts mouse position to grid coordinates
2. Determines which edge of the cell is nearest (top/bottom/left/right)
3. If near edge (within 10 pixels) and not a boundary wall:
   - Toggles wall state
   - Synchronizes adjacent cell's corresponding wall
4. Boundary walls cannot be toggled


#### Graphics

**`draw_grid(win=False)`**
Renders the game grid:
1. Draws each cell as a light gray rectangle
2. Draws cell borders in dark gray
3. Draws walls as thick lines (green if `win=True`, black otherwise)
4. Walls are drawn with 4-pixel thickness

**`draw_stars()`**
Renders stars as yellow circles:
1. Converts board coordinates to screen coordinates
2. Draws 8-pixel radius circle at star position

**`draw_ui()`**
Renders UI elements:
1. Timer at top center (green "SOLVED!" text if solved)
2. Three buttons at bottom (New Puzzle, Clear Grid, Exit)


### Configuration Constants

- `GRID_SIZE = 5`: Number of cells per row/column
- `CELL_SIZE = 100`: Pixel size of each cell
- `MARGIN = 50`: Border around grid
- `BUTTON_HEIGHT = 50`: Height of UI buttons
- `BUTTON_MARGIN = 20`: Spacing around buttons
- `WIDTH`, `HEIGHT`: Window dimensions

### Coordinate Systems

Two coordinate systems are used:

**Grid Coordinates**: Integer (row, col) pairs from (0,0) to (4,4)
- Used for indexing the grid array
- Cell [r][c] occupies this discrete position

**Board Coordinates**: Floating-point (r, c) values from 0.0 to 5.0
- Used for star positions
- Cell centers: half-integers (0.5, 1.5, 2.5, 3.5, 4.5)
- Cell edges: one integer, one half-integer
- Cell corners: both integers
- Formula: board_coord = grid_coord + 0.5 (for cell centers)