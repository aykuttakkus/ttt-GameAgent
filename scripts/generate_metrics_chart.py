import sys
import os
import subprocess

try:
    import matplotlib.pyplot as plt
    import numpy as np
except ImportError:
    print("Installing matplotlib and numpy...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "matplotlib", "numpy"])
    import matplotlib.pyplot as plt
    import numpy as np

def generate_visual_metrics():
    # Data Data
    scenarios = ["Empty Board\n(First Move)", "Early Game\n(Standard Open)", "Mid Game\n(Complex State)", "Imminent Block\n(Immediate Threat)"]

    # Nodes
    nodes = {
        "Minimax": [549945, 7331, 149, 1018],
        "Alpha-Beta": [16553, 1748, 63, 257],
        "Optimized A-B": [434, 199, 1, 1]
    }

    # Times
    times = {
        "Minimax": [2.5407, 0.0340, 0.0006, 0.0045],
        "Alpha-Beta": [0.0787, 0.0083, 0.0002, 0.0016],
        "Optimized A-B": [0.0097, 0.0043, 0.00001, 0.00005]
    }

    fig, axes = plt.subplots(2, 1, figsize=(10, 10))

    # -----------------
    # 1. Node Comparison (Log Scale)
    # -----------------
    x = np.arange(len(scenarios))
    width = 0.25

    ax1 = axes[0]
    rects1 = ax1.bar(x - width, nodes["Minimax"], width, label='Minimax', color='#ef4444')
    rects2 = ax1.bar(x, nodes["Alpha-Beta"], width, label='Alpha-Beta', color='#f59e0b')
    rects3 = ax1.bar(x + width, nodes["Optimized A-B"], width, label='Optimized A-B', color='#10b981')

    ax1.set_ylabel('Nodes Explored (Logarithmic Scale)')
    ax1.set_title('Algorithmic Node Evaluation Comparison', fontweight='bold', pad=15)
    ax1.set_xticks(x)
    ax1.set_xticklabels(scenarios)
    ax1.legend()
    ax1.set_yscale('log')

    def autolabel(rects, ax):
        for rect in rects:
            height = rect.get_height()
            ax.annotate('{}'.format(int(height)),
                        xy=(rect.get_x() + rect.get_width() / 2, height),
                        xytext=(0, 3),
                        textcoords="offset points",
                        ha='center', va='bottom', fontsize=8, rotation=90)
            
    # -----------------
    # 2. Table Render
    # -----------------
    ax2 = axes[1]
    ax2.axis('tight')
    ax2.axis('off')

    # Prepare table data
    cell_text = []
    for i, scenario in enumerate(["Empty Board (First Move)", "Early Game (Standard)", "Mid Game (Complex)", "Imminent Block (Threat)"]):
        cell_text.append([scenario, "Minimax", f"{times['Minimax'][i]}s", str(nodes['Minimax'][i])])
        cell_text.append(["", "Alpha-Beta", f"{times['Alpha-Beta'][i]}s", str(nodes['Alpha-Beta'][i])])
        cell_text.append(["", "Optimized A-B", f"{times['Optimized A-B'][i]}s", str(nodes['Optimized A-B'][i])])

    col_labels = ['Scenario', 'Algorithm', 'Duration (s)', 'Explored Nodes']
    table = ax2.table(cellText=cell_text, colLabels=col_labels, loc='center', cellLoc='center')
    table.auto_set_font_size(False)
    table.set_fontsize(10)
    table.scale(1.2, 1.5)

    # Styling table
    for (row, col), cell in table.get_celld().items():
        if row == 0:
            cell.set_text_props(weight='bold', color='white')
            cell.set_facecolor('#1f2937')
        elif row % 3 == 0:
            cell.set_facecolor('#f3f4f6')

    plt.tight_layout()
    
    # Save to metrics folder
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    output_path = os.path.join(base_dir, "metrics", "algorithm_metrics_visual.png")
    
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    print(f"Visual metrics successfully saved to: {output_path}")

if __name__ == "__main__":
    generate_visual_metrics()
