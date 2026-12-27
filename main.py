import pygame
import sys
import time
import random


# Config
GRID_SIZE = 5
CELL_SIZE = 100
MARGIN = 50
BUTTON_HEIGHT = 50
BUTTON_MARGIN = 20
WIDTH = GRID_SIZE * CELL_SIZE + 2 * MARGIN
HEIGHT = WIDTH + BUTTON_HEIGHT + BUTTON_MARGIN * 2

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Spiral Galaxies")
clock = pygame.time.Clock()

# Fonts
font = pygame.font.Font(None, 36)
small_font = pygame.font.Font(None, 28)


class Button:
    '''Button class that changes color when hovered'''
    def __init__(self, x, y, width, height, text, color=(100, 100, 200)):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.hover_color = (120, 120, 220)
        self.is_hovered = False
    
    def draw(self, surface):
        color = self.hover_color if self.is_hovered else self.color
        pygame.draw.rect(surface, color, self.rect, border_radius=8)
        pygame.draw.rect(surface, (50, 50, 50), self.rect, 2, border_radius=8)
        
        text_surface = small_font.render(self.text, True, (255, 255, 255))
        text_rect = text_surface.get_rect(center=self.rect.center)
        surface.blit(text_surface, text_rect)
    
    def check_hover(self, pos):
        self.is_hovered = self.rect.collidepoint(pos)
    
    def is_clicked(self, pos):
        return self.rect.collidepoint(pos)


