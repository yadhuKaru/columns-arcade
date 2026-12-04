class InvalidColumnError(Exception):
    """Raised when an invalid column is specified."""
    pass

class InvalidJewelError(Exception):
    """Raised when an invalid jewel is specified."""
    pass

class InvalidFallerLengthError(Exception):
    """Raised when a faller does not contain exactly three jewels."""
    pass

class InvalidRowError(Exception):
    """Raised when an invalid row is specified."""
    pass

class InvalidMoveError(Exception):
    """Raised when an invalid move is attempted."""
    pass