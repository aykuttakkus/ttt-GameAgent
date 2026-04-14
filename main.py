import tkinter as tk
from app.ui import TicTacToeUI


def main() -> None:
    root = tk.Tk()
    TicTacToeUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()