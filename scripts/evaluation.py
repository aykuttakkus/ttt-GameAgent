from app.game import TicTacToe
from app.ai import MinimaxAI


def set_board(game: TicTacToe, board: list[list[str]], current_player: str = "O") -> None:
    game.board = [row[:] for row in board]
    game.current_player = current_player


def print_board(board: list[list[str]]) -> None:
    for row in board:
        print(" | ".join(row))
        print("-" * 9)


def print_depth_stage_report(report: list[dict[str, float | int]], total_time: float, total_nodes: int) -> None:
    if not report:
        print("No depth-stage data.")
        return

    print("Depth Stage Breakdown:")
    for item in report:
        print(
            f"  Stage {item['stage']} (Depth {item['depth']}): "
            f"Time = {item['time']:.6f}s | Nodes = {item['nodes']}"
        )
    print(f"  Total: Time = {total_time:.6f}s | Nodes = {total_nodes}")


def run_scenario(name: str, board: list[list[str]], current_player: str = "O") -> None:
    print(f"\n=== {name} ===")

    game = TicTacToe()
    set_board(game, board, current_player)

    print("Board:")
    print_board(game.board)

    ai_minimax = MinimaxAI(ai_player="O", human_player="X", difficulty="hard")
    ai_alphabeta = MinimaxAI(ai_player="O", human_player="X", difficulty="hard")

    best_move_mini, score_mini, nodes_mini, time_mini, stages_mini = ai_minimax.get_best_move(
        game, use_alpha_beta=False
    )
    best_move_ab, score_ab, nodes_ab, time_ab, stages_ab = ai_alphabeta.get_best_move(
        game, use_alpha_beta=True
    )

    print("\nMinimax Result:")
    print(f"Best Move: {best_move_mini}")
    print(f"Score: {score_mini}")
    print(f"Nodes Explored: {nodes_mini}")
    print(f"Total Time: {time_mini:.6f}s")
    print_depth_stage_report(stages_mini, time_mini, nodes_mini)

    print("\nAlpha-Beta Result:")
    print(f"Best Move: {best_move_ab}")
    print(f"Score: {score_ab}")
    print(f"Nodes Explored: {nodes_ab}")
    print(f"Total Time: {time_ab:.6f}s")
    print_depth_stage_report(stages_ab, time_ab, nodes_ab)


def main() -> None:
    scenario_1 = [
        ["O", "O", " "],
        ["X", "X", " "],
        [" ", " ", " "]
    ]

    scenario_2 = [
        ["X", "X", " "],
        ["O", " ", " "],
        [" ", "O", " "]
    ]

    scenario_3 = [
        ["X", "O", "X"],
        ["X", "O", " "],
        ["O", "X", " "]
    ]

    scenario_4 = [
        [" ", " ", " "],
        [" ", " ", " "],
        [" ", " ", " "]
    ]

    scenario_5 = [
        ["X", "O", "X"],
        [" ", "O", " "],
        [" ", "X", " "]
    ]

    run_scenario("Scenario 1 - Winning Move Available", scenario_1)
    run_scenario("Scenario 2 - Blocking Opponent Win", scenario_2)
    run_scenario("Scenario 3 - Forced Draw Situation", scenario_3)
    run_scenario("Scenario 4 - Opening Move Comparison", scenario_4)
    run_scenario("Scenario 5 - Mid-Game Performance Comparison", scenario_5)


if __name__ == "__main__":
    main()