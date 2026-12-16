# NAME     : MUHAMMAD AETSAM EAZAZ
# CLASS    : BSAI-F25-A
# ROLL NO. : 2530066
# SUBJECT  : COMPUTER ORGANIZATION AND ASSEMBLY LANGUAGE LAB
# PROJECT  : MINI ARCADE
# ==========================================================

import csv
import time
from collections import deque
import matplotlib.pyplot as plt
from heapq import heappop, heappush
from matplotlib.widgets import Button

# =================================================================================================

# Defining global variables for searching
START = "A"
GOAL  = "J"
CSV_FILE = ""   # Left empty on purpose so program can focus on the graph that is inside the code.
STEP_MS  = 800  # Paste a valid path and program will automatically ignore code's graph to prioritize that new one.
UNDIRECTED  = True
TIMING_RUNS = 300
FIGURE_SIZE = (12, 6)

# Defining global variables for GUI
BACKGROUND = "black"
EDGE_COLOR = "white"
UNVISITED_COLOR = "#8a8a8a"
VISITED_COLOR = "#2ecc71"
WASTED_COLOR = "#e74c3c"

# =================================================================================================
# -----------------------------------------------
#      TRACK DATA WHERE RACERS WILL COMPETE
# -----------------------------------------------
GRAPH = {
    "A": [("D", 3), ("C", 2), ("B", 4)],
    "B": [("E", 3), ("F", 6), ("K", 2)],
    "C": [("F", 3), ("G", 4)],
    "D": [("G", 5), ("H", 9)],
    "E": [("H", 4), ("L", 3)],
    "F": [("I", 3)],
    "G": [("H", 3), ("I", 4)],
    "H": [("J", 4)],
    "I": [("J", 2)],
    "K": [("L", 4)],
}

HEURISTICS = {
    "A": 7, "B": 7, "C": 5, "D": 6, "E": 4, "F": 4,
    "G": 3, "H": 1, "I": 2, "J": 0, "K": 7, "L": 5,
}

# =================================================================================================

def number(text):
    value = float(text)
    return int(value) if value.is_integer() else value

# =================================================================================================

# Parses a CSV with columns: node, heuristic, connections (formatted as "B:4;C:2")
def read_csv(path):
    graph, heuristics = {}, {}
    # utf-8-sig automatically strips the BOM if the CSV was exported from Excel
    with open(path, newline="", encoding="utf-8-sig") as file:
        for raw in csv.DictReader(file):
            row = {key.strip().lower(): (value or "").strip() for key, value in raw.items() if key}
            node = row["node"]
            heuristics[node] = number(row["heuristic"]) if row.get("heuristic") else 0
            links = []

            for item in row.get("connections", "").split(";"):
                if item.strip():
                    # Default edge weight to 1 if ":weight" is omitted
                    name, _, weight = item.partition(":")
                    links.append((name.strip(), number(weight) if weight.strip() else 1))
            graph[node] = links
    return graph, heuristics

# =================================================================================================

def link(item):
    if isinstance(item, (tuple, list)):
        return item[0], item[1]
    return item, 1

# =================================================================================================

# Normalizes the raw graph into weighted, unweighted (adjacency), and reversed views
def prepare(graph, heuristics):
    weighted = {node: [link(item) for item in links] for node, links in graph.items()}
    # Ensure sink nodes (referenced only as neighbors) still exist as keys
    for node, links in list(weighted.items()):
        for neighbor, _ in links:
            weighted.setdefault(neighbor, [])
    if UNDIRECTED:
        for node, links in list(weighted.items()):
            for neighbor, weight in links:
                if all(name != node for name, _ in weighted[neighbor]):
                    weighted[neighbor].append((node, weight))
    adjacency = {node: [name for name, _ in links] for node, links in weighted.items()}
    # Reverse adjacency list is needed for backward search in Bidirectional BFS and graph layout
    reverse = {node: [] for node in weighted}
    for node, links in weighted.items():
        for neighbor, weight in links:
            reverse[neighbor].append((node, weight))
    heuristic = {node: heuristics.get(node, 0) for node in weighted}
    return weighted, adjacency, reverse, heuristic

