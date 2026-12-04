
"""Contains the game state and logic for Columns."""

from columns_error_classes import InvalidColumnError, InvalidRowError, InvalidMoveError
import random

COLUMNS = 6
ROWS = 13

class Faller:
    """Represents a faller containing three jewels."""

    def __init__(self, column: int, jewels: list[str]) -> None:
        """Initializes a faller with a specified column and jewels."""

        self._column = column
        self._jewels = jewels.copy()
        self._bottom_jewel_row = 0
        self._status = 'FALLING'
        # only fallling or landed, not frozen,
        # because frozen fallers are no longer fallers
        # but rather part of the board

#getters for Faller
    def column(self) -> int:
        """Returns the column of the faller."""

        return self._column

    def bottom_jewel_row(self) -> int:
        """Returns the row of the bottom jewel in the faller."""

        return self._bottom_jewel_row

    def status(self) -> str:
        """Returns the status of the faller."""

        return self._status

    def jewels(self) -> list[str]:
        """Returns a copy of the jewels in the faller."""

        return self._jewels.copy()


# setters for Faller
    def set_bottom_jewel_row(self, row: int) -> None:
        """Sets the row of the bottom jewel in the faller."""

        self._bottom_jewel_row = row    

    def move_horizontal(self, direction: int) -> None:
        """Moves the faller one column left or right."""

        self._column += direction

    def move_down(self) -> None:
        """Moves the faller down one row."""

        self._bottom_jewel_row += 1

    def update_status(self, status: str) -> None:
        """Updates the faller's status."""

        self._status = status

    def rotate(self) -> None:
        """Rotates the jewels in the faller."""

        self._jewels = [self._jewels[2], self._jewels[0], self._jewels[1]]
        

class ColumnsGame:
    """A class representing the Columns game."""

    def __init__(self) -> None:
        """Initializes the game with a specified number 
        of columns and rows, and optionally with specific contents."""

        self._rows = ROWS
        self._columns = COLUMNS
        self._board: list[list[str]] = _create_board(self._columns, self._rows, None)
        self._matches: set[tuple[int, int]] = set()
        
        #create_board func at the bottom

        self._faller: Faller | None = None

        self._overflow_jewels: list[str] = []
        self._overflow_column: int | None = None

        self._game_over = False

      
        # indexed as [column][row] for easier gravity application and match finding
        # first entry in each column is the top of the board, last entry is the bottom of the board
        # therefore index 0 for a column is the top of the board, index self._rows-1 is the bottom of the board

#getters

    def rows(self) -> int:
        """Returns the number of rows in the board."""
        return self._rows

    def columns(self) -> int:
        """Returns the number of columns in the board."""
        return self._columns

    def board(self) -> list[list[str]]:
        """Returns a copy of the current board."""
        return [column.copy() for column in self._board]
 
    def cell(self, column: int, row: int) -> str:
        """Returns the contents of a specific cell in the board."""

        if not (0 <= column < self._columns):
            raise InvalidColumnError

        if not (0 <= row < self._rows):
            raise InvalidRowError

        return self._board[column][row]


