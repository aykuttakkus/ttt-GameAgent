# Intelligent Tic-Tac-Toe Agent

![Project Banner](docs/banner.png)

## Overview
This project is an advanced **Tic-Tac-Toe AI Agent** developed to demonstrate core principles of Game Theory and Artificial Intelligence. It features a high-performance engine capable of perfect play, wrapped in a polished graphical user interface with real-time analytics.

---

## 🚀 Key Features
- **Unbeatable AI**: Powered by optimized search algorithms ensuring optimal moves.
- **Dynamic Difficulty**: Three levels of difficulty (Easy, Medium, Hard/Unbeatable).
- **Multiple Engines**: Compare performance between standard Minimax and Alpha-Beta variants.
- **Live Analytics**: Real-time display of nodes explored, search depth, and evaluation scores.
- **Modern GUI**: Sleek Tkinter-based interface with animations and side-selection mini-games.

---

## 🧠 Technical Deep Dive

### Core Algorithms
The AI engine implements several classical and optimized decision-making algorithms:

1.  **Minimax Algorithm**: A recursive search that builds the full game tree to find the move that maximizes the minimum gain.
2.  **Alpha-Beta Pruning**: An optimization that significantly reduces the number of nodes evaluated by "pruning" branches that cannot possibly influence the final decision.
3.  **Optimized Alpha-Beta**: Our flagship engine featuring:
    *   **Transposition Tables**: Caching board states to avoid redundant calculations.
    *   **Symmetry Handling**: Canonical board representation that treats rotations and reflections of the same board state as identical, cutting the search space by up to 8x.
    *   **Move Ordering (Heuristics)**: Sorting available moves (wins first, blocks second) to maximize the efficiency of Alpha-Beta pruning.

### Performance Benchmarking
The application includes a side-panel for real-time benchmarking, allowing users to see the efficiency gains between different algorithms in terms of **Execution Time** and **Total Nodes Explored**.

---

## 📂 Project Structure
```text
ttt-GameAgent/
├── app/
│   ├── ai.py        # Core AI algorithms & search logic
│   ├── game.py      # Game state representation and rules
│   ├── ui.py        # Tkinter-based user interface
│   ├── config.py    # Global constants and settings
│   └── models.py    # Shared data structures
├── docs/            # Project documentation and assets
├── tests/           # Automated test suites
├── main.py          # Application entry point
└── requirements.txt # Project dependencies
```

---

## 🛠️ Installation & Usage

### Prerequisites
- Python 3.8+
- (Optional) Virtual Environment

### Setup
1. Clone the repository:
   ```bash
   git clone https://github.com/yourusername/ttt-GameAgent.git
   cd ttt-GameAgent
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the application:
   ```bash
   python main.py
   ```

---

## 📝 License
This project is for educational purposes under the MIT License.
