from app.ai import MinimaxAI
from app.game import TicTacToe


def set_board(game: TicTacToe, board: list[list[str]], current_player: str = "O") -> None:
    game.board = [row[:] for row in board]
    game.current_player = current_player


def test_ai_selects_winning_move():
    game = TicTacToe()
    ai = MinimaxAI(ai_player="O", human_player="X", difficulty="hard")

    board = [
        ["O", "O", " "],
        ["X", "X", " "],
        [" ", " ", " "],
    ]
    set_board(game, board)

    best_move, best_score, nodes, elapsed_time, stage_report = ai.get_best_move(
        game, use_alpha_beta=True
    )

    assert best_move == (0, 2)
    assert best_score > 0
    assert nodes >= 1
    assert elapsed_time >= 0
    assert isinstance(stage_report, list)


def test_ai_blocks_opponent_winning_move():
    game = TicTacToe()
    ai = MinimaxAI(ai_player="O", human_player="X", difficulty="hard")

    board = [
        ["X", "X", " "],
        ["O", " ", " "],
        [" ", "O", " "],
    ]
    set_board(game, board)

    best_move, best_score, _, _, _ = ai.get_best_move(game, use_alpha_beta=True)

    assert best_move == (0, 2)


def test_minimax_and_alpha_beta_choose_equally_optimal_opening():
    game = TicTacToe()
    ai = MinimaxAI(ai_player="O", human_player="X", difficulty="hard")

    move_minimax, score_minimax, _, _, _ = ai.get_best_move(game, use_alpha_beta=False)
    move_alphabeta, score_alphabeta, _, _, _ = ai.get_best_move(game, use_alpha_beta=True)

    optimal_openings = {(1, 1), (0, 0), (0, 2), (2, 0), (2, 2)}

    assert move_minimax in optimal_openings
    assert move_alphabeta in optimal_openings
    assert score_minimax == score_alphabeta


def test_ai_returns_legal_move():
    game = TicTacToe()
    ai = MinimaxAI(ai_player="O", human_player="X", difficulty="hard")

    board = [
        ["X", "O", "X"],
        [" ", "O", " "],
        [" ", "X", " "],
    ]
    set_board(game, board)

    best_move, _, _, _, _ = ai.get_best_move(game, use_alpha_beta=True)

    assert best_move in game.get_available_moves()


def test_easy_mode_returns_valid_move():
    game = TicTacToe()
    ai = MinimaxAI(ai_player="O", human_player="X", difficulty="easy")

    best_move, best_score, nodes, elapsed_time, stage_report = ai.get_best_move(
        game, use_alpha_beta=True
    )

    assert best_move in game.get_available_moves()
    assert best_score == 0
    assert nodes == 0
    assert elapsed_time >= 0
    assert isinstance(stage_report, list)