# public methods for ColumnsGame; 

    def is_matched(self, column: int, row: int) -> bool:
        """Returns whether a cell is currently matched."""

        if not (0 <= column < self._columns):
            raise InvalidColumnError

        if not (0 <= row < self._rows):
            raise InvalidRowError

        return (column, row) in self._matches

    def has_faller(self) -> bool:
        """Returns whether there is an active faller."""
        return self._faller is not None

    def faller_cell(self, column: int, row: int) -> tuple[str, str] | None:
        faller = self._faller

        if faller is None or faller.column() != column:
            return None

        top_row = faller.bottom_jewel_row() - 2

        for index, jewel in enumerate(faller.jewels()):
            if top_row + index == row:
                return jewel, faller.status()

        return None

    def create_random_faller(self, jewels: list[str]) -> None:
        """Creates a faller in a randomly selected non-full column."""

        if self._game_over:
            raise InvalidMoveError("Game is over.")

        if self._faller is not None or self._matches:
            return

        available_columns = [
            column for column in range(self._columns)
            if self._board[column][0] == ' '
        ]

        if not available_columns:
            self._game_over = True
            return

        column = random.choice(available_columns)
        self._faller = Faller(column, jewels)
        self._update_faller_status()

    def shift_faller_horizontal(self, direction: int) -> bool:
            """Moves the faller left or right if possible."""

            if direction not in (-1, 1):
                raise InvalidMoveError("Direction must be -1 (left) or 1 (right).")

            if self._game_over:
                raise InvalidMoveError("Game is over.")
            
            faller = self._faller

            if faller is None:
                return False

            neighbor_column = faller.column() + direction
            #right is +1, left is -1

            if not (0 <= neighbor_column < self._columns):
                return False

            bottom_jewel_row = faller.bottom_jewel_row()

            for index in range(3): # check each jewel in the faller

                jewel_row = bottom_jewel_row - index

                # check if the faller jewel(s) IN the game board can move to the new column
                # no worries about the jewel(s) that are above the game board, 
                # they will move down with the faller
                
                if 0 <= jewel_row < self._rows:
                    if self._board[neighbor_column][jewel_row] != ' ':
                        return False

            faller.move_horizontal(direction)
            self._update_faller_status()

            return True

    def matched_count(self) -> int:
        """Returns the number of jewels currently matching."""
        return len(self._matches)

    def move_faller_down(self) -> bool:
        """Moves the faller down one row; returns True only if it moved."""
        faller = self._faller

        if faller is None or faller.status() == 'LANDED':
            return False

        if not self._can_faller_move_down():
            faller.update_status('LANDED')
            return False

        faller.move_down()
        self._update_faller_status()
        return True

    def rotate_faller(self) -> None:
        """Rotates the active faller if one exists."""

        if self._game_over:
            raise InvalidMoveError

        if self._faller is not None:
            self._faller.rotate()

    def advance_game(self) -> None:
        """Advances the game by one step."""

        if self._game_over:
            raise InvalidMoveError

        if self._matches:
            self._advance_matches()
            return

        if self._faller is not None:
            self._advance_faller()

    def is_game_over(self) -> bool:
            """Returns whether the game is over."""

            return self._game_over

    
#private methods for dropping jewels and finding matches
    def _apply_gravity(self) -> None:
        """Applies gravity to the falling jewels."""

        for board_column in range(self._columns):

            jewels = []

            for jewel in self._board[board_column]:
                if jewel != ' ':
                    jewels.append(jewel)

            empty_count = self._rows - len(jewels)

            self._board[board_column] = [' '] * empty_count + jewels

    def _directional_match(self, start_column: int, start_row: int,
                       change_in_column: int, change_in_row: int,
                       matches_set: set[tuple[int, int]]) -> None:

        """Finds a match of three or more jewels in a specific direction."""

        jewel = self._board[start_column][start_row]

        next_column = start_column + change_in_column
        next_row = start_row + change_in_row

        coordinates = [(start_column, start_row)]

        while (0 <= next_column < self._columns and
            0 <= next_row < self._rows):

            if self._board[next_column][next_row] != jewel:
                break

            coordinates.append((next_column, next_row))

            next_column += change_in_column
            next_row += change_in_row

        if len(coordinates) >= 3:
            matches_set.update(coordinates)

    def _find_matches(self) -> None:
        """Finds all matches of three or more jewels."""

        matches = set()

        for row in range(self._rows):
            for column in range(self._columns):

                jewel = self._board[column][row]

                if jewel == ' ':
                    continue
                
                # Horizontal matches
               
                self._directional_match(column, row, 1, 0, matches)

                # Vertical matches

                self._directional_match(column, row, 0, 1, matches)

                # Diagonal down-right matches
            
                self._directional_match(column, row, 1, 1, matches)

                # Diagonal down-left matches
                
                self._directional_match(column, row, -1, 1, matches)

        self._matches = matches

    def _remove_matches(self) -> None:
        """Removes all currently matched jewels."""

        for column, row in self._matches:
            self._board[column][row] = ' '

        self._matches.clear()



