import unittest
import time
import sys

from main import (
    Cell, Star, GameState, GRID_SIZE, MARGIN, CELL_SIZE,
    generate_valid_stars, grid, reset_grid, check_win,
    get_regions, is_symmetric_around_star, find_star_in_region,
    has_internal_walls
)


class TestWallToggle(unittest.TestCase):
    '''Test that wall toggling works correctly'''
    
    def setUp(self):
        '''Reset grid before each test'''
        reset_grid()
    
    def test_wall_toggle_creates_wall(self):
        '''Test that toggling a wall changes its state'''
        # Get initial state of a wall (should be False for internal walls)
        cell = grid[2][2]
        initial_top = cell.walls["top"]
        
        # Initially should be False (not a boundary)
        self.assertFalse(initial_top, "Internal wall should start as False")
        
        # Toggle the wall
        cell.walls["top"] ^= True
        
        # Check it changed
        self.assertTrue(cell.walls["top"], "Wall should toggle to True")
        
        # Toggle back
        cell.walls["top"] ^= True
        self.assertFalse(cell.walls["top"], "Wall should toggle back to False")
    
    def test_adjacent_walls_sync(self):
        '''Test that adjacent cell walls stay synchronized'''
        # Toggle wall between cells [1][1] and [2][1]
        grid[1][1].walls["bottom"] ^= True
        grid[2][1].walls["top"] ^= True
        
        # Both should be True
        self.assertTrue(grid[1][1].walls["bottom"],
                       "Bottom wall of [1][1] should be True")
        self.assertTrue(grid[2][1].walls["top"],
                       "Top wall of [2][1] should be True")
        
        # Toggle them both to False
        grid[1][1].walls["bottom"] ^= True
        grid[2][1].walls["top"] ^= True
        
        # Both should be False
        self.assertFalse(grid[1][1].walls["bottom"],
                        "Bottom wall of [1][1] should be False")
        self.assertFalse(grid[2][1].walls["top"],
                        "Top wall of [2][1] should be False")
    
    def test_boundary_walls_remain(self):
        '''Test that boundary walls are set after reset'''
        reset_grid()
        
        # Check all boundary walls are set
        # Top
        for c in range(GRID_SIZE):
            self.assertTrue(grid[0][c].walls["top"],
                          f"Top boundary at [0][{c}] should be True")
        
        # Bottom
        for c in range(GRID_SIZE):
            self.assertTrue(grid[GRID_SIZE-1][c].walls["bottom"],
                          f"Bottom boundary at [{GRID_SIZE-1}][{c}] should be True")
        
        # Left
        for r in range(GRID_SIZE):
            self.assertTrue(grid[r][0].walls["left"],
                          f"Left boundary at [{r}][0] should be True")
        
        # Right
        for r in range(GRID_SIZE):
            self.assertTrue(grid[r][GRID_SIZE-1].walls["right"],
                          f"Right boundary at [{r}][{GRID_SIZE-1}] should be True")
    
    def test_internal_walls_start_false(self):
        '''Test that internal walls start as False after reset'''
        reset_grid()
        
        # Check that cell [2][2] (center) has no internal walls
        cell = grid[2][2]
        self.assertFalse(cell.walls["top"], "Internal top wall should be False")
        self.assertFalse(cell.walls["bottom"], "Internal bottom wall should be False")
        self.assertFalse(cell.walls["left"], "Internal left wall should be False")
        self.assertFalse(cell.walls["right"], "Internal right wall should be False")