class GameState:
    '''Stores GameState variables: Time and Solved State '''
    def __init__(self):
        self.start_time = time.time()
        self.elapsed_time = 0
        self.is_solved = False
        self.frozen_time = None
    
    def reset_timer(self):
        self.start_time = time.time()
        self.elapsed_time = 0
        self.is_solved = False
        self.frozen_time = None
    
    def update(self):
        if not self.is_solved:
            self.elapsed_time = time.time() - self.start_time
        elif self.frozen_time is None:
            self.frozen_time = self.elapsed_time
    
    def get_time_string(self):
        display_time = self.frozen_time if self.frozen_time else self.elapsed_time
        minutes = int(display_time // 60)
        seconds = int(display_time % 60)
        return f"{minutes:02d}:{seconds:02d}"

# Initialization
game_state = GameState()

# Create buttons
button_width = 120
button_spacing = 10
total_button_width = button_width * 3 + button_spacing * 2
button_y = WIDTH + BUTTON_MARGIN
button_start_x = (WIDTH - total_button_width) // 2

new_puzzle_button = Button(button_start_x, button_y, button_width, BUTTON_HEIGHT, 
                           "New Puzzle", (80, 150, 80))
clear_button = Button(button_start_x + button_width + button_spacing, button_y, 
                     button_width, BUTTON_HEIGHT, "Clear Grid", (200, 100, 80))
exit_button = Button(button_start_x + (button_width + button_spacing) * 2, button_y, 
                    button_width, BUTTON_HEIGHT, "Exit", (200, 80, 80))

buttons = [new_puzzle_button, clear_button, exit_button]

# -Button functions
def reset_grid():
    '''Clear all user-drawn walls while keeping boundary walls.'''
    for r in range(GRID_SIZE):
        for c in range(GRID_SIZE):
            cell = grid[r][c]
            # Reset all walls to False
            cell.walls = {"top": False, "bottom": False, "left": False, "right": False}
            
            #Re-add boundary walls
            if r == 0:
                cell.walls["top"] = True
            if r == GRID_SIZE - 1:
                cell.walls["bottom"] = True
            if c == 0:
                cell.walls["left"] = True
            if c == GRID_SIZE - 1:
                cell.walls["right"] = True

def new_puzzle():
    '''Generates a new puzzle and resets everything.'''
    global stars

    stars = generate_valid_stars()
    reset_grid()
    game_state.reset_timer()

def draw_ui():
    '''Draw timer and buttons.'''
    timer_text = game_state.get_time_string()
    if game_state.is_solved:
        timer_surface = font.render(f"SOLVED! Time: {timer_text}", True, (0, 150, 0))
    else:
        timer_surface = font.render(f"Time: {timer_text}", True, (50, 50, 50))
    
    timer_rect = timer_surface.get_rect(center=(WIDTH // 2, 25))
    screen.blit(timer_surface, timer_rect)
    
    for button in buttons:
        button.draw(screen)

# Data Classes
class Cell:
    '''Representation of each cell in the grid, contains coordinates, contained stars and wallstates'''
    def __init__(self, row, col):
        self.row = row
        self.col = col
        self.walls = {"top": False, "bottom": False, "left": False, "right": False}

class Star:
    def __init__(self, board_r, board_c):
        self.r = board_r  # rotation center row in board space
        self.c = board_c  # rotation center col in board space


grid = [[Cell(r, c) for c in range(GRID_SIZE)] for r in range(GRID_SIZE)]
for r in range(GRID_SIZE):
    for c in range(GRID_SIZE):
        cell = grid[r][c]
        if r == 0:
            cell.walls["top"] = True
        if r == GRID_SIZE-1:
            cell.walls["bottom"] = True
        if c == 0:
            cell.walls["left"] = True
        if c == GRID_SIZE-1:
            cell.walls["right"] = True

# Test 1
#stars = [Star(1.5, 0.5),Star(2,2),Star(1,3.5),Star(0.5,4.5),Star(4.5,0.5),Star(4,1.5),Star(3.5,4)]


def generate_valid_stars():
    '''
    Generate a valid arrangement of stars by tunning build_symmetric_puzzle until a valid configuration is generated.
    '''
    while True:
        stars = build_symmetric_galaxy()
        if stars and len(stars) >= 2:
            return stars

def build_symmetric_galaxy():
    '''
    Builds galaxy by growing multiple symmetric regions at once.
    '''
    num_stars = random.randint(3, 7)
    
    # Choose random star positions (not on boundaries)
    stars = []
    star_positions = set()
    
    attempts = 0
    while len(stars) < num_stars and attempts < 500:
        attempts += 1
        
        # Generate random position
        r = random.choice([0.5, 1, 1.5, 2, 2.5, 3, 3.5, 4, 4.5])
        c = random.choice([0.5, 1, 1.5, 2, 2.5, 3, 3.5, 4, 4.5])
        
        # Check if valid (not on boundary)
        if r == 0 or r == GRID_SIZE or c == 0 or c == GRID_SIZE:
            continue
        
        # Check if too close to existing stars
        if (r, c) in star_positions:
            continue
        
        too_close = False
        for existing_r, existing_c in star_positions:
            if abs(r - existing_r) < 1.5 and abs(c - existing_c) < 1.5:
                too_close = True
                break
        
        if not too_close:
            stars.append(Star(r, c))
            star_positions.add((r, c))
    
    if len(stars) < 2:
        return None
    
    regions = grow_symmetric_regions(stars)
    
    # Check if regions cover entire grid
    all_cells = set()
    for region in regions:
        all_cells.update(region)
    
    if len(all_cells) == GRID_SIZE * GRID_SIZE:
        return stars
    
    return None


def grow_symmetric_regions(stars):
    '''
    Grow regions symmetrically around each star to fill the grid.
    '''
    # Track which cells belong to which star
    regions = {i: set() for i in range(len(stars))}
    assigned = set()
    
    # Initialize: assign seed cells to each star
    for i, star in enumerate(stars):
        seed_cells = get_cells_touching_star(star)
        for cell in seed_cells:
            if cell not in assigned:
                regions[i].add(cell)
                assigned.add(cell)
    
    # Growth rounds: each star tries to claim symmetric pairs
    max_rounds = 1000
    for round_num in range(max_rounds):
        if len(assigned) == GRID_SIZE * GRID_SIZE:
            break
        
        # Shuffle order to add randomness
        star_order = list(range(len(stars)))
        random.shuffle(star_order)
        
        growth_happened = False
        
        for i in star_order:
            star = stars[i]
            region = regions[i]
            
            # Find candidate cells adjacent to current region
            candidates = get_adjacent_cells(region)
            candidates = [c for c in candidates if c not in assigned]
            
            if not candidates:
                continue
            
            # Try to add a symmetric pair
            random.shuffle(candidates)
            for cell in candidates:
                if cell in assigned:
                    continue
                
                # Get the symmetric partner
                partner = get_symmetric_cell(cell, star)
                
                # Check if partner is valid and unassigned
                if partner and partner not in assigned:
                    # Both cells available - claim both!
                    regions[i].add(cell)
                    regions[i].add(partner)
                    assigned.add(cell)
                    assigned.add(partner)
                    growth_happened = True
                    break
        
        if not growth_happened:
            break
    
    return [list(regions[i]) for i in range(len(stars))]


def get_cells_touching_star(star):
    '''Get all grid cells that touch a star position.'''
    cells = []
    r, c = star.r, star.c
    
    # Center position (r.5, c.5)
    if r % 1 == 0.5 and c % 1 == 0.5:
        cells.append((int(r - 0.5), int(c - 0.5)))
    
    # Corner position (r, c)
    elif r % 1 == 0 and c % 1 == 0:
        r_int, c_int = int(r), int(c)
        for dr, dc in [(-1, -1), (-1, 0), (0, -1), (0, 0)]:
            nr, nc = r_int + dr, c_int + dc
            if 0 <= nr < GRID_SIZE and 0 <= nc < GRID_SIZE:
                cells.append((nr, nc))
    
    # Vertical edge (r, c.5)
    elif r % 1 == 0 and c % 1 == 0.5:
        r_int, c_int = int(r), int(c - 0.5)
        for dr in [-1, 0]:
            nr = r_int + dr
            if 0 <= nr < GRID_SIZE:
                cells.append((nr, c_int))
    
    # Horizontal edge (r.5, c)
    elif r % 1 == 0.5 and c % 1 == 0:
        r_int, c_int = int(r - 0.5), int(c)
        for dc in [-1, 0]:
            nc = c_int + dc
            if 0 <= nc < GRID_SIZE:
                cells.append((r_int, nc))
    
    return cells


def get_adjacent_cells(region):
    '''Get all cells adjacent to a region.'''
    adjacent = set()
    for r, c in region:
        for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nr, nc = r + dr, c + dc
            if 0 <= nr < GRID_SIZE and 0 <= nc < GRID_SIZE:
                if (nr, nc) not in region:
                    adjacent.add((nr, nc))
    return list(adjacent)


def get_symmetric_cell(cell, star):
    '''Get the 180° rotated partner cell around a star.'''
    r, c = cell
    
    # Cell center in board coordinates
    cell_r = r + 0.5
    cell_c = c + 0.5
    
    # Rotate 180° around star
    rotated_r = 2 * star.r - cell_r
    rotated_c = 2 * star.c - cell_c
    
    # Convert back to grid coordinates
    partner_r = int(rotated_r - 0.5)
    partner_c = int(rotated_c - 0.5)
    
    # Check if valid
    if 0 <= partner_r < GRID_SIZE and 0 <= partner_c < GRID_SIZE:
        return (partner_r, partner_c)
    
    return None



# Graphics
def draw_stars():
    for star in stars:
        x = MARGIN + star.c * CELL_SIZE
        y = MARGIN + star.r * CELL_SIZE
        pygame.draw.circle(screen, (255, 200, 0), (int(x), int(y)), 8)

def draw_grid(win=False):
    for r in range(GRID_SIZE):
        for c in range(GRID_SIZE):
            x = MARGIN + c * CELL_SIZE
            y = MARGIN + r * CELL_SIZE
            cell = grid[r][c]

            pygame.draw.rect(screen, (240, 240, 240), (x, y, CELL_SIZE, CELL_SIZE))
            pygame.draw.rect(screen, (180, 180, 180), (x, y, CELL_SIZE, CELL_SIZE), 1)

            color = (0, 200, 0) if win else (0, 0, 0)

            if cell.walls["top"]:
                pygame.draw.line(screen, color, (x, y), (x + CELL_SIZE, y), 4)
            if cell.walls["bottom"]:
                pygame.draw.line(screen, color, (x, y + CELL_SIZE), (x + CELL_SIZE, y + CELL_SIZE), 4)
            if cell.walls["left"]:
                pygame.draw.line(screen, color, (x, y), (x, y + CELL_SIZE), 4)
            if cell.walls["right"]:
                pygame.draw.line(screen, color, (x + CELL_SIZE, y), (x + CELL_SIZE, y + CELL_SIZE), 4)


# Input
def toggle_wall(mouse_pos):
    mx, my = mouse_pos
    
    # Only allow wall toggling in grid area
    if my < MARGIN or my > MARGIN + GRID_SIZE * CELL_SIZE:
        return

    for r in range(GRID_SIZE):
        for c in range(GRID_SIZE):
            x = MARGIN + c * CELL_SIZE
            y = MARGIN + r * CELL_SIZE

            if x <= mx <= x + CELL_SIZE and y <= my <= y + CELL_SIZE:
                dx = mx - x
                dy = my - y
                cell = grid[r][c]

                # Don't toggle boundary walls
                if dy < 10 and not (r == 0):
                    cell.walls["top"] ^= True
                    if r > 0:
                        grid[r-1][c].walls["bottom"] = cell.walls["top"]
                elif dy > CELL_SIZE - 10 and not (r == GRID_SIZE - 1):
                    cell.walls["bottom"] ^= True
                    if r < GRID_SIZE - 1:
                        grid[r+1][c].walls["top"] = cell.walls["bottom"]
                elif dx < 10 and not (c == 0):
                    cell.walls["left"] ^= True
                    if c > 0:
                        grid[r][c-1].walls["right"] = cell.walls["left"]
                elif dx > CELL_SIZE - 10 and not (c < GRID_SIZE - 1):
                    cell.walls["right"] ^= True
                    if c < GRID_SIZE - 1:
                        grid[r][c+1].walls["left"] = cell.walls["right"]


# Win Logic
def get_regions():
    visited = [[False]*GRID_SIZE for _ in range(GRID_SIZE)]
    regions = []

    for r in range(GRID_SIZE):
        for c in range(GRID_SIZE):
            if visited[r][c]:
                continue

            stack = [(r, c)]
            visited[r][c] = True
            region = []

            while stack:
                cr, cc = stack.pop()
                region.append((cr, cc))
                cell = grid[cr][cc]

                if cr > 0 and not cell.walls["top"] and not visited[cr-1][cc]:
                    visited[cr-1][cc] = True
                    stack.append((cr-1, cc))
                if cr < GRID_SIZE-1 and not cell.walls["bottom"] and not visited[cr+1][cc]:
                    visited[cr+1][cc] = True
                    stack.append((cr+1, cc))
                if cc > 0 and not cell.walls["left"] and not visited[cr][cc-1]:
                    visited[cr][cc-1] = True
                    stack.append((cr, cc-1))
                if cc < GRID_SIZE-1 and not cell.walls["right"] and not visited[cr][cc+1]:
                    visited[cr][cc+1] = True
                    stack.append((cr, cc+1))

            regions.append(region)

    return regions

def is_symmetric(region, center):
    sr, sc = center
    region_set = set(region)

    for r, c in region:
        rr = 2*sr - r
        cc = 2*sc - c
        if (rr, cc) not in region_set:
            return False
    return True


def find_star_in_region(region):
    '''
    Find which star belongs to a region.
    A star "belongs" to a region if any of the cells it touches are in that region.
    '''
    region_set = set(region)
    
    for star in stars:
        # Determine which cells this star touches based on its position
        # Star is at (star.r, star.c) in board coordinates
        touched_cells = []
        
        # If star is at a cell center (e.g., 2.5, 2.5), it's in one cell
        if star.r % 1 == 0.5 and star.c % 1 == 0.5:
            cell_r = int(star.r - 0.5)
            cell_c = int(star.c - 0.5)
            touched_cells = [(cell_r, cell_c)]
        
        # If star is at a corner (e.g., 2.0, 2.0), it touches four cells
        elif star.r % 1 == 0 and star.c % 1 == 0:
            # Corner touches 4 cells (if they exist)
            r_int = int(star.r)
            c_int = int(star.c)
            for dr, dc in [(-1, -1), (-1, 0), (0, -1), (0, 0)]:
                nr, nc = r_int + dr, c_int + dc
                if 0 <= nr < GRID_SIZE and 0 <= nc < GRID_SIZE:
                    touched_cells.append((nr, nc))
        
        # If star is on a vertical edge (e.g., 2.0, 2.5), it touches two cells
        elif star.r % 1 == 0 and star.c % 1 == 0.5:
            r_int = int(star.r)
            c_int = int(star.c - 0.5)
            for dr in [-1, 0]:
                nr = r_int + dr
                if 0 <= nr < GRID_SIZE:
                    touched_cells.append((nr, c_int))
        
        # If star is on a horizontal edge (e.g., 2.5, 2.0), it touches two cells
        elif star.r % 1 == 0.5 and star.c % 1 == 0:
            r_int = int(star.r - 0.5)
            c_int = int(star.c)
            for dc in [-1, 0]:
                nc = c_int + dc
                if 0 <= nc < GRID_SIZE:
                    touched_cells.append((r_int, nc))
        
        # Check if any touched cell is in this region
        for cell in touched_cells:
            if cell in region_set:
                return star
    
    return None



def has_internal_walls(region):
    '''
    Check if a region has any walls between cells that are both in the region.
    Internal walls shouldn't exist - walls should only be on region boundaries.
    '''
    region_set = set(region)
    
    for r, c in region:
        cell = grid[r][c]
        
        # Check each direction - if there's a wall AND the neighbor is in the same region,
        # that's an internal wall
        if r > 0 and (r-1, c) in region_set:
            if cell.walls["top"]:
                return True
        
        if r < GRID_SIZE-1 and (r+1, c) in region_set:
            if cell.walls["bottom"]:
                return True
        
        if c > 0 and (r, c-1) in region_set:
            if cell.walls["left"]:
                return True
        
        if c < GRID_SIZE-1 and (r, c+1) in region_set:
            if cell.walls["right"]:
                return True
    
    return False


def check_win():
    '''
    Check if puzzle is solved:
    1. Each region contains exactly one star
    2. Each region is rotationally symmetric around its star
    3. All cells are in a region
    4. No internal walls within regions
    '''
    regions = get_regions()
    
    # Check 1: There must be exactly as many regions as stars
    if len(regions) != len(stars):
        return False
    
    # Check 2: Each region must contain exactly one star and be symmetric around that star
    matched_stars = set()
    
    for region in regions:
        # Check for internal walls first
        if has_internal_walls(region):
            return False
        
        star = find_star_in_region(region)
        
        # Must have exactly one star per region
        if star is None:
            return False
        
        # No star should be in multiple regions
        if star in matched_stars:
            return False
        
        matched_stars.add(star)
        
        # Check 3: Region must be rotationally symmetric around this star
        if not is_symmetric_around_star(region, star):
            return False
    
    # Check 4: All stars must be matched
    if len(matched_stars) != len(stars):
        return False
    
    return True


def is_symmetric_around_star(region, star):
    '''
    Check if a region is rotationally symmetric around a star's center.
    Star center is at (star.r, star.c) in board coordinates.
    Region cells are at (r, c) in grid coordinates.
    Cell (r, c) has its center at (r+0.5, c+0.5) in board coordinates.
    '''
    region_set = set(region)
    
    for r, c in region:
        # Cell center in board coordinates
        cell_r = r + 0.5
        cell_c = c + 0.5
        
        # Rotate 180° around star center
        rotated_r = 2 * star.r - cell_r
        rotated_c = 2 * star.c - cell_c
        
        # Convert back to grid coordinates
        rotated_grid_r = int(rotated_r - 0.5)
        rotated_grid_c = int(rotated_c - 0.5)
        
        # Check if rotated cell is in region
        if (rotated_grid_r, rotated_grid_c) not in region_set:
            return False
    
    return True



# Main Loop
if __name__ == "__main__":

    while True:
        stars = generate_valid_stars()
        if len(stars) > 1:
            break
    dragging = False

    # Initialize first puzzle
    new_puzzle()

    while True:
        screen.fill((220, 220, 220))
        
        # Get mouse position for button hover
        mouse_pos = pygame.mouse.get_pos()
        for button in buttons:
            button.check_hover(mouse_pos)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.MOUSEBUTTONDOWN:
                # Check button clicks
                if new_puzzle_button.is_clicked(mouse_pos):
                    new_puzzle()
                elif clear_button.is_clicked(mouse_pos):
                    reset_grid()
                elif exit_button.is_clicked(mouse_pos):
                    pygame.quit()
                    sys.exit()
                else:

                    # Start dragging walls
                    if not game_state.is_solved:
                        dragging = True
                        toggle_wall(mouse_pos)

            if event.type == pygame.MOUSEBUTTONUP:
                dragging = False

            if event.type == pygame.MOUSEMOTION and dragging:
                if not game_state.is_solved:
                    toggle_wall(mouse_pos)


        # Update game state
        solved = check_win()
        if solved and not game_state.is_solved:
            game_state.is_solved = True
            game_state.frozen_time = game_state.elapsed_time
        elif not solved:
            game_state.is_solved = False
            game_state.frozen_time = None
        
        game_state.update()

        # Update caption
        if solved:
            pygame.display.set_caption("Spiral Galaxies — SOLVED!")
        else:
            pygame.display.set_caption("Spiral Galaxies")

        # Draw everything
        draw_grid(win=solved)
        draw_stars()
        draw_ui()
        
        pygame.display.flip()
        clock.tick(60)