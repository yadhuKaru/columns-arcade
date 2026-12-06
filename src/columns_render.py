import pygame
import math
from columns_logic import ColumnsGame, COLUMNS, ROWS
from pathlib import Path

# Retro 90s Arcade Palette
BG_COLOR = (11, 12, 22)   #a darkish navy grey 
PANEL_COLOR = (20, 22, 38)
BOARD_BG = (14, 16, 28)
GRID_LINE = (32, 36, 62)
NEON_BORDER_OUTER = (0, 210, 240)
NEON_BORDER_INNER = (240, 60, 170)

JEWEL_COLORS = {
    'S': (0, 200, 230),    # cyan
    'T': (240, 205, 30),   # yellow
    'V': (175, 60, 190),   # purple
    'W': (70, 185, 60),    # green
    'X': (225, 50, 50),    # red
    'Y': (55, 95, 225),    # blue
    'Z': (240, 140, 30),   # orange
}



class GameBoard:
    """Responsible for rendering the game state to the screen."""

    def __init__(self) -> None:
        """Initializes the jewel artist and loads title/legend image assets if available."""

        self._jewel = GamePiece()
        self._title_image = self._load_asset("columns_title.png")

        if self._title_image is not None:
            logo_area = pygame.Rect(80, 75, 800, 170)
            self._title_image = self._title_image.subsurface(logo_area).copy()

        self._legend_image = self._load_asset("columns_legend.png")
        self._game_over_image = self._load_asset("columns_game_over.png")
        self._paused_image = self._load_asset("columns_game_paused.png")

    def _load_asset(self, filename: str) -> pygame.Surface | None:
        path = Path(__file__).resolve().parent / filename
        try:
            return pygame.image.load(str(path))
        except (OSError, pygame.error) as error:
            print(f"Could not load {path}: {error}")
            return None

    def render(self, surface: pygame.Surface, game: ColumnsGame, next_jewels: list[str], 
               faller_locked: bool, score: int, high_score: int, elapsed_time: float, 
               paused: bool = False) -> None:
        """Renders the full arcade frame including HUD stats, title banner, and controls legend."""

        width, height = surface.get_size()
        surface.fill(BG_COLOR)

        layout = self._calculate_layout(width, height, game.columns(), game.rows())
        self._draw_arcade_backdrop(surface, layout)
        self._draw_board_grid(surface, layout, game.columns(), game.rows())
        self._draw_board_contents(surface, layout, game, faller_locked)
        self._draw_next_preview(surface, layout, next_jewels)
        self._draw_stats(surface, layout, score, high_score, elapsed_time)
        self._draw_banner_and_legend(surface, layout)

        if game.is_game_over():
            self._draw_popup(surface, layout, self._game_over_image)
        elif paused:
            self._draw_popup(surface, layout, self._paused_image)

    def _draw_board_contents( self, screen: pygame.Surface, layout: dict[str, pygame.Rect | int], 
                            game: ColumnsGame, faller_locked: bool) -> None:
        """Draws all locked jewels, blinking matches, and the falling piece inside the board."""

        board_rect = layout["board"]
        cell_size = layout["cell_size"]

        if not isinstance(board_rect, pygame.Rect) or not isinstance(cell_size, int):
            return
        if cell_size <= 0:
            return
    

        # Blink on off bout 5 times per second (every 90 milliseconds)
        milliseconds_elapsed = pygame.time.get_ticks()
        is_blink_visible = (milliseconds_elapsed // 90) % 2 == 0
        faller_cells = []

        for column in range(game.columns()):
            for row in range(game.rows()):
                cell = self._get_cell(board_rect, column, row, cell_size)
                cell_contents = self._draw_cell_contents(screen, game, column, row, 
                                                         cell, is_blink_visible)
                
                if cell_contents == "faller": 
                    faller_cells.append(cell)

        if faller_cells:
            outline = faller_cells[0].unionall(faller_cells[1:])
            color = NEON_BORDER_INNER if faller_locked else (134, 136, 150)
            pygame.draw.rect(screen, color, outline.inflate(-4, -4),width=2, border_radius=4)
    
    def _get_cell( self, board_rect: pygame.Rect, column: int, row: int, 
                  cell_size: int) -> pygame.Rect:
        """Calculates the exact screen rectangle for one grid square."""

        left_edge = board_rect.left + (column * cell_size)
        top_edge = board_rect.top + (row * cell_size)
        return pygame.Rect(left_edge, top_edge, cell_size, cell_size)

    def _draw_cell_contents( self, screen: pygame.Surface, game: ColumnsGame, 
                            column: int,row: int, 
                            cell: pygame.Rect, is_blink_visible: bool) -> str:

        """Draws the jewel is in one grid square plus any match, rotation, or landing frame."""

        #check if cell empty, has  locked jewel, or falling piece
        locked_jewel = game.cell(column, row)
        falling_piece = game.faller_cell(column, row)


        #  find which jewel (if any) and draw it once
        if locked_jewel != ' ':
            self._jewel.draw(screen, cell, locked_jewel)
            if game.is_matched(column, row) and is_blink_visible:
                white = (255, 250, 240)
                pygame.draw.rect(screen, white, cell.inflate(-4, -4), width=3, border_radius=4)

            return "not faller"

        if falling_piece is not None:
            jewel_type, _ = falling_piece
            self._jewel.draw(screen, cell, jewel_type)
            return "faller"

        return "empty"    

    def _draw_next_preview(self, screen: pygame.Surface, layout: dict[str, pygame.Rect | int],
                           upcoming_jewels: list[str]) -> None:
        """Draws the next three jewels stacked vertically inside the preview box."""

        preview_box = layout["next"]
        cell_size = layout["cell_size"]

        if not isinstance(preview_box, pygame.Rect) or not isinstance(cell_size, int):
            return
        if cell_size <= 0 or len(upcoming_jewels) != 3:
            return

        # Find the top-left starting corner so the 3-jewel stack sits dead center
        total_stack_height = cell_size * 3
        stack_x = preview_box.centerx - (cell_size // 2)
        stack_y = preview_box.centery - (total_stack_height // 2)

        for jewel_row, jewel_type in enumerate(upcoming_jewels):
            jewel_box = self._get_preview_cell(stack_x, stack_y, jewel_row, cell_size)
            self._jewel.draw(screen, jewel_box, jewel_type)

    def _get_preview_cell(self,stack_x: int, stack_y: int, jewel_row: int, 
                          cell_size: int) -> pygame.Rect:
        """Calculates the screen rectangle for one jewel inside the vertical preview stack."""

        cell_y = stack_y + (jewel_row * cell_size)
        return pygame.Rect(stack_x, cell_y, cell_size, cell_size)
    
    def _calculate_layout(self, window_width: int, window_height: int, 
                          columns  = COLUMNS, rows = ROWS) -> dict[str, pygame.Rect | int]:
        """Calculates the layout of the game elements based on the window size and board dimensions.
        """

        margin = int(min(window_width, window_height) * 0.03)

        #top_banner = name of game
        top_banner_height =  int(window_height * 0.10)

        height_leftover = window_height - top_banner_height - (margin * 3)

        # Reserve ~40% of width for the retro side panels (Score/Time + Controls Legend)

        available_board_width = (window_width - margin * 3) * columns // (columns + 6)
        
        cell_size = min(available_board_width // columns, height_leftover // rows)

        board_width = cell_size * columns
        board_height = cell_size * rows

        side_width = cell_size * 6 # Using cell_size 

        total_content_width = board_width + margin + side_width

        horizontal_empty_space = window_width - total_content_width

        #diff in game & board; 
        #game = total content area (board + side panels), board = just the grid of jewels
        game_start_x = horizontal_empty_space // 2
        
        board_start_y = top_banner_height + (margin * 2) + (height_leftover - board_height) // 2
          
        banner_rect = pygame.Rect(game_start_x, margin, total_content_width, top_banner_height)
        board_rect = pygame.Rect(game_start_x, board_start_y, board_width, board_height)

        hud_height = int(board_height * 0.4)
        hud_rect = pygame.Rect(board_rect.right + margin, board_start_y, side_width, hud_height)

        
        hud_inner_padding = hud_rect.width * 0.05
        hud_total_content_width = hud_rect.width - (hud_inner_padding * 3)
        hud_content_height = hud_rect.height - (hud_inner_padding * 2) 
        hud_inner_y = hud_rect.top + hud_inner_padding


        next_column_box_width = int(cell_size * 1.5)  
        next_rect = pygame.Rect(hud_rect.left + hud_inner_padding, hud_inner_y,
                                 next_column_box_width, hud_content_height)

        stats_box_x = next_rect.right + hud_inner_padding
        stats_box_width = hud_total_content_width - next_column_box_width
        stats_rect = pygame.Rect(stats_box_x, hud_inner_y, stats_box_width, hud_content_height)



        legend_height = int(board_height - hud_height - margin)
        legend_rect = pygame.Rect( board_rect.right + margin, hud_rect.bottom + margin, 
                                  side_width, legend_height)

        return {
            "cell_size": cell_size,
            "banner": banner_rect,
            "board": board_rect,
            "hud": hud_rect,
            "legend": legend_rect,
            "next": next_rect,
            "stats": stats_rect,
        }

    def _draw_arcade_backdrop(self, surface: pygame.Surface, 
                              layout: dict[str, pygame.Rect | int]) -> None:
        """Draws the arcade cabinet backdrop, including the banner, HUD, and legend panels."""


        for key in ("banner", "hud", "legend", "next", "stats"):
            rect = layout[key]
            assert isinstance(rect, pygame.Rect)
            pygame.draw.rect(surface, PANEL_COLOR, rect, border_radius=8)
            pygame.draw.rect(surface, NEON_BORDER_OUTER, rect, width=2, border_radius=8)

    def _draw_board_grid(self, surface: pygame.Surface, layout: dict[str, pygame.Rect | int], 
                         columns = COLUMNS , rows = ROWS  ) -> None:

        board_rect = layout["board"]
        cell_size = layout["cell_size"]
        assert isinstance(board_rect, pygame.Rect) and isinstance(cell_size, int)

        # Double-bevel neon arcade frame around the well
        outer_frame = board_rect.inflate(10, 10)
        pygame.draw.rect(surface, NEON_BORDER_INNER, outer_frame, width=3, border_radius=6)
        pygame.draw.rect(surface, BOARD_BG, board_rect)
        pygame.draw.rect(surface, NEON_BORDER_OUTER, board_rect.inflate(4, 4), width=2)

        for column in range(1, columns):
            x = board_rect.left + column * cell_size
            pygame.draw.line(surface, GRID_LINE, (x, board_rect.top), (x, board_rect.bottom))

        for row in range(1, rows):
            y = board_rect.top + row * cell_size
            pygame.draw.line(surface, GRID_LINE, (board_rect.left, y), (board_rect.right, y))

    def _blit_scaled_asset(self, surface: pygame.Surface, asset: pygame.Surface | None, 
                           target_rect: pygame.Rect) -> None:
        """Scales and blits an image asset to fit inside a target rectangle."""

        rect_width, rect_height = target_rect.size

        if asset is None:
            return

        asset_width, asset_height = asset.get_size()
        if asset_width == 0 or asset_height == 0:
            return

        scale_one = rect_width / asset_width 
        scale_two = rect_height / asset_height 

        scale_factor = min(scale_one, scale_two, 1.0) # max = 1.0 to avoid upscaling

        new_width = int(asset_width * scale_factor)
        new_height = int(asset_height * scale_factor)

        if new_width < 1 or new_height < 1:
            return

        scaled_asset = pygame.transform.smoothscale(asset, (new_width, new_height))
        centered_x = target_rect.centerx - (new_width // 2)
        centered_y = target_rect.centery - (new_height // 2)
        surface.blit(scaled_asset, (centered_x, centered_y))

    def _draw_stats(self, surface: pygame.Surface, layout: dict[str, pygame.Rect | int],
                    score: int, high_score: int, elapsed_time: float) -> None:
        """Draws the current score, high score, and elapsed time inside the stats box."""
        

        stats_box = layout["stats"]
        if not isinstance(stats_box, pygame.Rect) or stats_box.height < 12:
            return

        row_height = stats_box.height // 3
        label_font = pygame.font.Font(None, row_height // 3)
        value_font = pygame.font.Font(None, row_height // 2)

        minutes, seconds = divmod(int(elapsed_time), 60)
        yellow = (240, 205, 30)
        entries = [
            ("SCORE", f"{score:06d}", yellow),
            ("HIGH", f"{high_score:06d}", NEON_BORDER_INNER),
            ("TIME", f"{minutes:02d}:{seconds:02d}", NEON_BORDER_OUTER),
        ]

        for index, (label, value, color) in enumerate(entries):
            row_top = stats_box.top + index * row_height

            label_img = label_font.render(label, True, (180, 190, 220))
            value_img = value_font.render(value, True, color)

            gap = max(2, row_height // 12)
            group_height = label_img.get_height() + gap + value_img.get_height()

            label_x = stats_box.centerx - label_img.get_width() // 2
            label_y = row_top + max(4, (row_height - group_height) // 2)
            surface.blit(label_img, (label_x, label_y))

            value_x = stats_box.centerx - value_img.get_width() // 2
            value_y = label_y + label_img.get_height() + gap
            surface.blit(value_img, (value_x, value_y))

        
    def _draw_banner_and_legend(self, surface: pygame.Surface, 
                                layout: dict[str, pygame.Rect | int]) -> None:
        """Draws the title banner and controls legend inside their respective boxes."""
        
        banner_box = layout["banner"]
        legend_box = layout["legend"]

        assert isinstance(banner_box, pygame.Rect)
        assert isinstance(legend_box, pygame.Rect)

        self._blit_scaled_asset(surface, self._title_image, banner_box.inflate(-8, -8))
        self._blit_scaled_asset(surface, self._legend_image, legend_box.inflate(-8, -8))


    def _draw_popup(self, screen: pygame.Surface,
                        layout: dict[str, pygame.Rect | int],
                        image: pygame.Surface | None) -> None:
        """Dims the board and shows a centered neon popup card with specified image."""

        board_area = layout["board"]
        if not isinstance(board_area, pygame.Rect):
            return
        if board_area.width <= 0 or board_area.height <= 0:
            return


        dark_overlay = pygame.Surface(board_area.size, pygame.SRCALPHA)
        dark_overlay.fill((11, 12, 22, 210)) 
        screen.blit(dark_overlay, board_area.topleft)

        card_width = board_area.width - 16
        card_height = board_area.height // 2

        if card_width <= 8 or card_height <= 8:
            return

        popup_card = pygame.Rect(0, 0, card_width, card_height)
        popup_card.center = board_area.center

        
        pygame.draw.rect(screen, PANEL_COLOR, popup_card, border_radius=8)
        pygame.draw.rect(screen, NEON_BORDER_INNER, popup_card, width=2, border_radius=8)
        self._blit_scaled_asset(screen, image, popup_card.inflate(-8, -8))


     

class GamePiece: 
    """Represents a single game piece (jewel) on the board."""

    def __init__(self, position: tuple[int, int] = (0, 0)) -> None:
        """Initializes the game piece with a default position and shape dispatch map."""

        self.position = position  # (column, row)
        self.color: tuple[int, int, int] = (255, 255, 255)  # Default to white
        self._shape_drawers = {
            'S': self._draw_circle,
            'T': self._draw_square,
            'V': self._draw_diamond,
            'W': self._draw_oval,
            'X': self._draw_hexagon,
            'Y': self._draw_octagon,
            'Z': self._draw_triangle,
        }

    def _lighten(self, amount: int = 75) -> tuple[int, int, int]: 
        """Lightens the given color by the specified amount."""

        r, g, b = self.color
        return (min(r + amount, 255), min(g + amount, 255), min(b + amount, 255))

    def _darken(self, amount: int = 75) -> tuple[int, int, int]:
        """Darkens the given color by the specified amount."""

        r, g, b = self.color
        return (max(r - amount, 0), max(g - amount, 0), max(b - amount, 0))
    
    def draw(self, surface: pygame.Surface, cell_rect: pygame.Rect,
              jewel: str) -> None:
        """Applies a 4px margin on all sides, then draws the specific jewel shape."""

        self.color = JEWEL_COLORS[jewel]
        light = self._lighten()
        dark = self._darken()
        bounds = cell_rect.inflate(-8, -8)
        #^ 4px margin on all sides

        drawer = self._shape_drawers.get(jewel)
        if drawer is not None:
            drawer(surface, bounds, self.color, light, dark)

    def _draw_circle(self, surface: pygame.Surface, bounds: pygame.Rect, 
                     color: tuple[int, int, int], light: tuple[int, int, int], 
                     dark: tuple[int, int, int]) -> None:
        """Draws a circle jewel ('S' - Cyan) with a 3-layer bevel."""

        center = bounds.center
        radius = bounds.width // 2

        pygame.draw.circle(surface, dark, center, radius)
        pygame.draw.circle(surface, color, (center[0] - 1, center[1] - 1), radius - 2)
        pygame.draw.circle(surface, light, (center[0] - 2, center[1] - 2), radius - 5)

    def _draw_square(self, surface: pygame.Surface, bounds: pygame.Rect, 
                     color: tuple[int, int, int], light: tuple[int, int, int], 
                     dark: tuple[int, int, int]) -> None:
        """Draws a square jewel ('T' - Yellow) with a 3-layer bevel."""

        mid = bounds.inflate(-4, -4)
        inner = bounds.inflate(-10, -10)
        inner.move_ip(-1, -1)

        pygame.draw.rect(surface, dark, bounds.inflate(-2,-2), border_radius=3)
        pygame.draw.rect(surface, color, mid, border_radius=2)
        pygame.draw.rect(surface, light, inner, border_radius=2)

    def _diamond_points(self, box: pygame.Rect, offset: int = 0) -> list[tuple[int, int]]:
        """Calculates the four corner points of a diamond shape (45-degree rotated square) with an optional offset."""
        
        cx, cy = box.center
        top = (cx + offset, box.top + offset)
        right = (box.right + offset, cy + offset)
        bottom = (cx + offset, box.bottom + offset)
        left = (box.left + offset, cy + offset)
        
        return [top, right, bottom, left]

    def _draw_diamond(self, surface: pygame.Surface, bounds: pygame.Rect, 
                      color: tuple[int, int, int], light: tuple[int, int, int], 
                      dark: tuple[int, int, int]) -> None:
        """Draws a 45-degree rotated square / diamond ('V' - Purple) with a 3-layer bevel."""

        pygame.draw.polygon(surface, dark, self._diamond_points(bounds.inflate(-2, -2)))
        pygame.draw.polygon(surface, color, self._diamond_points(bounds.inflate(-4, -4) ))
        pygame.draw.polygon(surface, light, self._diamond_points(bounds.inflate(-10, -10), offset=-1))

    def _draw_oval(self, surface: pygame.Surface, bounds: pygame.Rect, 
                   color: tuple[int, int, int], light: tuple[int, int, int], 
                   dark: tuple[int, int, int]) -> None:
        """Draws a vertical oval gemstone ('W' - Green) with a 3-layer bevel."""

        outer = pygame.Rect(0, 0, int(bounds.width * 0.75), bounds.height)
        outer.center = bounds.center
        mid = outer.inflate(-4, -4)
        inner = outer.inflate(-8, -10)
        inner.move_ip(-1, -1)

        pygame.draw.ellipse(surface, dark, outer)
        pygame.draw.ellipse(surface, color, mid)
        pygame.draw.ellipse(surface, light, inner)

    def _hex_points(self, box: pygame.Rect, offset: int = 0) -> list[tuple[int, int]]:
                cx, cy = box.center
                rx = box.width // 2
                ry = box.height // 2
                points = []
                for i in range(6):
                    angle = math.radians(60 * i - 30)
                    x = int(cx + offset + rx * math.cos(angle))
                    y = int(cy + offset + ry * math.sin(angle))
                    points.append((x, y))
                return points

    def _draw_hexagon(self, surface: pygame.Surface, bounds: pygame.Rect, 
                      color: tuple[int, int, int], light: tuple[int, int, int],
                        dark: tuple[int, int, int]) -> None:
        """Draws a 6-sided hexagon jewel ('X' - Red) with a 3-layer bevel."""

        pygame.draw.polygon(surface, dark, self._hex_points(bounds.inflate(-2, -2)))
        pygame.draw.polygon(surface, color, self._hex_points(bounds.inflate(-4, -4)))
        pygame.draw.polygon(surface, light, self._hex_points(bounds.inflate(-10, -10), offset=-1))

    def _oct_points(self, box: pygame.Rect, offset: int = 0) -> list[tuple[int, int]]:
        """Calculates the eight corner points of an emerald octagon shape with an optional offset."""

        #cut = corner of sq. cut' so  (top-right + right-top) = 45-degree cut of right corner
        cut = int(box.width * 0.24)
        
        top_right = (box.left + cut + offset, box.top + offset)
        top_left = (box.right - cut + offset, box.top + offset)
        right_top = (box.right + offset, box.top + cut + offset)
        right_bottom = (box.right + offset, box.bottom - cut + offset)
        bottom_right = (box.right - cut + offset, box.bottom + offset)
        bottom_left = (box.left + cut + offset, box.bottom + offset)
        left_bottom = (box.left + offset, box.bottom - cut + offset)    
        left_top = (box.left + offset, box.top + cut + offset)

        return [top_right, top_left, right_top, right_bottom, bottom_right, 
                bottom_left, left_bottom, left_top]

    def _draw_octagon(self, surface: pygame.Surface, bounds: pygame.Rect, 
                      color: tuple[int, int, int], light: tuple[int, int, int], 
                      dark: tuple[int, int, int]) -> None:
        """Draws an 8-sided emerald-cut octagon jewel ('Y' - Blue) with a 3-layer bevel."""

        pygame.draw.polygon(surface, dark, self._oct_points(bounds.inflate(-2, -2)))
        pygame.draw.polygon(surface, color, self._oct_points(bounds.inflate(-4, -4)))
        pygame.draw.polygon(surface, light, self._oct_points(bounds.inflate(-10, -10), offset=-1))

    def _tri_points(self, box: pygame.Rect, offset: int = 0, 
                    inset: float = 0.0) -> list[tuple[int, int]]:
        """Calculates the three corner points of an upward triangle shape with an optional offset."""

        top = (box.centerx, box.top)
        left = (box.left, box.bottom)
        right = (box.right, box.bottom)

        cx = box.centerx
        cy = box.top + (box.height * 2.0 / 3.0) #centroid 
        scale =  1.0 - inset

        points = []

        for x, y in (top, left, right):
            distance_x = x - cx
            distance_y = y - cy
            scaled_x = int(cx + distance_x * scale) + offset
            scaled_y = int(cy + distance_y * scale) + offset
            points.append((scaled_x, scaled_y))

        return points
    
    def _draw_triangle(self, surface: pygame.Surface, bounds: pygame.Rect, 
                       color: tuple[int, int, int], light: tuple[int, int, int], 
                       dark: tuple[int, int, int]) -> None:
        """Draws an upward triangle prism jewel ('Z' - Orange) with a 3-layer bevel."""

        pygame.draw.polygon(surface, dark, self._tri_points(bounds.inflate(-2, -2)))
        pygame.draw.polygon(surface, color, self._tri_points(bounds.inflate(-4, -4), inset=0.14, offset=-1)   )
        pygame.draw.polygon(surface, light, self._tri_points(bounds.inflate(-8, -10), inset=0.28, offset=-1))