####### faller methods for ColumnsGame; accessing validation methods

    
    def _update_faller_status(self) -> None:
        """Updates whether the faller is falling or landed."""

        faller = self._faller

        if faller is None:
            return

        if self._can_faller_move_down():
            faller.update_status('FALLING')

        else:
            faller.update_status('LANDED')

    def _can_faller_move_down(self) -> bool:
        """Checks whether the current faller can move down."""
        # a condition that will always be running

        faller = self._faller

        if faller is None:
            return False

        column = faller.column()
        next_row = faller.bottom_jewel_row() + 1

        if next_row >= self._rows:
            return False

        return self._board[column][next_row] == ' '

    def _freeze_faller(self) -> None:
        """Freezes the active faller into the board."""

        faller = self._faller

        if faller is None:
            return 

        column = faller.column()
        bottom_row = faller.bottom_jewel_row()
        jewels = faller.jewels()

        self._overflow_jewels = []
        self._overflow_column = None


        for index in range(3):
            row = bottom_row - 2 + index
            # why -2 + index instead of -index? 
            # because the bottom jewel is at index 2, middle jewel at index 1, top jewel at index 0
            # this will match with board[column][row] and place the jewels in the correct order


            if row < 0:
                self._overflow_jewels.append(jewels[index])

            else:
                self._board[column][row] = jewels[index]

        if self._overflow_jewels:
            self._overflow_column = column

        # check if the game is over after freezing the faller, 
        # by checking if the bottom jewel is in the top two rows of the board
        # if so, a jewel is still not in the board; maybe a match could save it
        # if not, game over

        self._faller = None
 
    def _resolve_overflow(self) -> None:
        """Attempts to fit hidden jewels into the board if they exist."""

        column = self._overflow_column

        if column is None:
            return

        total_jewels_in_overflow_column = []

        total_jewels_in_overflow_column.extend(self._overflow_jewels)

        jewels_already_in_column = self._board[column]

        for jewel in jewels_already_in_column:
            if jewel != ' ':
                total_jewels_in_overflow_column.append(jewel)

        # Keep the bottom jewels that fit inside the board
        visible_jewels = total_jewels_in_overflow_column[-self._rows:]

        # Keep any jewels that still overflow
        self._overflow_jewels = total_jewels_in_overflow_column[:-self._rows]

        # Fill empty spaces above the visible jewels
        self._board[column] = [' '] * (self._rows - len(visible_jewels)) + visible_jewels

        if not self._overflow_jewels:
            self._overflow_column = None


# private methods for advancing the game state

    def _advance_matches(self) -> None:
        """Removes matches and checks for new ones."""

        self._remove_matches()
        self._apply_gravity()

        if self._overflow_jewels:
            self._resolve_overflow()

        self._find_matches()

        if self._overflow_jewels and not self._matches:
            self._game_over = True

    def _advance_faller(self) -> None:
        """Moves or freezes the active faller."""

        faller = self._faller

        if faller is None:
            return

        if faller.status() == 'LANDED':
            self._freeze_faller()
            self._find_matches()

            if self._overflow_jewels and not self._matches:
                self._game_over = True

            return

        if self._can_faller_move_down():
            faller.move_down()

        self._update_faller_status()


def _create_board(columns: int, rows: int, contents: list[str] | None) -> list[list[str]]:
    """Creates an empty board or one with specified contents."""

    board = []

    
    for column in range(columns):
        board.append([' '] * rows)

    if contents is not None:
        for row in range(rows):
            for column in range(columns):
                board[column][row] = contents[row][column]

    return board

