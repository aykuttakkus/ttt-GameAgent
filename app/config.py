APP_TITLE = "Intelligent Tic-Tac-Toe Agent"

BOARD_SIZE = 3

DEFAULT_HUMAN_PLAYER = "X"
DEFAULT_AI_PLAYER = "O"
EMPTY_CELL = " "

DEFAULT_USE_ALPHA_BETA = True
DEFAULT_DIFFICULTY = "hard"

DIFFICULTY_LEVELS = ("easy", "medium", "hard")

# Move ordering priority helps Alpha-Beta Pruning work better.
# Center -> corners -> edges
MOVE_PRIORITY = [
    (1, 1),
    (0, 0), (0, 2), (2, 0), (2, 2),
    (0, 1), (1, 0), (1, 2), (2, 1),
]

# For medium difficulty we can optionally limit depth.
MEDIUM_DEPTH_LIMIT = 3