from __future__ import annotations

import math
import random
import time
from dataclasses import dataclass

from app.config import DEFAULT_DIFFICULTY, MEDIUM_DEPTH_LIMIT
from app.game import TicTacToe
from app.models import Move


@dataclass
class TTEntry:
    """Transposition table entry."""
    value: int
    bound: str  # "exact", "lower", "upper"


class MinimaxAI:
    """
    AI engine with three modes:
    1. minimax
    2. alphabeta
    3. alphabeta_optimized
    """

    def __init__(
        self,
        ai_player: str = "O",
        human_player: str = "X",
        difficulty: str = DEFAULT_DIFFICULTY,
        engine: str = "alphabeta_optimized",
    ) -> None:
        self.ai_player = ai_player
        self.human_player = human_player
        self.difficulty = difficulty
        self.engine = engine

        self.nodes_explored: int = 0
        self.transposition_table: dict[tuple, TTEntry] = {}
        self.depth_timings: dict[int, float] = {}
        self.depth_nodes: dict[int, int] = {}

    def reset_stats(self) -> None:
        self.nodes_explored = 0
        self.transposition_table.clear()
        self.depth_timings.clear()
        self.depth_nodes.clear()

    def _track_depth_stats(self, depth: int, elapsed: float) -> None:
        self.depth_timings[depth] = self.depth_timings.get(depth, 0.0) + elapsed
        self.depth_nodes[depth] = self.depth_nodes.get(depth, 0) + 1

    def evaluate(self, game: TicTacToe, depth: int = 0) -> int:
        """
        Depth-aware terminal evaluation.

        Lecture baseline:
        - win  -> +10
        - loss -> -10
        - draw -> 0

        In this project, the same idea is generalized relative to the AI player:
        - AI win    -> 10 - depth
        - Human win -> depth - 10
        - Draw      -> 0

        This preserves the classic Minimax scoring logic while also preferring
        faster wins and slower losses.
        """
        winner = game.check_winner()

        if winner == self.ai_player:
            return 10 - depth
        if winner == self.human_player:
            return depth - 10
        return 0

    def to_lecture_score(self, raw_score: int) -> int:
        """
        Convert the internal AI-relative score into the lecture-style convention.

        - X as maximizer  -> positive
        - O as minimizer  -> negative
        """
        return raw_score if self.ai_player == "X" else -raw_score

    def _cache_key_basic(self, game: TicTacToe, is_maximizing: bool, depth: int) -> tuple:
        return (game.serialize(), is_maximizing, depth)

    def _canonical_board_key(self, game: TicTacToe, is_maximizing: bool, depth: int) -> tuple:
        """
        Symmetry-aware key:
        all 8 board symmetries are generated, and the lexicographically smallest
        representation is used as the canonical key.
        """
        board = game.board
        transforms: list[tuple[tuple[str, ...], ...]] = []

        def rotate(b: list[list[str]]) -> list[list[str]]:
            return [list(row) for row in zip(*b[::-1])]

        def reflect(b: list[list[str]]) -> list[list[str]]:
            return [row[::-1] for row in b]

        current = [row[:] for row in board]
        for _ in range(4):
            transforms.append(tuple(tuple(r) for r in current))
            reflected = reflect(current)
            transforms.append(tuple(tuple(r) for r in reflected))
            current = rotate(current)

        canonical = min(transforms)
        return (canonical, is_maximizing, depth)

    def _winning_moves_for(self, game: TicTacToe, player: str) -> list[Move]:
        winning_moves: list[Move] = []
        for move in game.get_available_moves():
            row, col = move
            new_game = game.clone()
            new_game.make_move(row, col, player)
            if new_game.check_winner() == player:
                winning_moves.append(move)
        return winning_moves

    def _ordered_moves_optimized(self, game: TicTacToe) -> list[Move]:
        """
        Strong move ordering:
        - immediate wins
        - immediate blocks
        - fallback to game heuristic ordering
        """
        available = set(game.get_available_moves())
        ordered: list[Move] = []
        used: set[Move] = set()

        for move in self._winning_moves_for(game, self.ai_player):
            if move in available and move not in used:
                ordered.append(move)
                used.add(move)

        for move in self._winning_moves_for(game, self.human_player):
            if move in available and move not in used:
                ordered.append(move)
                used.add(move)

        for move in game.get_ordered_moves():
            if move in available and move not in used:
                ordered.append(move)
                used.add(move)

        return ordered

    def _get_urgent_tactical_move_info(self, game: TicTacToe) -> tuple[Move | None, str | None]:
        """
        Return urgent tactical move info.

        Returns:
        - (move, "win")   if AI has an immediate winning move
        - (move, "block") if AI must immediately block opponent's winning move
        - (None, None)    otherwise
        """
        ai_wins = self._winning_moves_for(game, self.ai_player)
        if ai_wins:
            return ai_wins[0], "win"

        human_wins = self._winning_moves_for(game, self.human_player)
        if human_wins:
            return human_wins[0], "block"

        return None, None

    def minimax(self, game: TicTacToe, is_maximizing: bool, depth: int = 0) -> int:
        node_start = time.perf_counter()
        self.nodes_explored += 1

        if game.is_game_over():
            score = self.evaluate(game, depth)
            self._track_depth_stats(depth, time.perf_counter() - node_start)
            return score

        if is_maximizing:
            best_score = -math.inf
            for row, col in game.get_ordered_moves():
                new_game = game.clone()
                new_game.make_move(row, col, self.ai_player)
                score = self.minimax(new_game, False, depth + 1)
                best_score = max(best_score, score)
        else:
            best_score = math.inf
            for row, col in game.get_ordered_moves():
                new_game = game.clone()
                new_game.make_move(row, col, self.human_player)
                score = self.minimax(new_game, True, depth + 1)
                best_score = min(best_score, score)

        final_score = int(best_score)
        self._track_depth_stats(depth, time.perf_counter() - node_start)
        return final_score

    def alpha_beta(
        self,
        game: TicTacToe,
        is_maximizing: bool,
        alpha: float = -math.inf,
        beta: float = math.inf,
        depth: int = 0,
    ) -> int:
        """
        Standard Alpha-Beta without transposition caching.
        Clean academic comparison version.
        """
        node_start = time.perf_counter()
        self.nodes_explored += 1

        if game.is_game_over():
            score = self.evaluate(game, depth)
            self._track_depth_stats(depth, time.perf_counter() - node_start)
            return score

        if is_maximizing:
            best_score = -math.inf
            for row, col in game.get_ordered_moves():
                new_game = game.clone()
                new_game.make_move(row, col, self.ai_player)
                score = self.alpha_beta(new_game, False, alpha, beta, depth + 1)
                best_score = max(best_score, score)
                alpha = max(alpha, best_score)
                if beta <= alpha:
                    break
        else:
            best_score = math.inf
            for row, col in game.get_ordered_moves():
                new_game = game.clone()
                new_game.make_move(row, col, self.human_player)
                score = self.alpha_beta(new_game, True, alpha, beta, depth + 1)
                best_score = min(best_score, score)
                beta = min(beta, best_score)
                if beta <= alpha:
                    break

        final_score = int(best_score)
        self._track_depth_stats(depth, time.perf_counter() - node_start)
        return final_score

    def alpha_beta_optimized(
        self,
        game: TicTacToe,
        is_maximizing: bool,
        alpha: float = -math.inf,
        beta: float = math.inf,
        depth: int = 0,
    ) -> int:
        """
        Optimized Alpha-Beta:
        - tactical move ordering
        - symmetry-aware transposition table
        - safe TT with exact/lower/upper bounds
        """
        node_start = time.perf_counter()
        self.nodes_explored += 1

        if game.is_game_over():
            score = self.evaluate(game, depth)
            self._track_depth_stats(depth, time.perf_counter() - node_start)
            return score

        alpha_orig = alpha
        beta_orig = beta

        cache_key = self._canonical_board_key(game, is_maximizing, depth)
        entry = self.transposition_table.get(cache_key)

        if entry is not None:
            if entry.bound == "exact":
                self._track_depth_stats(depth, time.perf_counter() - node_start)
                return entry.value
            if entry.bound == "lower":
                alpha = max(alpha, entry.value)
            elif entry.bound == "upper":
                beta = min(beta, entry.value)
            if alpha >= beta:
                self._track_depth_stats(depth, time.perf_counter() - node_start)
                return entry.value

        moves = self._ordered_moves_optimized(game)

        if is_maximizing:
            best_score = -math.inf
            for row, col in moves:
                new_game = game.clone()
                new_game.make_move(row, col, self.ai_player)
                score = self.alpha_beta_optimized(new_game, False, alpha, beta, depth + 1)
                best_score = max(best_score, score)
                alpha = max(alpha, best_score)
                if beta <= alpha:
                    break
        else:
            best_score = math.inf
            for row, col in moves:
                new_game = game.clone()
                new_game.make_move(row, col, self.human_player)
                score = self.alpha_beta_optimized(new_game, True, alpha, beta, depth + 1)
                best_score = min(best_score, score)
                beta = min(beta, best_score)
                if beta <= alpha:
                    break

        final_score = int(best_score)

        if final_score <= alpha_orig:
            bound = "upper"
        elif final_score >= beta_orig:
            bound = "lower"
        else:
            bound = "exact"

        self.transposition_table[cache_key] = TTEntry(final_score, bound)
        self._track_depth_stats(depth, time.perf_counter() - node_start)
        return final_score

    def _medium_search(self, game: TicTacToe, is_maximizing: bool, depth: int = 0) -> int:
        node_start = time.perf_counter()
        self.nodes_explored += 1

        if game.is_game_over():
            score = self.evaluate(game, depth)
            self._track_depth_stats(depth, time.perf_counter() - node_start)
            return score

        if depth >= MEDIUM_DEPTH_LIMIT:
            self._track_depth_stats(depth, time.perf_counter() - node_start)
            return 0

        if is_maximizing:
            best_score = -math.inf
            for row, col in game.get_ordered_moves():
                new_game = game.clone()
                new_game.make_move(row, col, self.ai_player)
                score = self._medium_search(new_game, False, depth + 1)
                best_score = max(best_score, score)
        else:
            best_score = math.inf
            for row, col in game.get_ordered_moves():
                new_game = game.clone()
                new_game.make_move(row, col, self.human_player)
                score = self._medium_search(new_game, True, depth + 1)
                best_score = min(best_score, score)

        final_score = int(best_score)
        self._track_depth_stats(depth, time.perf_counter() - node_start)
        return final_score

    def _score_move(self, game: TicTacToe, move: Move) -> int:
        row, col = move
        new_game = game.clone()
        new_game.make_move(row, col, self.ai_player)

        if self.difficulty == "easy":
            return 0

        if self.difficulty == "medium":
            return self._medium_search(new_game, False, depth=1)

        if self.engine == "minimax":
            return self.minimax(new_game, False, depth=1)

        if self.engine == "alphabeta":
            return self.alpha_beta(new_game, False, depth=1)

        return self.alpha_beta_optimized(new_game, False, depth=1)

    def get_stage_report(self) -> list[dict[str, float | int]]:
        report: list[dict[str, float | int]] = []

        for index, depth in enumerate(sorted(self.depth_timings.keys()), start=1):
            report.append(
                {
                    "stage": index,
                    "depth": depth,
                    "time": self.depth_timings.get(depth, 0.0),
                    "nodes": self.depth_nodes.get(depth, 0),
                }
            )

        return report

    def get_best_move(
        self,
        game: TicTacToe,
        use_alpha_beta: bool = True,
    ) -> tuple[Move | None, int, int, float, list[dict[str, float | int]]]:
        self.reset_stats()
        search_start = time.perf_counter()

        available_moves = game.get_available_moves()
        if not available_moves:
            elapsed_time = time.perf_counter() - search_start
            return None, 0, self.nodes_explored, elapsed_time, self.get_stage_report()

        if self.difficulty == "easy":
            best_move = random.choice(game.get_ordered_moves())
            elapsed_time = time.perf_counter() - search_start
            return best_move, 0, self.nodes_explored, elapsed_time, self.get_stage_report()

        # Optimized tactical shortcut:
        # - immediate win -> true winning score
        # - immediate block -> apply the block and compute the real resulting score
        if self.engine == "alphabeta_optimized":
            urgent_move, urgent_type = self._get_urgent_tactical_move_info(game)
            if urgent_move is not None:
                if urgent_type == "win":
                    elapsed_time = time.perf_counter() - search_start
                    return urgent_move, 10, 1, elapsed_time, self.get_stage_report()

                if urgent_type == "block":
                    simulated_game = game.clone()
                    simulated_game.make_move(urgent_move[0], urgent_move[1], self.ai_player)

                    block_score = self.alpha_beta_optimized(
                        simulated_game,
                        False,
                        depth=1,
                    )
                    elapsed_time = time.perf_counter() - search_start
                    return urgent_move, int(block_score), self.nodes_explored, elapsed_time, self.get_stage_report()

        if self.engine == "alphabeta_optimized":
            moves = self._ordered_moves_optimized(game)
        else:
            moves = game.get_ordered_moves()

        best_move: Move | None = None
        best_score = -math.inf

        for move in moves:
            score = self._score_move(game, move)
            if score > best_score:
                best_score = score
                best_move = move

        elapsed_time = time.perf_counter() - search_start
        return best_move, int(best_score), self.nodes_explored, elapsed_time, self.get_stage_report()