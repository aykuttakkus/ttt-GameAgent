import tkinter as tk
from tkinter import messagebox
import random

from app.ai import MinimaxAI
from app.config import APP_TITLE, DIFFICULTY_LEVELS
from app.game import TicTacToe


class TicTacToeUI:
    """Tkinter-based graphical interface for the intelligent Tic-Tac-Toe agent."""

    WINDOW_BG = "#f3f4f8"
    PANEL_BG = "#ffffff"
    BORDER_COLOR = "#d6d9e0"
    TITLE_COLOR = "#111827"
    SUBTITLE_COLOR = "#4b5563"

    BUTTON_BG = "#111827"
    BUTTON_FG = "#ffffff"
    BUTTON_HOVER_BG = "#374151"

    CELL_BG = "#f8fafc"
    CELL_TEXT = "#111827"
    CELL_BORDER = "#4b5563"

    AI_HIGHLIGHT_1 = "#fde68a"
    AI_HIGHLIGHT_2 = "#fbbf24"

    DIVIDER_SINGLE = "-" * 34
    DIVIDER_DOUBLE = "=" * 34

    ENGINE_LABELS = {
        "minimax": "Minimax",
        "alphabeta": "Alpha-Beta",
        "alphabeta_optimized": "Optimized A-B",
    }

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title(APP_TITLE)
        self.root.configure(bg=self.WINDOW_BG)
        self.root.resizable(False, False)

        self.game = TicTacToe()

        self.engine_var = tk.StringVar(value="alphabeta_optimized")
        self.human_var = tk.StringVar(value="X")
        self.human_symbol = "X"
        self.difficulty_var = tk.StringVar(value="hard")

        self.ai = MinimaxAI(
            ai_player="O",
            human_player="X",
            difficulty=self.difficulty_var.get(),
            engine=self.engine_var.get(),
        )

        self.cell_canvases: list[list[tk.Canvas]] = []
        self.board_enabled = True

        self.ai_stage_times: list[float] = []
        self.ai_stage_nodes: list[int] = []
        self.last_display_eval: int | None = None

        self.last_ai_move: tuple[int, int] | None = None
        self.highlight_job: str | None = None
        self.highlight_on: bool = False

        self._build_start_screen()
        self._build_main_screen()

        self.main_container.grid_remove()
        self.start_frame.grid(row=0, column=0, padx=20, pady=20)

    def _make_label_button(
        self,
        parent: tk.Widget,
        text: str,
        command,
        width: int = 16,
        font: tuple = ("Arial", 12, "bold"),
        pady: int = 10,
    ) -> tk.Label:
        label = tk.Label(
            parent,
            text=text,
            font=font,
            width=width,
            bg=self.BUTTON_BG,
            fg=self.BUTTON_FG,
            padx=12,
            pady=pady,
            cursor="hand2",
            relief="flat"
        )

        def on_enter(_event):
            label.config(bg=self.BUTTON_HOVER_BG)

        def on_leave(_event):
            label.config(bg=self.BUTTON_BG)

        def on_click(_event):
            command()

        label.bind("<Enter>", on_enter)
        label.bind("<Leave>", on_leave)
        label.bind("<Button-1>", on_click)
        return label

    def _build_start_screen(self) -> None:
        self.start_frame = tk.Frame(self.root, bg=self.WINDOW_BG, padx=30, pady=30)

        card = tk.Frame(
            self.start_frame,
            bg=self.PANEL_BG,
            highlightbackground=self.BORDER_COLOR,
            highlightthickness=1,
            padx=30,
            pady=30
        )
        card.grid(row=0, column=0)

        title = tk.Label(
            card,
            text="Intelligent Tic-Tac-Toe",
            font=("Arial", 20, "bold"),
            bg=self.PANEL_BG,
            fg=self.TITLE_COLOR,
            pady=8
        )
        title.grid(row=0, column=0)

        self.chest_frame = tk.Frame(card, bg=self.PANEL_BG)
        self.chest_frame.grid(row=3, column=0, pady=(20, 10))

        self.chest_lbl = tk.Label(
            self.chest_frame,
            text="Click to Open Chest",
            font=("Arial", 12, "bold"),
            fg=self.SUBTITLE_COLOR,
            bg=self.PANEL_BG,
            cursor="hand2"
        )
        self.chest_lbl.grid(row=0, column=0, pady=(0, 4))

        self.chest_cv = tk.Canvas(
            self.chest_frame,
            width=120,
            height=90,
            bg=self.PANEL_BG,
            highlightthickness=0,
            cursor="hand2"
        )
        self.chest_cv.grid(row=1, column=0)

        self.chest_cv.create_rectangle(20, 40, 100, 80, fill="#8B4513", outline="#5C3A21", width=3)
        self.chest_cv.create_line(20, 50, 100, 50, fill="#A0522D", width=2)
        self.chest_cv.create_line(20, 60, 100, 60, fill="#A0522D", width=2)
        self.chest_cv.create_line(20, 70, 100, 70, fill="#A0522D", width=2)

        self.chest_cv.create_rectangle(55, 35, 65, 50, fill="#FFD700", outline="#DAA520", width=2)
        self.chest_cv.create_oval(58, 40, 62, 45, fill="#000000")

        self.lid_id = self.chest_cv.create_rectangle(20, 15, 100, 40, fill="#A0522D", outline="#5C3A21", width=3)
        self.lid_trim = self.chest_cv.create_rectangle(20, 35, 100, 40, fill="#8B4513", outline="", width=0)

        self.chest_state = 0

        def animate_lid(event=None):
            if self.chest_state > 0:
                return
            self.chest_state = 1
            self.chest_lbl.config(text="Opening...")
            _animate_chest_loop()

        def _animate_chest_loop():
            if self.chest_state <= 12:
                self.chest_cv.move(self.lid_id, 0, -2.5)
                self.chest_cv.move(self.lid_trim, 0, -2.5)
                self.chest_state += 1
                self.root.after(25, _animate_chest_loop)
            else:
                self.root.after(300, self._start_case_animation)

        self.chest_cv.bind("<Button-1>", animate_lid)
        self.chest_lbl.bind("<Button-1>", animate_lid)

    def _start_case_animation(self) -> None:
        if hasattr(self, "chest_frame"):
            self.chest_frame.grid_remove()
        elif hasattr(self, "start_button"):
            self.start_button.grid_remove()

        self.anim_canvas = tk.Canvas(
            self.start_frame,
            width=360,
            height=100,
            bg=self.PANEL_BG,
            highlightthickness=1,
            highlightbackground=self.BORDER_COLOR
        )
        self.anim_canvas.grid(row=3, column=0, pady=(16, 0))

        self.items = [random.choice(["X", "O"]) for _ in range(50)]
        self.velocity = random.uniform(30.0, 45.0)
        self.offset_x = 0.0
        self.item_width = 80

        self._animate_roll()

    def _draw_roll_state(self) -> None:
        self.anim_canvas.delete("all")
        center_x = 180

        for i, item in enumerate(self.items):
            x_pos = (i * self.item_width) - self.offset_x
            if -self.item_width < x_pos < 360 + self.item_width:
                fill_color = self.BUTTON_BG if item == "X" else self.SUBTITLE_COLOR
                self.anim_canvas.create_rectangle(
                    x_pos, 10, x_pos + self.item_width - 4, 90,
                    fill=fill_color, outline=""
                )
                self.anim_canvas.create_text(
                    x_pos + (self.item_width - 4) / 2, 50,
                    text=item, font=("Arial", 28, "bold"), fill="white"
                )

        self.anim_canvas.create_line(center_x, 0, center_x, 100, fill="#ef4444", width=4)

    def _animate_roll(self) -> None:
        self.offset_x += self.velocity
        self.velocity *= 0.985

        if self.offset_x > (len(self.items) * self.item_width) - 360:
            self.offset_x = (len(self.items) * self.item_width) - 360
            self.velocity = 0

        self._draw_roll_state()

        if self.velocity > 0.5:
            self.root.after(16, self._animate_roll)
        else:
            self._finalize_roll()

    def _finalize_roll(self) -> None:
        center_item_index = int((self.offset_x + 180) / self.item_width)
        if center_item_index >= len(self.items):
            center_item_index = len(self.items) - 1

        winner = self.items[center_item_index]
        self.human_symbol = winner
        self.human_var.set(winner)

        self.start_frame.update()

        result_label = tk.Label(
            self.start_frame,
            text=f"Side Selected: {winner}",
            font=("Arial", 16, "bold"),
            bg=self.WINDOW_BG,
            fg=self.TITLE_COLOR,
            pady=12
        )
        result_label.grid(row=4, column=0)

        self.devam_button = self._make_label_button(
            self.start_frame,
            text="Continue",
            command=lambda: [
                result_label.grid_remove(),
                self.anim_canvas.grid_remove(),
                self.devam_button.grid_remove(),
                self.show_main_screen()
            ],
            width=16,
            font=("Arial", 13, "bold"),
            pady=10
        )
        self.devam_button.grid(row=5, column=0)

    def _build_main_screen(self) -> None:
        self.main_container = tk.Frame(self.root, bg=self.WINDOW_BG)
        self.main_container.grid(row=0, column=0, padx=10, pady=6)

        self.left_frame = tk.Frame(self.main_container, bg=self.WINDOW_BG, padx=12, pady=12)
        self.left_frame.grid(row=0, column=0, sticky="n")

        self.right_frame = tk.Frame(self.main_container, bg=self.WINDOW_BG, padx=24, pady=0)
        self.right_frame.grid(row=0, column=1, sticky="n")

        self.header_frame = tk.LabelFrame(
            self.left_frame,
            text="Game Status",
            bg=self.PANEL_BG,
            fg=self.TITLE_COLOR,
            font=("Arial", 11, "bold"),
            padx=12,
            pady=10,
            bd=1,
            relief="solid"
        )
        self.header_frame.grid(row=0, column=0, columnspan=3, sticky="ew", pady=(0, 10))

        self.status_label = tk.Label(
            self.header_frame,
            text="Your turn (X)",
            font=("Arial", 15, "bold"),
            fg=self.TITLE_COLOR,
            bg=self.PANEL_BG,
            pady=4
        )
        self.status_label.grid(row=0, column=0, sticky="w")

        self.info_label = tk.Label(
            self.header_frame,
            text="Engine: Optimized A-B | Difficulty: hard",
            font=("Arial", 10),
            fg=self.SUBTITLE_COLOR,
            bg=self.PANEL_BG,
            justify="left",
            anchor="w",
            pady=4
        )
        self.info_label.grid(row=1, column=0, sticky="w")

        self.control_frame = tk.LabelFrame(
            self.left_frame,
            text="Settings",
            bg=self.PANEL_BG,
            fg=self.TITLE_COLOR,
            font=("Arial", 11, "bold"),
            padx=12,
            pady=10,
            bd=1,
            relief="solid"
        )
        self.control_frame.grid(row=1, column=0, columnspan=3, sticky="ew", pady=(0, 10))

        self.board_frame = tk.LabelFrame(
            self.left_frame,
            text="Board",
            bg=self.PANEL_BG,
            fg=self.TITLE_COLOR,
            font=("Arial", 11, "bold"),
            padx=16,
            pady=16,
            bd=1,
            relief="solid"
        )
        self.board_frame.grid(row=2, column=0, columnspan=3, pady=(0, 10))

        self.actions_frame = tk.Frame(self.left_frame, bg=self.WINDOW_BG)
        self.actions_frame.grid(row=3, column=0, columnspan=3, pady=(0, 6))

        self.create_controls()
        self.create_board()

        self.restart_button = self._make_label_button(
            self.actions_frame,
            text="Restart Game",
            command=self.restart_game,
            width=16,
            font=("Arial", 12, "bold"),
            pady=8
        )
        self.restart_button.grid(row=0, column=0, padx=6)

        self.records_title = tk.Label(
            self.right_frame,
            text="AI Turn Timings",
            font=("Arial", 16, "bold"),
            fg=self.TITLE_COLOR,
            bg=self.WINDOW_BG,
            pady=0
        )
        self.records_title.grid(row=0, column=0, columnspan=3, sticky="n")

        self.records_hint = tk.Label(
            self.right_frame,
            text="Live timing and node usage for each engine.",
            font=("Arial", 10),
            fg=self.SUBTITLE_COLOR,
            bg=self.WINDOW_BG,
            pady=1
        )
        self.records_hint.grid(row=1, column=0, columnspan=3, pady=(2, 4), sticky="n")

        self.minimax_frame, self.minimax_text = self._create_record_panel("Minimax", 0)
        self.alphabeta_frame, self.alphabeta_text = self._create_record_panel("Alpha-Beta", 1)
        self.optimized_frame, self.optimized_text = self._create_record_panel("Optimized A-B", 2)

        self.minimax_text.insert("1.0", "-\n")
        self.alphabeta_text.insert("1.0", "-\n")
        self.optimized_text.insert("1.0", "-\n")

    def show_main_screen(self) -> None:
        self.start_frame.grid_remove()
        self.main_container.grid()
        self.start_new_game()

    def _create_record_panel(self, title: str, column: int) -> tuple[tk.Frame, tk.Text]:
        outer = tk.Frame(self.right_frame, bg=self.WINDOW_BG)
        outer.grid(row=2, column=column, padx=8, pady=0, sticky="n")

        title_label = tk.Label(
            outer,
            text=title,
            font=("Arial", 32, "bold"),
            bg=self.WINDOW_BG,
            fg=self.TITLE_COLOR,
            pady=0
        )
        title_label.grid(row=0, column=0, sticky="n")

        panel = tk.Frame(
            outer,
            bg=self.PANEL_BG,
            highlightbackground=self.BORDER_COLOR,
            highlightthickness=1,
            padx=8,
            pady=8
        )
        panel.grid(row=1, column=0, pady=(2, 0), sticky="n")

        text = tk.Text(
            panel,
            width=34,
            height=34,
            font=("Courier", 11),
            wrap="word",
            bg="#fcfcff",
            fg="#111827",
            bd=0,
            highlightthickness=1,
            highlightbackground=self.BORDER_COLOR,
            padx=8,
            pady=8
        )
        text.grid(row=0, column=0)

        return outer, text

    def create_controls(self) -> None:
        self.control_frame.grid_columnconfigure(0, minsize=70)
        self.control_frame.grid_columnconfigure(4, weight=1)

        engine_label = tk.Label(
            self.control_frame,
            text="Engine:",
            font=("Arial", 10, "bold"),
            bg=self.PANEL_BG,
            fg=self.TITLE_COLOR
        )
        engine_label.grid(row=0, column=0, padx=6, pady=4, sticky="w")

        minimax_radio = tk.Radiobutton(
            self.control_frame,
            text="Minimax",
            variable=self.engine_var,
            value="minimax",
            command=self.update_info_label_idle,
            bg=self.PANEL_BG,
            fg="#111827",
            selectcolor=self.PANEL_BG,
            activebackground=self.PANEL_BG
        )
        minimax_radio.grid(row=0, column=1, padx=6, pady=4, sticky="w")

        alphabeta_radio = tk.Radiobutton(
            self.control_frame,
            text="Alpha-Beta",
            variable=self.engine_var,
            value="alphabeta",
            command=self.update_info_label_idle,
            bg=self.PANEL_BG,
            fg="#111827",
            selectcolor=self.PANEL_BG,
            activebackground=self.PANEL_BG
        )
        alphabeta_radio.grid(row=0, column=2, padx=6, pady=4, sticky="w")

        optimized_radio = tk.Radiobutton(
            self.control_frame,
            text="Optimized A-B",
            variable=self.engine_var,
            value="alphabeta_optimized",
            command=self.update_info_label_idle,
            bg=self.PANEL_BG,
            fg="#111827",
            selectcolor=self.PANEL_BG,
            activebackground=self.PANEL_BG
        )
        optimized_radio.grid(row=0, column=3, padx=6, pady=4, sticky="w")

        side_label = tk.Label(
            self.control_frame,
            text="Side:",
            font=("Arial", 10, "bold"),
            bg=self.PANEL_BG,
            fg=self.TITLE_COLOR
        )
        side_label.grid(row=1, column=0, padx=6, pady=4, sticky="w")

        human_x_radio = tk.Radiobutton(
            self.control_frame,
            text="X (You Start)",
            variable=self.human_var,
            value="X",
            bg=self.PANEL_BG,
            fg="#111827",
            selectcolor=self.PANEL_BG,
            activebackground=self.PANEL_BG
        )
        human_x_radio.grid(row=1, column=1, padx=6, pady=4, sticky="w")

        human_o_radio = tk.Radiobutton(
            self.control_frame,
            text="O (AI Starts)",
            variable=self.human_var,
            value="O",
            bg=self.PANEL_BG,
            fg="#111827",
            selectcolor=self.PANEL_BG,
            activebackground=self.PANEL_BG
        )
        human_o_radio.grid(row=1, column=2, columnspan=2, padx=6, pady=4, sticky="w")

        difficulty_label = tk.Label(
            self.control_frame,
            text="Difficulty:",
            font=("Arial", 10, "bold"),
            bg=self.PANEL_BG,
            fg=self.TITLE_COLOR
        )
        difficulty_label.grid(row=2, column=0, padx=6, pady=4, sticky="w")

        difficulty_menu = tk.OptionMenu(
            self.control_frame,
            self.difficulty_var,
            *DIFFICULTY_LEVELS,
            command=lambda _: self.update_info_label_idle()
        )
        difficulty_menu.config(
            width=12,
            bg="#e5e7eb",
            fg="#111827",
            activebackground="#d1d5db",
            activeforeground="#111827",
            relief="flat",
            highlightthickness=0
        )
        difficulty_menu["menu"].config(bg="white", fg="#111827")
        difficulty_menu.grid(row=2, column=1, columnspan=2, padx=6, pady=4, sticky="w")

    def create_board(self) -> None:
        cell_size = 118
        pad = 8
        border = 4

        for row in range(3):
            row_cells: list[tk.Canvas] = []
            for col in range(3):
                canvas = tk.Canvas(
                    self.board_frame,
                    width=cell_size,
                    height=cell_size,
                    bg=self.PANEL_BG,
                    highlightthickness=0,
                    bd=0
                )
                canvas.grid(row=row, column=col, padx=pad, pady=pad)

                rect_id = canvas.create_rectangle(
                    border,
                    border,
                    cell_size - border,
                    cell_size - border,
                    fill=self.CELL_BG,
                    outline=self.CELL_BORDER,
                    width=4
                )
                text_id = canvas.create_text(
                    cell_size // 2,
                    cell_size // 2,
                    text="",
                    fill=self.CELL_TEXT,
                    font=("Arial", 28, "bold")
                )

                canvas.rect_id = rect_id
                canvas.text_id = text_id
                canvas.bind("<Button-1>", lambda _e, r=row, c=col: self.handle_human_move(r, c))

                row_cells.append(canvas)
            self.cell_canvases.append(row_cells)

    def update_board(self) -> None:
        for row in range(3):
            for col in range(3):
                value = self.game.board[row][col]
                self.cell_canvases[row][col].itemconfig(
                    self.cell_canvases[row][col].text_id,
                    text=value
                )
        self._refresh_cell_colors()

    def _refresh_cell_colors(self) -> None:
        for row in range(3):
            for col in range(3):
                fill = self.CELL_BG
                if self.last_ai_move == (row, col):
                    fill = self.AI_HIGHLIGHT_2 if self.highlight_on else self.AI_HIGHLIGHT_1

                canvas = self.cell_canvases[row][col]
                canvas.itemconfig(canvas.rect_id, fill=fill)

    def disable_board(self) -> None:
        self.board_enabled = False

    def enable_board(self) -> None:
        self.board_enabled = True

    def stop_highlight_animation(self) -> None:
        if self.highlight_job is not None:
            self.root.after_cancel(self.highlight_job)
            self.highlight_job = None

    def reset_last_ai_highlight(self) -> None:
        self.stop_highlight_animation()
        self.last_ai_move = None
        self.highlight_on = False
        self._refresh_cell_colors()

    def _pulse_last_ai_move(self) -> None:
        if self.last_ai_move is None:
            return
        self.highlight_on = not self.highlight_on
        self._refresh_cell_colors()
        self.highlight_job = self.root.after(350, self._pulse_last_ai_move)

    def highlight_last_ai_move(self, row: int, col: int) -> None:
        self.reset_last_ai_highlight()
        self.last_ai_move = (row, col)
        self.highlight_on = False
        self._pulse_last_ai_move()

    def get_engine_name(self) -> str:
        return self.ENGINE_LABELS[self.engine_var.get()]

    def get_active_text_widget(self) -> tk.Text:
        engine = self.engine_var.get()
        if engine == "minimax":
            return self.minimax_text
        if engine == "alphabeta":
            return self.alphabeta_text
        return self.optimized_text

    def update_info_label_idle(self) -> None:
        self.info_label.config(
            text=f"Engine: {self.get_engine_name()} | Difficulty: {self.difficulty_var.get().capitalize()}"
        )

    def clear_active_panel_for_new_game(self) -> None:
        text_widget = self.get_active_text_widget()
        content = text_widget.get("1.0", "end-1c").strip()
        if content == "-":
            text_widget.delete("1.0", tk.END)
        else:
            text_widget.insert(tk.END, f"{self.DIVIDER_DOUBLE}\n{self.DIVIDER_DOUBLE}\n")
            text_widget.see(tk.END)

    def append_live_stage(self, elapsed_time: float, nodes: int, eval_score: int) -> None:
        text_widget = self.get_active_text_widget()
        stage_number = len(self.ai_stage_times)
        label = f"Stage {stage_number}:"
        text_widget.insert(
            tk.END,
            f"{label:<10} {elapsed_time:.6f}s | Nodes: {nodes:<5} | Eval: {eval_score:+d}\n"
        )
        text_widget.see(tk.END)

    def append_total_summary(self) -> None:
        text_widget = self.get_active_text_widget()
        total_time = sum(self.ai_stage_times)
        total_nodes = sum(self.ai_stage_nodes)
        eval_text = f"{self.last_display_eval:+d}" if self.last_display_eval is not None else "-"

        text_widget.insert(tk.END, f"{self.DIVIDER_SINGLE}\n")
        text_widget.insert(
            tk.END,
            f"{'Total:':<10} {total_time:.6f}s | Nodes: {total_nodes:<5} | Eval: {eval_text}\n\n"
        )
        text_widget.see(tk.END)

    def start_new_game(self) -> None:
        self.game.reset()

        self.human_symbol = self.human_var.get()
        ai_symbol = "O" if self.human_symbol == "X" else "X"

        self.ai = MinimaxAI(
            ai_player=ai_symbol,
            human_player=self.human_symbol,
            difficulty=self.difficulty_var.get(),
            engine=self.engine_var.get(),
        )

        self.ai_stage_times = []
        self.ai_stage_nodes = []
        self.last_display_eval = None
        self.reset_last_ai_highlight()

        self.update_board()
        self.enable_board()
        self.update_info_label_idle()
        self.clear_active_panel_for_new_game()

        self.game.current_player = "X"

        if self.human_symbol == "X":
            self.status_label.config(text=f"Your turn ({self.human_symbol})")
        else:
            self.status_label.config(text=f"AI starts ({ai_symbol})")
            self.root.update()
            self.handle_ai_move()

    def handle_human_move(self, row: int, col: int) -> None:
        if not self.board_enabled:
            return
        if self.game.is_game_over():
            return
        if self.game.current_player != self.human_symbol:
            return

        if self.game.make_move(row, col, self.human_symbol):
            self.reset_last_ai_highlight()
            self.update_board()

            if self.check_game_end():
                return

            self.game.current_player = self.ai.ai_player
            self.status_label.config(text=f"AI is thinking ({self.ai.ai_player})...")
            self.root.update()
            self.handle_ai_move()

    def handle_ai_move(self) -> None:
        best_move, best_score, nodes, elapsed_time, _ = self.ai.get_best_move(self.game)

        if best_move is not None:
            row, col = best_move
            self.game.make_move(row, col, self.ai.ai_player)

        display_score = self.ai.to_lecture_score(best_score)
        self.last_display_eval = display_score

        self.ai_stage_times.append(elapsed_time)
        self.ai_stage_nodes.append(nodes)
        self.append_live_stage(elapsed_time, nodes, display_score)

        self.update_board()

        if best_move is not None:
            self.highlight_last_ai_move(row, col)

        if self.check_game_end():
            return

        self.game.current_player = self.human_symbol
        self.status_label.config(text=f"Your turn ({self.human_symbol})")

    def finalize_live_panel(self) -> None:
        if self.ai_stage_times:
            self.append_total_summary()

    def check_game_end(self) -> bool:
        winner = self.game.check_winner()

        if winner == self.human_symbol:
            self.status_label.config(text="You Win!")
            self.disable_board()
            self.finalize_live_panel()
            messagebox.showinfo("Game Over", "Congratulations, You Win!")
            return True

        if winner == self.ai.ai_player:
            self.status_label.config(text="AI Wins!")
            self.disable_board()
            self.finalize_live_panel()
            messagebox.showinfo("Game Over", "AI Wins!")
            return True

        if self.game.is_draw():
            self.status_label.config(text="It's a draw!")
            self.disable_board()
            self.finalize_live_panel()
            messagebox.showinfo("Game Over", "It's a draw!")
            return True

        return False

    def restart_game(self) -> None:
        self.start_new_game()