# =================================================================================================
# ---------------------------
#          ALGORITHMS
# ---------------------------
def search(graph, start, goal, mode): # Implement both BFS and DFS by setting its mode
    visited = [start]
    ds = [[start]] # ds here means data structure (BFS : Queue , DFS : Stack)
    trace = []     # that will decide whether to take nodes from the front or the back

    while ds:
        # Pop from the end (stack) for DFS, or from the front (queue) for BFS
        path = ds.pop() if mode == "dfs" else ds.pop(0)
        current_node = path[-1]
        trace.append(current_node)
        if goal == current_node:
            return path, trace
        
        for node in graph[current_node]:
            if node not in visited:
                ds.append(path + [node])
                visited.append(node)
    return [], trace

# =================================================================================================

def best_first_search(graph, start, goal, heuristic):
    pq = []
    heappush(pq, (heuristic[start], start, [start]))
    visited = set()
    trace = []

    while pq:
        h_value, node, path = heappop(pq)
        if node in visited:
            continue
        visited.add(node)
        trace.append(node)
        if node == goal:
            return path, trace
        
        for neighbor, _ in graph.get(node, []):
            if neighbor not in visited:
                heappush(pq, (heuristic[neighbor], neighbor, path + [neighbor]))
    return [], trace

# =================================================================================================

def a_star_search_with_path(graph, start, goal, heuristic_values): # A* search
    # Heap entries store: (f = g + h, g = cost_so_far, node, path)
    open_list = [(heuristic_values[start], 0, start, [start])]
    closed_list = set()
    trace = []
    while open_list:
        est_total, cost_so_far, node, path = heappop(open_list)
        if node in closed_list:
            continue
        trace.append(node)
        if node == goal:
            return path, trace
        closed_list.add(node)
        for neighbor, edge_cost in graph.get(node, []):
            if neighbor in closed_list:
                continue
            new_cost = cost_so_far + edge_cost
            est_neighbor_total = new_cost + heuristic_values[neighbor]
            heappush(open_list, (est_neighbor_total, new_cost, neighbor, path + [neighbor]))
    return [], trace

# =================================================================================================

def uniform_cost_search(graph, start, goal):
    frontier = [(0, start, [start])]
    best_cost = {start: 0}
    trace = []

    while frontier:
        cost, node, path = heappop(frontier)
        # Skip outdated heap entries if a cheaper path to this node was already discovered
        if cost != best_cost.get(node):
            continue
        trace.append(node)
        if node == goal:
            return path, trace
        for neighbor, weight in graph.get(node, []):
            new_cost = cost + weight
            if new_cost < best_cost.get(neighbor, float("inf")):
                best_cost[neighbor] = new_cost
                heappush(frontier, (new_cost, neighbor, path + [neighbor]))
    return [], trace

# =================================================================================================

def bidirectional_bfs(graph, rev_graph, start, goal):
    if start == goal:
        return [start], [start]
    front = deque([start])
    back = deque([goal])

    # Parent maps used to reconstruct the path once the two frontiers meet
    from_start = {start: None}
    from_goal = {goal: None}
    trace = []

    def expand_one_level(queue, own, other, adj):
        for _ in range(len(queue)):
            node = queue.popleft()
            trace.append(node)
            for neighbor, _ in adj.get(node, []):
                if neighbor in own:
                    continue
                own[neighbor] = node
                if neighbor in other:
                    return neighbor
                queue.append(neighbor)
        return None

    while front and back:
        meet = expand_one_level(front, from_start, from_goal, graph)
        if meet is None:
            meet = expand_one_level(back, from_goal, from_start, rev_graph)
        if meet is not None:
            # Stitch the forward half (start -> meet) and backward half (meet -> goal)
            left = []
            node = meet

            while node is not None:
                left.append(node)
                node = from_start[node]
            left.reverse()
            right = []
            node = from_goal[meet]

            while node is not None:
                right.append(node)
                node = from_goal[node]
            return left + right, trace
    return [], trace

# =================================================================================================

def path_cost(graph, path):
    total = 0
    for a, b in zip(path, path[1:]):
        total += next(w for n, w in graph[a] if n == b)
    return total

# ---------------------------
#     ALGORITHMS END HERE
# ---------------------------
# =================================================================================================