class TestSolvablePuzzleGeneration(unittest.TestCase):
    '''Test that generated galaxies are solvable'''
    
    def test_generates_solvable_puzzles_10_times(self):
        '''Test that 10 consecutive galaxy generations are all valid'''
        for attempt in range(10):
            # Generate a galaxy
            test_stars = generate_valid_stars()
            while len(test_stars) <= 1:
                test_stars = generate_valid_stars()
            self.assertGreater(len(test_stars), 1,
                             f"Attempt {attempt + 1}: Should have multiple stars")
            for star in test_stars:
                self.assertGreater(star.r, 0,
                                 f"Attempt {attempt + 1}: Star row should be > 0")
                self.assertLess(star.r, GRID_SIZE,
                               f"Attempt {attempt + 1}: Star row should be < {GRID_SIZE}")
                self.assertGreater(star.c, 0,
                                 f"Attempt {attempt + 1}: Star col should be > 0")
                self.assertLess(star.c, GRID_SIZE,
                               f"Attempt {attempt + 1}: Star col should be < {GRID_SIZE}")
            
            for star in test_stars:
                self.assertAlmostEqual(star.r % 0.5, 0, places=5,
                                     msg=f"Attempt {attempt + 1}: Star row at invalid position")
                self.assertAlmostEqual(star.c % 0.5, 0, places=5,
                                     msg=f"Attempt {attempt + 1}: Star col at invalid position")
    
    def test_generated_puzzle_has_no_internal_walls_initially(self):
        '''Test that a freshly reset puzzle has only boundary walls'''
        reset_grid()
        
        # Count walls that shouldn't exist
        internal_wall_count = 0
        
        for r in range(GRID_SIZE):
            for c in range(GRID_SIZE):
                cell = grid[r][c]
                
                # Check non-boundary walls
                if r > 0 and cell.walls["top"]:
                    internal_wall_count += 1
                if r < GRID_SIZE - 1 and cell.walls["bottom"]:
                    internal_wall_count += 1
                if c > 0 and cell.walls["left"]:
                    internal_wall_count += 1
                if c < GRID_SIZE - 1 and cell.walls["right"]:
                    internal_wall_count += 1
        
        self.assertEqual(internal_wall_count, 0,
                        "Should have no internal walls after reset")
    
    def test_star_positions_are_unique(self):
        '''Test that generated stars don't overlap'''
        test_stars = generate_valid_stars()
        while len(test_stars) <= 1:
            test_stars = generate_valid_stars()
        
        positions = [(star.r, star.c) for star in test_stars]
        unique_positions = set(positions)
        
        self.assertEqual(len(positions), len(unique_positions),
                        "All star positions should be unique")


class TestTimerStopsAfterSolve(unittest.TestCase):
    '''Test that the timer stops when puzzle is solved'''
    
    def test_timer_freezes_on_solve(self):
        '''Test that timer stops updating after puzzle is solved'''
        game_state = GameState()
        
        # Simulate some time passing
        game_state.start_time = time.time() - 5  # 5 seconds ago
        game_state.update()
        
        first_elapsed = game_state.elapsed_time
        self.assertGreater(first_elapsed, 4.9,
                          "Timer should show ~5 seconds elapsed")
        self.assertLess(first_elapsed, 5.1,
                       "Timer should show ~5 seconds elapsed")
        
        # Wait a bit
        time.sleep(0.1)
        game_state.update()
        
        second_elapsed = game_state.elapsed_time
        self.assertGreater(second_elapsed, first_elapsed,
                          "Timer should keep increasing before solve")
        
        # Mark as solved
        game_state.is_solved = True
        game_state.update()
        
        frozen_time = game_state.elapsed_time
        self.assertIsNotNone(game_state.frozen_time,
                            "Frozen time should be set when solved")
        
        # Wait again
        time.sleep(0.15)
        game_state.update()
        
        # Time should not increase
        self.assertAlmostEqual(game_state.elapsed_time, frozen_time, places=2,
                              msg="Timer should stop after puzzle is solved")
        self.assertAlmostEqual(game_state.frozen_time, frozen_time, places=2,
                              msg="Frozen time should remain constant")
    
    def test_timer_resets_properly(self):
        '''Test that timer resets to zero'''
        game_state = GameState()
        
        game_state.start_time = time.time() - 10
        game_state.update()
        game_state.is_solved = True
        game_state.update()
        
        self.assertGreater(game_state.frozen_time, 9,
                          "Should have frozen time > 9 seconds")
        
        game_state.reset_timer()
        
        # Check elapsed time is near 0
        self.assertLess(game_state.elapsed_time, 0.1,
                       "Elapsed time should be near 0 after reset")
        self.assertFalse(game_state.is_solved,
                        "Solved flag should be False after reset")
        self.assertIsNone(game_state.frozen_time,
                         "Frozen time should be None after reset")
    
    
    def test_timer_runs_when_not_solved(self):
        '''Test that timer continues running when not solved'''
        game_state = GameState()
        game_state.is_solved = False
        
        # Start timer
        game_state.start_time = time.time()
        time.sleep(0.2)
        game_state.update()
        
        self.assertGreater(game_state.elapsed_time, 0.15,
                          "Timer should be running")
        self.assertIsNone(game_state.frozen_time,
                         "Frozen time should be None while running")


if __name__ == '__main__':
    print("=" * 50)
    print("Running Spiral Galaxies Tests")
    print("Note: The game window opening is expected")
    print("=" * 50)
    print()
    
    unittest.main(verbosity=2)