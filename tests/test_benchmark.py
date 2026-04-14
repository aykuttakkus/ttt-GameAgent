from app.ai import MinimaxAI
from app.game import TicTacToe
from app.config import EMPTY_CELL

def set_board(game: TicTacToe, board: list[list[str]], current_player: str = "O") -> None:
    game.board = [row[:] for row in board]
    game.current_player = current_player

def test_algorithm_performance_metrics():
    """
    Validates that the optimized engine explores fewer nodes than the standard alpha-beta,
    which in turn explores fewer or equal nodes than standard minimax across all scenarios.
    """
    scenarios = [
        {
            "name": "Scenario 1: Empty Board",
            "board": [
                [EMPTY_CELL, EMPTY_CELL, EMPTY_CELL],
                [EMPTY_CELL, EMPTY_CELL, EMPTY_CELL],
                [EMPTY_CELL, EMPTY_CELL, EMPTY_CELL],
            ],
            "player": "O"
        },
        {
            "name": "Scenario 2: Early Game",
            "board": [
                ["X", EMPTY_CELL, EMPTY_CELL],
                [EMPTY_CELL, "O", EMPTY_CELL],
                [EMPTY_CELL, EMPTY_CELL, EMPTY_CELL],
            ],
            "player": "X"
        },
        {
            "name": "Scenario 3: Mid Game",
            "board": [
                ["X", EMPTY_CELL, "O"],
                [EMPTY_CELL, "X", EMPTY_CELL],
                ["O", EMPTY_CELL, EMPTY_CELL],
            ],
            "player": "X"
        },
        {
            "name": "Scenario 4: Imminent Block",
            "board": [
                ["X", "X", EMPTY_CELL],
                ["O", EMPTY_CELL, EMPTY_CELL],
                [EMPTY_CELL, EMPTY_CELL, EMPTY_CELL],
            ],
            "player": "O"
        }
    ]

    engines = ["minimax", "alphabeta", "alphabeta_optimized"]

    for s in scenarios:
        nodes_explored = {}
        for engine in engines:
            game = TicTacToe()
            set_board(game, s["board"], current_player=s["player"])
            ai = MinimaxAI(ai_player=s["player"], human_player="X" if s["player"]=="O" else "O", engine=engine)
            
            ai.get_best_move(game)
            nodes_explored[engine] = ai.nodes_explored

        # Logical Assertions to mathematically prove Optimization effectiveness
        assert nodes_explored["alphabeta_optimized"] <= nodes_explored["alphabeta"], \
            f"Optimized engine evaluated more nodes in {s['name']}!"
            
        assert nodes_explored["alphabeta"] <= nodes_explored["minimax"], \
            f"Alpha-Beta evaluated more nodes than Minimax in {s['name']}!"