def build_runners(weighted, adjacency, reverse, heuristic):   # Calling every algo's function with start and goal nodes and
    return {                                                  # saving them inside a dictionary that will then be returned.
        "BFS": lambda: search(adjacency, START, GOAL, "bfs"),
        "DFS": lambda: search(adjacency, START, GOAL, "dfs"),
        "UCS": lambda: uniform_cost_search(weighted, START, GOAL),
        "Bidirectional BFS": lambda: bidirectional_bfs(weighted, reverse, START, GOAL),
        "Greedy Best-First": lambda: best_first_search(weighted, START, GOAL, heuristic),
        "A*": lambda: a_star_search_with_path(weighted, START, GOAL, heuristic),
    }

# =================================================================================================

# Benchmarks an algorithm over TIMING_RUNS iterations to get a stable average runtime
def measure(runner):                # It basically takes every lambda funtion as runner from build_runners() and
    path, trace = runner()          # runs them 300 times to get rid of any hardware fluctuations or noise and get
    begin = time.perf_counter()     # as much accurate result as possible.
    for _ in range(TIMING_RUNS):
        runner()
    elapsed = (time.perf_counter() - begin) / TIMING_RUNS
    return path, trace, elapsed

# =================================================================================================

# Average y-position of already-placed neighbors, used to minimize edge crossings
def mean_height(node, neighbors, position):
    heights = [position[other][1] for other in neighbors[node] if other in position]
    return sum(heights) / len(heights) if heights else 0.5

# =================================================================================================

# Assigns normalized (x, y) coordinates in [0, 1] by layering nodes by BFS distance from start
def layout(adjacency, reverse, start):
    neighbors = {node: set(links) for node, links in adjacency.items()}
    for node, links in reverse.items():
        for other, _ in links:
            neighbors[node].add(other)
    depth = {start: 0}
    queue = deque([start])

    while queue:
        node = queue.popleft()
        for other in sorted(neighbors[node], key=str):
            if other not in depth:
                depth[other] = depth[node] + 1
                queue.append(other)

    # Place any disconnected/unreachable nodes in an extra rightmost column
    last = max(depth.values()) + 1
    for node in neighbors:
        depth.setdefault(node, last)
    columns = {}
    for node in sorted(neighbors, key=str):
        columns.setdefault(depth[node], []).append(node)
    span = max(len(columns) - 1, 1)
    position = {}

    for level in sorted(columns):
        ordered = sorted(columns[level], key=lambda n: (-mean_height(n, neighbors, position), str(n)))
        count = len(ordered)
        for index, node in enumerate(ordered):
            y = 0.5 if count == 1 else 1 - index / (count - 1)
            position[node] = (level / span, y)
    return position

# =================================================================================================
# -----------------------------------------------
#    THE CLASS THAT WILL MANAGE THE WHOLE RACE
# -----------------------------------------------
class Arena:
    def __init__(self, weighted, adjacency, reverse, heuristic):
        # Pre-compute all search results and timings so the UI animation only replays traces
        self.results = {}
        for name, runner in build_runners(weighted, adjacency, reverse, heuristic).items():
            path, trace, elapsed = measure(runner)
            cost = path_cost(weighted, path) if path else None
            self.results[name] = {"path": path, "trace": trace, "time": elapsed, "cost": cost}
        self.names = list(self.results)
        self.active = [True] * len(self.names)
        self.adjacency = adjacency
        self.position = layout(adjacency, reverse, START)
        self.panels = {}
        self.timer = None
        self.frame = 0
        self.table_window = "AI Arena - Results"

        self.fig = plt.figure("AI Arena", figsize=FIGURE_SIZE, facecolor=BACKGROUND)
        self.fig.text(0.02, 0.955, f"AI ARENA     {START} -> {GOAL}", color="white", fontsize=14, fontweight="bold", va="center")
        self.fig.text(0.84, 0.885, "ALGORITHMS", color="#888888", fontsize=10, va="center")
        self.side = self.fig.add_axes([0.84, 0.32, 0.14, 0.52], facecolor=BACKGROUND)
        self.build_sidebar()
        slot = self.fig.add_axes([0.84, 0.18, 0.14, 0.07])
        self.button = Button(slot, "START RACE", color=BACKGROUND, hovercolor="#222222")
        self.button.label.set_color("white")

        for spine in slot.spines.values():
            spine.set_color("white")

        self.button.on_clicked(self.start)
        self.fig.canvas.mpl_connect("button_press_event", self.click)
        self.rebuild()

