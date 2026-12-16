# AI-ARENA
Interactive Python &amp; Matplotlib desktop app that visually races, compares, and benchmarks 6 classical AI graph search algorithms (BFS, DFS, UCS, Bidirectional BFS, Greedy Best-First, and A*) side by side.

# AI Arena — Interactive Graph Search Visualizer & Benchmark

**AI Arena** is a Python and Matplotlib desktop application that runs, animates, and benchmarks six foundational Artificial Intelligence graph search algorithms side by side on the same weighted graph.

Instead of reading static terminal logs, you can watch each algorithm explore nodes step by step, toggle algorithms on or off live, inspect winning paths vs. wasted exploration, and compare runtime, path cost, and visited node counts in a ranked results table.

---

## Algorithms Included

| Algorithm | Category | Strategy / Priority | Optimal (Weighted)? |
| :--- | :--- | :--- | :--- |
| **BFS** | Uninformed | FIFO Queue (shortest hop count) | No (unweighted only) |
| **DFS** | Uninformed | LIFO Stack (deepest branch first) | No |
| **Uniform Cost Search (UCS)** | Uninformed | Min-Heap by cumulative path cost $g(n)$ | Yes |
| **Bidirectional BFS** | Uninformed | Simultaneous forward (`START`) & backward (`GOAL`) deques | No (unweighted only) |
| **Greedy Best-First Search** | Informed | Min-Heap by heuristic estimate $h(n)$ | No |
| **A\* Search** | Informed | Min-Heap by $f(n) = g(n) + h(n)$ | Yes (with admissible $h$) |

---

## Key Features

- **Side-by-Side Animated Race:** Replays every active algorithm's exploration trace simultaneously on a dark-themed multi-panel dashboard.
- **Post-Race Visual Diagnostics:**
  - **Green nodes & thick edges:** Final discovered path from `START` to `GOAL`
  - **Red nodes:** Explored off-path ("wasted") nodes
  - **Grey nodes:** Unvisited nodes pruned or never reached
- **Interactive Algorithm Sidebar:** Check or uncheck any combination of algorithms; the grid dynamically resizes between 1-, 2-, and 3-column layouts.
- **Automatic Layered Graph Layout:** Positions nodes left-to-right by BFS depth from `START` and orders vertical placement by neighbor mean height to minimize edge crossings.
- **300-Run Microsecond Benchmarking:** Measures each algorithm 300 times via `time.perf_counter()` before opening the GUI so rendering overhead never distorts execution timings, then opens a ranked **Results** window sorted fastest-first.
- **Built-in & Custom CSV Graph Support:** Includes a default 12-node weighted graph (`A` to `L`) and supports loading custom directed or undirected graphs from a CSV file.

---

## Getting Started

### Prerequisites
- Python 3.8+
- `matplotlib`

Install the only external dependency:
```bash
pip install matplotlib
```

### Run the Application
```bash
python AI_ARENA.py
```

1. Use the **Algorithms** sidebar on the right to select which search strategies to compare.
2. Click **START RACE** to animate the exploration step by step.
3. Once all algorithms finish, inspect the color-coded panels and the **AI Arena - Results** comparison table.

---

## Custom CSV Graph Format

To load your own graph, set `CSV_FILE = "graph.csv"` at the top of `AI_ARENA.py`.

```csv
node,connections,heuristic
A,D:3;C:2;B:4,7
B,E:3;F:6;K:2,7
C,F:3;G:4,5
J,,0
```

- **`node`**: Unique node label (required).
- **`connections`**: Semicolon-separated `neighbor:weight` pairs (optional; weight defaults to `1` if omitted).
- **`heuristic`**: Estimated distance from the node to `GOAL` (optional; defaults to `0`).

---

## Configuration (`AI_ARENA.py`)

All parameters can be adjusted at the top of `AI_ARENA.py`:

```python
START = "A"          # Start node
GOAL = "J"           # Target goal node
UNDIRECTED = True    # Automatically mirrors edges when True
CSV_FILE = ""        # Path to external CSV file (leave empty for built-in graph)
STEP_MS = 600        # Animation speed in milliseconds per frame
TIMING_RUNS = 300    # Number of runs averaged for benchmark timing
FIGURE_SIZE = (13, 7)# Main window size in inches
```

---

## Architecture Overview

- **Backend (Pure Python):** `read_csv()`, `prepare()`, `layout()`, `measure()`, and all six search functions contain zero GUI dependencies—taking standard Python dictionaries and returning `(path, trace)` tuples.
- **Frontend (`Arena` class):** Manages the Matplotlib figure, clickable sidebar checkboxes, dynamic `GridSpec` layout, timer-driven animation loop, and results table rendering.
