from columns_logic import ColumnsGame
from columns_render import GameBoard, JEWEL_COLORS
import random 
import pygame

JEWEL_TYPES = [jewel for jewel in JEWEL_COLORS.keys()]
MATCH_INTERVAL = 0.45        # Seconds matches flash before clearing
GRAVITY_INTERVAL = 1 # seconds for automatic drop of faller

class ColumnsController:
    """Controller for the Columns game, managing game state and logic."""

    def __init__(self):
        self._game = ColumnsGame()
        self._renderer = GameBoard()
        self._running = True
        self._width = 400
        self._height = 480
        self._step_stopwatch = 0.0  # Time tracker for game steps
        self._elapsed_time = 0.0
        self._next_jewels: list[str] = self._roll_jewels()
        self._paused = False

        # Scoring state
        self._score = 0
        self._high_score = 0
        self._chain = 0

    def _roll_jewels(self) -> list[str]:
        """Rolls the jewels in the game."""
        jewels = [random.choice(JEWEL_TYPES) for _ in range(3)]
        return jewels

    def _handle_events(self) -> None:
        """Processes window resize/quit events and player keyboard input."""

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self._running = False
            elif event.type == pygame.VIDEORESIZE:
                self._width = event.w
                self._height = event.h
            elif event.type == pygame.KEYDOWN:
                self._handle_key_press(event.key)

    def _handle_key_press(self, key: int) -> None:
        """Handles discrete keypresses for shifting, rotating, and soft-dropping."""

        if self._game.is_game_over():
            if key == pygame.K_q:
                self._running = False
            
            if key == pygame.K_r:
                self._restart_game()

            return
        

        if key == pygame.K_p:
            self._paused = not self._paused
            return

        if key == pygame.K_q:
            self._running = False

        if key == pygame.K_r:
            self._restart_game()

        if not self._game.has_faller():
            return

        if key in (pygame.K_LEFT, pygame.K_a):
            self._game.shift_faller_horizontal(-1)

        elif key in (pygame.K_RIGHT, pygame.K_d):
            self._game.shift_faller_horizontal(1)

        elif key in (pygame.K_DOWN, pygame.K_s):
            if self._game.move_faller_down():
                self._step_stopwatch = 0.0
                self._add_score(1)

        elif key in (pygame.K_SPACE, pygame.K_UP):
            self._game.rotate_faller()

    def _restart_game(self) -> None:
        """Resets the game state for a new game."""

        self._game = ColumnsGame()
        self._next_jewels = self._roll_jewels()
        self._step_stopwatch = 0.0
        self._score = 0
        self._chain = 0

    def faller_locked(self) -> bool:
        """Returns True only when a landed faller is in the final stretch before freezing."""

        if not self._game.has_faller() or self._game.matched_count() > 0:
            return False

        for column in range(self._game.columns()):
            for row in range(self._game.rows()):
                faller_info = self._game.faller_cell(column, row)
                if faller_info is not None and faller_info[1] == 'LANDED':
                    time_since_landed = self._step_stopwatch
                    if time_since_landed >= GRAVITY_INTERVAL * 0.75:
                        return True

                

        return False

    def _add_score(self, points: int) -> None:
        """Adds points to the current score and updates the session high score."""

        self._score += points
        if self._score > self._high_score:
            self._high_score = self._score

    def _update(self, dt: float) -> None:
        """Advances timers, spawning, gravity, matches, and scoring."""

        # Update the rotate timer
    
        if self._game.is_game_over() or self._paused:
            return

        self._elapsed_time += dt

        # Spawn a new faller whenever no faller or active match resolution is happening
        if not self._game.has_faller() and self._game.matched_count() == 0:
            self._chain = 0
            self._game.create_random_faller(self._next_jewels)
            #makes next set of new jewels
            self._next_jewels = self._roll_jewels()
            self._step_stopwatch = 0.0
            return

        self._step_stopwatch += dt

        if self._game.matched_count() > 0:
            interval_time = MATCH_INTERVAL 
        else:
            interval_time = GRAVITY_INTERVAL

        if self._step_stopwatch >= interval_time: #if enough time has passed, advance the game state
            self._step_stopwatch = 0.0
            jewel_matched = self._game.matched_count()

            self._game.advance_game()

            # Point scorign system: 10 points per jewel matched,
            # multiplied by the current chain count
            # where chain count is incremented by 1 for each
            #  consecutive match in a single game
            
            if jewel_matched > 0:
                self._chain += 1
                self._add_score(10 * jewel_matched * self._chain)

    def run(self) -> None:
        """Runs the main 60 FPS PyGame loop."""

        surface = pygame.display.set_mode((self._width, self._height), pygame.RESIZABLE)
        pygame.display.set_caption("THORNTON'S COLUMNS --- ARCADE EDITION (2026)")
        clock = pygame.time.Clock()

        while self._running:
            dt = min(clock.tick(60) / 1000.0, 0.1)

            self._handle_events()
            self._update(dt)

            self._renderer.render(surface, self._game, self._next_jewels, self.faller_locked(), 
                                  self._score, self._high_score, self._elapsed_time, paused=self._paused)
            pygame.display.flip()


def play() -> None:
    """Initializes PyGame and runs the Columns game controller."""

    pygame.init()
    try:
        ColumnsController().run()
    finally:
        pygame.quit()