# =================================================================================================

    def box_colors(self):
        return [VISITED_COLOR if on else BACKGROUND for on in self.active]

# =================================================================================================

    def build_sidebar(self):
        count = len(self.names)
        self.side.set_xlim(0, 1)
        self.side.set_ylim(0, count)
        self.side.set_xticks([])
        self.side.set_yticks([])

        for spine in self.side.spines.values():
            spine.set_visible(False)

        rows = [count - index - 0.5 for index in range(count)]
        self.boxes = self.side.scatter([0.06] * count, rows, marker="s", s=120, c=self.box_colors(), edgecolors="white", linewidths=1.2)
        self.labels = [self.side.text(0.2, y, name, color="white", fontsize=11, va="center") for name, y in zip(self.names, rows)]

# =================================================================================================

    def click(self, event):
        if event.inaxes is not self.side or event.button != 1 or event.ydata is None:
            return
        
        # Convert Matplotlib's bottom-up y-coordinate into a top-down algorithm index
        row = int(len(self.names) - event.ydata)
        if 0 <= row < len(self.names):
            self.active[row] = not self.active[row]
            self.boxes.set_facecolor(self.box_colors())
            for label, on in zip(self.labels, self.active):
                label.set_color("white" if on else "#555555")
            self.rebuild()

# =================================================================================================

    def make_panel(self, axes, name):
        axes.set_facecolor(BACKGROUND)
        axes.set_xticks([])
        axes.set_yticks([])

        for spine in axes.spines.values():
            spine.set_color("#2a2a2a")
        axes.set_xlim(-0.1, 1.1)
        axes.set_ylim(-0.15, 1.15)
        lines = {}

        for node, neighbors in self.adjacency.items():
            for neighbor in neighbors:
                # frozenset prevents drawing duplicate lines for undirected edges
                key = frozenset((node, neighbor))
                if key not in lines:
                    (x1, y1), (x2, y2) = self.position[node], self.position[neighbor]
                    lines[key], = axes.plot([x1, x2], [y1, y2], color=EDGE_COLOR, linewidth=1, zorder=1)
        nodes = list(self.position)

        # Scale node size down for larger graphs, and highlight START/GOAL with white borders
        size = max(120, min(500, 6000 // len(nodes)))
        rings = [EDGE_COLOR if node in (START, GOAL) else BACKGROUND for node in nodes]
        widths = [2.5 if node in (START, GOAL) else 0 for node in nodes]
        
        marks = axes.scatter(
            [self.position[node][0] for node in nodes],
            [self.position[node][1] for node in nodes],
            s=size, c=[UNVISITED_COLOR] * len(nodes), edgecolors=rings, linewidths=widths, zorder=2,
        )

        for node in nodes:
            x, y = self.position[node]
            axes.text(x, y, str(node), color="black", ha="center", va="center", fontsize=9 if size >= 300 else 6, fontweight="bold", zorder=3)

        title = axes.set_title(name, color="white", fontsize=11, pad=6)
        return {"axes": axes, "lines": lines, "marks": marks, "title": title, "nodes": nodes, "name": name, "done": False}

# =================================================================================================

    def rebuild(self):
        self.stop()
        for panel in self.panels.values():
            panel["axes"].remove()
        self.panels = {}
        selected = [name for name, on in zip(self.names, self.active) if on]
        count = len(selected)

        if count:
            columns = 1 if count == 1 else 2 if count in (2, 4) else 3
            rows = -(-count // columns)  # Ceiling division for grid row count
            grid = self.fig.add_gridspec(rows, columns, left=0.02, right=0.80, top=0.90, bottom=0.04, wspace=0.06, hspace=0.22)

            for index, name in enumerate(selected):
                axes = self.fig.add_subplot(grid[index // columns, index % columns])
                self.panels[name] = self.make_panel(axes, name)
        self.fig.canvas.draw_idle()

# =================================================================================================

    def stop(self):
        if self.timer is not None:
            self.timer.stop()
            self.timer = None

# =================================================================================================

    def start(self, event=None):
        plt.close(self.table_window)
        self.rebuild()
        if not self.panels:
            return
        
        self.frame = 0
        self.timer = self.fig.canvas.new_timer(interval=STEP_MS)
        self.timer.add_callback(self.tick)
        self.tick()
        if self.timer is not None:
            self.timer.start()

# =================================================================================================

    # Advances the race animation by one visited node per timer interval
    def tick(self):
        longest = max(len(self.results[name]["trace"]) for name in self.panels)

        for name, panel in self.panels.items():
            trace = self.results[name]["trace"]
            if self.frame < len(trace):
                seen = set(trace[: self.frame + 1])
                panel["marks"].set_facecolor([VISITED_COLOR if node in seen else UNVISITED_COLOR for node in panel["nodes"]])
            elif not panel["done"]:
                self.finish(panel)
        self.fig.canvas.draw_idle()

        if self.frame >= longest:
            self.stop()
            self.show_results()
        self.frame += 1

# =================================================================================================

    # Highlights the final path in green, marks explored off-path nodes in red, and thickens path edges
    def finish(self, panel):
        result = self.results[panel["name"]]
        route = set(result["path"])
        seen = set(result["trace"])
        colors = [VISITED_COLOR if node in route else WASTED_COLOR if node in seen else UNVISITED_COLOR for node in panel["nodes"]]
        panel["marks"].set_facecolor(colors)
        for a, b in zip(result["path"], result["path"][1:]):
            panel["lines"][frozenset((a, b))].set_linewidth(3)
        panel["title"].set_text(panel["name"] + ("  \u2713" if result["path"] else "  \u2717"))
        panel["done"] = True

# =================================================================================================

    def show_results(self):
        plt.close(self.table_window)
        ranked = sorted(self.panels, key=lambda name: self.results[name]["time"])
        header = ["#", "Algorithm", "Path", "Cost", "Visited", "Time (ms)"]
        cells = []

        for rank, name in enumerate(ranked, 1):
            result = self.results[name]
            path = "->".join(str(node) for node in result["path"]) if result["path"] else "No path"
            cost = f"{result['cost']:g}" if result["path"] else "-"
            cells.append([str(rank), name, path, cost, str(len(result["trace"])), f"{result['time'] * 1000:.4f}"])
        rows = [[f" {text} " for text in row] for row in [header] + cells]

        # Estimate figure width from the widest string in each column so table text doesn't clip
        letters = sum(max(len(row[i]) for row in rows) for i in range(len(header)))
        window = plt.figure(self.table_window, figsize=(max(8, 0.12 * letters + 1.2), 1.5 + 0.42 * len(rows)), facecolor=BACKGROUND)
        window.text(0.5, 0.91, f"RESULTS     {START} -> {GOAL}     fastest first", color="white", fontsize=13, fontweight="bold", ha="center", va="center")
        axes = window.add_axes([0.02, 0.03, 0.96, 0.78])
        axes.axis("off")
        table = axes.table(cellText=rows[1:], colLabels=rows[0], cellLoc="left", colLoc="left", loc="center")
        table.auto_set_font_size(False)
        table.set_fontsize(12)
        table.auto_set_column_width(list(range(len(header))))
        table.scale(1, 2)

        for (row, column), cell in table.get_celld().items():
            cell.set_facecolor(BACKGROUND)
            cell.set_edgecolor("#333333")
            cell.get_text().set_color("white")
            if row == 0:
                cell.get_text().set_fontweight("bold")
        window.show()

# =================================================================================================

def main():
    if CSV_FILE:
        graph, heuristics = read_csv(CSV_FILE)
    else:
        graph, heuristics = GRAPH, HEURISTICS
    weighted, adjacency, reverse, heuristic = prepare(graph, heuristics)
    if START not in weighted or GOAL not in weighted:
        raise SystemExit("START or GOAL is not in the graph")
    plt.rcParams["toolbar"] = "None"
    arena = Arena(weighted, adjacency, reverse, heuristic)
    plt.show()


if __name__ == "__main__":
    main()
