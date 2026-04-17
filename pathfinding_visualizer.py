import tkinter as tk
from tkinter import ttk, messagebox
import time
import random
import heapq
from collections import deque
import math

# Constants
COLS = 25
ROWS = 20
DEFAULT_CELL_SIZE = 28

# Colors for a vivid, polished appearance
COLORS = {
    'bg': '#070b20',
    'bg2': '#0f1738',
    'bg3': '#161f3f',
    'bg4': '#1f2a55',
    'panel': '#101829',
    'border': '#28334d',
    'text': '#f0f5ff',
    'text2': '#9bb1ff',
    'text3': '#7c8ca6',
    'accent': '#7d99ff',
    'green': '#39ffbb',
    'red': '#ff5f6d',
    'amber': '#ffb347',
    'wall': '#4d2bff',
    'empty': '#0c1227',
    'visited': '#3e7cff',
    'frontier': '#29d7ff',
    'path': '#53ffcc',
    'start': '#6df5a8',
    'end': '#ff5f6d',
    'weight': '#ffd166',
    'grid_line': '#1a2035'
}

class Node:
    def __init__(self, row, col):
        self.row = row
        self.col = col
        self.wall = False
        self.weight = 1
        self.visited = False
        self.parent = None
        self.g = float('inf')
        self.h = 0
        self.f = float('inf')
        self.state = 'empty'

    def __lt__(self, other):
        return self.f < other.f

class PathfindingVisualizer:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Pathfinding Visualizer")
        self.root.configure(bg=COLORS['bg'])
        self.root.state('zoomed')

        self.root.update_idletasks()
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        max_width = max(700, screen_width - 520)
        max_height = max(500, screen_height - 160)
        self.cell_size = max(18, min(DEFAULT_CELL_SIZE, max_width // COLS, max_height // ROWS))
        self.canvas_width = self.cell_size * COLS
        self.canvas_height = self.cell_size * ROWS
        self.grid_offset_x = 0
        self.grid_offset_y = 0

        # Game state
        self.grid = []
        self.start_node = None
        self.end_node = None
        self.draw_mode = 'wall'
        self.is_drawing = False
        self.erasing = False
        self.anim_speed = 50
        self.beam_width = 5
        self.selected_algo = 'bfs'
        self.heuristic = 'manhattan'
        self.allow_diagonal = False
        self.is_running = False
        self.stop_flag = False

        # Animation
        self.viz_queue = []
        self.viz_path = []
        self.viz_index = 0
        self.viz_path_index = 0
        self.viz_phase = 'exploring'

        # Stats
        self.stats = {'visited': 0, 'path': 0, 'time': 0, 'cost': 0}

        # Algorithm data
        self.algo_data = {
            'bfs': {'name': 'BFS', 'desc': 'Explores all neighbors level by level. Guarantees shortest path in unweighted graphs.',
                   'optimal': 'Yes', 'complete': 'Yes', 'complexity': 'O(V+E)', 'weighted': 'No'},
            'dfs': {'name': 'DFS', 'desc': 'Explores as far as possible before backtracking. Fast but not optimal.',
                   'optimal': 'No', 'complete': 'Yes', 'complexity': 'O(V+E)', 'weighted': 'No'},
            'dijkstra': {'name': 'Dijkstra', 'desc': 'Finds shortest path using edge weights. Optimal for weighted graphs.',
                        'optimal': 'Yes', 'complete': 'Yes', 'complexity': 'O((V+E)logV)', 'weighted': 'Yes'},
            'astar': {'name': 'A*', 'desc': 'Uses heuristic to guide search. Optimal and efficient with admissible heuristic.',
                     'optimal': 'Yes', 'complete': 'Yes', 'complexity': 'O(b^d)', 'weighted': 'Yes'},
            'greedy': {'name': 'Best First', 'desc': 'Always expands the node closest to goal by heuristic. Fast but not optimal.',
                      'optimal': 'No', 'complete': 'No', 'complexity': 'O(b^m)', 'weighted': 'No'},
            'aostarsim': {'name': 'AO* (Sim)', 'desc': 'AND-OR graph search, simulated on 2D grid as obstacle-aware A*.',
                         'optimal': 'Yes', 'complete': 'Yes', 'complexity': 'O(b^d)', 'weighted': 'Yes'},
            'beam': {'name': 'Beam Search', 'desc': 'Keeps only the k best nodes at each level. Memory efficient but incomplete.',
                    'optimal': 'No', 'complete': 'No', 'complexity': 'O(b*d*w)', 'weighted': 'No'},
            'bidibfs': {'name': 'Bidi BFS', 'desc': 'Searches from both start and end simultaneously. Faster in practice.',
                       'optimal': 'Yes', 'complete': 'Yes', 'complexity': 'O(b^d/2)', 'weighted': 'No'},
        }

        self.init_grid()
        self.create_ui()

    def init_grid(self):
        self.grid = []
        for r in range(ROWS):
            self.grid.append([])
            for c in range(COLS):
                self.grid[r].append(Node(r, c))

        self.start_node = self.grid[ROWS//2][COLS//5]
        self.end_node = self.grid[ROWS//2][COLS//5*4]
        self.start_node.state = 'start'
        self.end_node.state = 'end'

    def create_ui(self):
        # Main frame
        main_frame = tk.Frame(self.root, bg=COLORS['bg'])
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Top panel
        top_frame = tk.Frame(main_frame, bg=COLORS['panel'], height=60)
        top_frame.pack(fill=tk.X, side=tk.TOP)
        top_frame.pack_propagate(False)

        title_label = tk.Label(top_frame, text="Pathfinding Visualizer",
                              font=('Consolas', 16, 'bold'), fg=COLORS['accent'], bg=COLORS['panel'])
        title_label.pack(pady=10)

        # Stats frame
        stats_frame = tk.Frame(top_frame, bg=COLORS['panel'])
        stats_frame.pack(pady=5)

        self.stats_labels = {}
        stats = [("Visited", "visited"), ("Path Len", "path"), ("Time", "time"), ("Cost", "cost")]
        for i, (label, key) in enumerate(stats):
            frame = tk.Frame(stats_frame, bg=COLORS['panel'])
            frame.grid(row=0, column=i, padx=20)

            val_label = tk.Label(frame, text="0", font=('Consolas', 14, 'bold'),
                               fg=COLORS['accent'], bg=COLORS['panel'])
            label_text = tk.Label(frame, text=label, font=('Consolas', 8),
                                fg=COLORS['text3'], bg=COLORS['panel'])

            val_label.pack()
            label_text.pack()

            self.stats_labels[key] = val_label

        # Content frame
        content_frame = tk.Frame(main_frame, bg=COLORS['bg'])
        content_frame.pack(fill=tk.BOTH, expand=True)

        # Left panel
        left_panel = tk.Frame(content_frame, bg=COLORS['panel'], width=200)
        left_panel.pack(fill=tk.Y, side=tk.LEFT)
        left_panel.pack_propagate(False)

        # Algorithm selection
        algo_frame = tk.LabelFrame(left_panel, text="Algorithm", bg=COLORS['panel'],
                                 fg=COLORS['text'], font=('Consolas', 10))
        algo_frame.pack(fill=tk.X, padx=10, pady=10)

        self.algo_var = tk.StringVar(value='bfs')
        algorithms = [('BFS', 'bfs'), ('DFS', 'dfs'), ('Dijkstra', 'dijkstra'), ('A*', 'astar'),
                     ('Best First', 'greedy'), ('AO*', 'aostarsim'), ('Beam', 'beam'), ('Bidi BFS', 'bidibfs')]

        for name, key in algorithms:
            rb = tk.Radiobutton(algo_frame, text=name, variable=self.algo_var, value=key,
                              command=self.select_algorithm, bg=COLORS['panel'], fg=COLORS['text'],
                              selectcolor=COLORS['bg3'], font=('Consolas', 9))
            rb.pack(anchor=tk.W, padx=5, pady=2)

        # Draw mode
        mode_frame = tk.LabelFrame(left_panel, text="Draw Mode", bg=COLORS['panel'],
                                 fg=COLORS['text'], font=('Consolas', 10))
        mode_frame.pack(fill=tk.X, padx=10, pady=5)

        self.mode_var = tk.StringVar(value='wall')
        modes = [('Wall', 'wall'), ('Start', 'start'), ('End', 'end'), ('Weight', 'weight')]

        for name, key in modes:
            rb = tk.Radiobutton(mode_frame, text=name, variable=self.mode_var, value=key,
                              command=self.set_draw_mode, bg=COLORS['panel'], fg=COLORS['text'],
                              selectcolor=COLORS['bg3'], font=('Consolas', 9))
            rb.pack(anchor=tk.W, padx=5, pady=2)

        # Controls
        control_frame = tk.LabelFrame(left_panel, text="Controls", bg=COLORS['panel'],
                                    fg=COLORS['text'], font=('Consolas', 10))
        control_frame.pack(fill=tk.X, padx=10, pady=5)

        tk.Button(control_frame, text="Visualize", command=self.start_visualization,
                 bg=COLORS['green'], fg=COLORS['bg'], font=('Consolas', 10, 'bold')).pack(fill=tk.X, padx=5, pady=2)

        tk.Button(control_frame, text="Stop", command=self.stop_visualization,
                 bg=COLORS['amber'], fg=COLORS['bg'], font=('Consolas', 10)).pack(fill=tk.X, padx=5, pady=2)

        tk.Button(control_frame, text="Clear Path", command=self.clear_path,
                 bg=COLORS['text2'], fg=COLORS['bg'], font=('Consolas', 10)).pack(fill=tk.X, padx=5, pady=2)

        tk.Button(control_frame, text="Clear All", command=self.clear_all,
                 bg=COLORS['red'], fg=COLORS['bg'], font=('Consolas', 10)).pack(fill=tk.X, padx=5, pady=2)

        # Speed control
        speed_frame = tk.Frame(left_panel, bg=COLORS['panel'])
        speed_frame.pack(fill=tk.X, padx=10, pady=5)

        tk.Label(speed_frame, text="Speed:", bg=COLORS['panel'], fg=COLORS['text'],
                font=('Consolas', 10)).pack(side=tk.LEFT)

        self.speed_var = tk.IntVar(value=50)
        speed_scale = tk.Scale(speed_frame, from_=1, to=100, orient=tk.HORIZONTAL,
                              variable=self.speed_var, bg=COLORS['panel'], fg=COLORS['text'],
                              troughcolor=COLORS['bg3'], highlightbackground=COLORS['panel'])
        speed_scale.pack(side=tk.RIGHT, fill=tk.X, expand=True)

        # Canvas
        self.canvas = tk.Canvas(content_frame, bg=COLORS['bg'], width=self.canvas_width,
                                height=self.canvas_height, highlightthickness=0)
        self.canvas.pack(side=tk.LEFT, padx=10, pady=10, fill=tk.BOTH, expand=True)
        self.canvas.bind("<Configure>", self.on_canvas_resize)

        # Right panel
        right_panel = tk.Frame(content_frame, bg=COLORS['panel'], width=250)
        right_panel.pack(fill=tk.Y, side=tk.RIGHT)
        right_panel.pack_propagate(False)

        # Algorithm info
        info_frame = tk.LabelFrame(right_panel, text="Algorithm Info", bg=COLORS['panel'],
                                 fg=COLORS['text'], font=('Consolas', 10))
        info_frame.pack(fill=tk.X, padx=10, pady=10)

        self.info_name = tk.Label(info_frame, text="BFS", bg=COLORS['panel'], fg=COLORS['accent'],
                                font=('Consolas', 12, 'bold'))
        self.info_name.pack(anchor=tk.W, pady=(5,0))

        self.info_desc = tk.Label(info_frame, text="Explores all neighbors level by level. Guarantees shortest path in unweighted graphs.",
                                bg=COLORS['panel'], fg=COLORS['text2'], font=('Consolas', 9), wraplength=220,
                                justify=tk.LEFT)
        self.info_desc.pack(anchor=tk.W, pady=(0,5))

        # Status
        self.status_label = tk.Label(right_panel, text="Ready", bg=COLORS['panel'], fg=COLORS['green'],
                                   font=('Consolas', 12, 'bold'))
        self.status_label.pack(pady=10)

        # Instructions
        instr_frame = tk.Frame(right_panel, bg=COLORS['panel'])
        instr_frame.pack(fill=tk.X, padx=10, pady=10)

        instructions = """
Click and drag to draw
Right-click to erase
Space: Start visualization
C: Clear path
X: Clear all
        """

        tk.Label(instr_frame, text=instructions.strip(), bg=COLORS['panel'], fg=COLORS['text3'],
                font=('Consolas', 9), justify=tk.LEFT).pack(anchor=tk.W)

        # Bind events
        self.canvas.bind("<Button-1>", self.on_canvas_click)
        self.canvas.bind("<B1-Motion>", self.on_canvas_drag)
        self.canvas.bind("<Button-3>", self.on_canvas_right_click)
        self.canvas.bind("<B3-Motion>", self.on_canvas_right_drag)

        self.root.bind("<space>", lambda e: self.start_visualization())
        self.root.bind("c", lambda e: self.clear_path())
        self.root.bind("x", lambda e: self.clear_all())

        self.draw_grid()

    def get_cell_at_pos(self, x, y):
        x -= self.grid_offset_x
        y -= self.grid_offset_y
        if x < 0 or y < 0:
            return None
        c = x // self.cell_size
        r = y // self.cell_size
        if 0 <= r < ROWS and 0 <= c < COLS:
            return self.grid[r][c]
        return None

    def color_for_state(self, node):
        if node == self.start_node:
            return COLORS['start']
        if node == self.end_node:
            return COLORS['end']
        if node.wall:
            return COLORS['wall']
        if node.state == 'path':
            return COLORS['path']
        elif node.state == 'visited':
            return COLORS['visited']
        elif node.state == 'frontier':
            return COLORS['frontier']
        elif node.weight > 1:
            return COLORS['weight']
        else:
            return COLORS['empty']

    def draw_grid(self):
        self.canvas.delete("all")
        width = self.canvas.winfo_width() or self.canvas_width
        height = self.canvas.winfo_height() or self.canvas_height

        self.grid_offset_x = max(10, (width - self.cell_size * COLS) // 2)
        self.grid_offset_y = max(10, (height - self.cell_size * ROWS) // 2)

        self.canvas.create_rectangle(0, 0, width, height, fill=COLORS['bg'], outline="")

        # Draw cells
        for r in range(ROWS):
            for c in range(COLS):
                node = self.grid[r][c]
                color = self.color_for_state(node)
                x1 = self.grid_offset_x + c * self.cell_size
                y1 = self.grid_offset_y + r * self.cell_size
                x2 = x1 + self.cell_size
                y2 = y1 + self.cell_size

                self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline=COLORS['grid_line'])

                if node == self.start_node:
                    self.canvas.create_oval(x1+2, y1+2, x2-2, y2-2, fill=COLORS['start'], outline="")
                elif node == self.end_node:
                    self.canvas.create_oval(x1+2, y1+2, x2-2, y2-2, fill=COLORS['end'], outline="")
                elif node.state == 'path':
                    self.canvas.create_rectangle(x1+3, y1+3, x2-3, y2-3, fill=COLORS['path'], outline="")
                elif node.weight > 1 and not node.wall and node.state == 'empty':
                    self.canvas.create_rectangle(x1+5, y1+5, x2-5, y2-5, fill=COLORS['weight'], outline="")

    def on_canvas_click(self, event):
        if self.is_running:
            return
        cell = self.get_cell_at_pos(event.x, event.y)
        if cell:
            self.handle_cell_action(cell, 1)

    def on_canvas_drag(self, event):
        if self.is_running:
            return
        cell = self.get_cell_at_pos(event.x, event.y)
        if cell:
            self.handle_cell_action(cell, 1)

    def on_canvas_right_click(self, event):
        if self.is_running:
            return
        cell = self.get_cell_at_pos(event.x, event.y)
        if cell:
            self.handle_cell_action(cell, 3)

    def on_canvas_right_drag(self, event):
        if self.is_running:
            return
        cell = self.get_cell_at_pos(event.x, event.y)
        if cell:
            self.handle_cell_action(cell, 3)

    def on_canvas_resize(self, event):
        if event.width <= 0 or event.height <= 0:
            return
        new_size = max(18, min(45, min(event.width // COLS, event.height // ROWS)))
        if new_size != self.cell_size:
            self.cell_size = new_size
        self.draw_grid()

    def handle_cell_action(self, cell, button):
        if cell == self.start_node or cell == self.end_node:
            if button == 3:  # right click
                return
            return

        if self.draw_mode == 'start':
            if self.start_node:
                self.start_node.state = 'empty'
            self.start_node = cell
            cell.wall = False
            cell.state = 'start'
            cell.weight = 1
        elif self.draw_mode == 'end':
            if self.end_node:
                self.end_node.state = 'empty'
            self.end_node = cell
            cell.wall = False
            cell.state = 'end'
            cell.weight = 1
        elif self.draw_mode == 'wall':
            cell.wall = button != 3  # left click = wall, right click = erase
            cell.weight = 1
            if not cell.wall and cell.state not in ['start', 'end']:
                cell.state = 'empty'
        elif self.draw_mode == 'weight':
            if not cell.wall:
                cell.weight = 5 if button != 3 else 1

        self.draw_grid()

    def reset_path_state(self):
        for r in range(ROWS):
            for c in range(COLS):
                node = self.grid[r][c]
                if node.state in ['visited', 'frontier', 'path']:
                    node.state = 'empty'
                node.visited = False
                node.parent = None
                node.g = float('inf')
                node.h = 0
                node.f = float('inf')

    def get_neighbors(self, node):
        dirs = [(-1, 0), (1, 0), (0, -1), (0, 1)]
        if self.allow_diagonal:
            dirs.extend([(-1, -1), (-1, 1), (1, -1), (1, 1)])

        neighbors = []
        for dr, dc in dirs:
            nr, nc = node.row + dr, node.col + dc
            if 0 <= nr < ROWS and 0 <= nc < COLS and not self.grid[nr][nc].wall:
                neighbors.append(self.grid[nr][nc])
        return neighbors

    def h_dist(self, a, b):
        dr, dc = abs(a.row - b.row), abs(a.col - b.col)
        if self.heuristic == 'euclidean':
            return math.sqrt(dr*dr + dc*dc)
        elif self.heuristic == 'chebyshev':
            return max(dr, dc)
        else:  # manhattan
            return dr + dc

    # Pathfinding algorithms
    def algo_bfs(self, start, end):
        visited = []
        queue = deque([start])
        start.visited = True

        while queue:
            current = queue.popleft()
            if current != start and current != end:
                visited.append({'node': current, 'type': 'visited'})

            if current == end:
                return {'visited': visited, 'path': self.build_path(end)}

            for neighbor in self.get_neighbors(current):
                if not neighbor.visited:
                    neighbor.visited = True
                    neighbor.parent = current
                    queue.append(neighbor)
                    if neighbor != end:
                        visited.append({'node': neighbor, 'type': 'frontier'})

        return {'visited': visited, 'path': []}

    def algo_dfs(self, start, end):
        visited = []
        stack = [start]
        start.visited = True

        while stack:
            current = stack.pop()
            if current != start and current != end:
                visited.append({'node': current, 'type': 'visited'})

            if current == end:
                return {'visited': visited, 'path': self.build_path(end)}

            for neighbor in self.get_neighbors(current):
                if not neighbor.visited:
                    neighbor.visited = True
                    neighbor.parent = current
                    stack.append(neighbor)
                    if neighbor != end:
                        visited.append({'node': neighbor, 'type': 'frontier'})

        return {'visited': visited, 'path': []}

    def algo_dijkstra(self, start, end):
        visited = []
        start.g = 0
        open_set = []
        heapq.heappush(open_set, (start.g, start))

        while open_set:
            current_g, current = heapq.heappop(open_set)

            if current.visited:
                continue
            current.visited = True

            if current != start and current != end:
                visited.append({'node': current, 'type': 'visited'})

            if current == end:
                return {'visited': visited, 'path': self.build_path(end)}

            for neighbor in self.get_neighbors(current):
                new_g = current.g + neighbor.weight
                if new_g < neighbor.g:
                    neighbor.g = new_g
                    neighbor.parent = current
                    heapq.heappush(open_set, (neighbor.g, neighbor))
                    if not neighbor.visited and neighbor != end:
                        visited.append({'node': neighbor, 'type': 'frontier'})

        return {'visited': visited, 'path': []}

    def algo_astar(self, start, end):
        visited = []
        start.g = 0
        start.h = self.h_dist(start, end)
        start.f = start.h

        open_set = []
        heapq.heappush(open_set, (start.f, start))
        open_dict = {start: True}

        while open_set:
            current_f, current = heapq.heappop(open_set)
            open_dict.pop(current, None)

            if current.visited:
                continue
            current.visited = True

            if current != start and current != end:
                visited.append({'node': current, 'type': 'visited'})

            if current == end:
                return {'visited': visited, 'path': self.build_path(end)}

            for neighbor in self.get_neighbors(current):
                if neighbor.visited:
                    continue

                new_g = current.g + neighbor.weight
                if new_g < neighbor.g:
                    neighbor.g = new_g
                    neighbor.h = self.h_dist(neighbor, end)
                    neighbor.f = neighbor.g + neighbor.h
                    neighbor.parent = current

                    if neighbor not in open_dict:
                        heapq.heappush(open_set, (neighbor.f, neighbor))
                        open_dict[neighbor] = True
                        if neighbor != end:
                            visited.append({'node': neighbor, 'type': 'frontier'})

        return {'visited': visited, 'path': []}

    def algo_greedy(self, start, end):
        visited = []
        start.h = self.h_dist(start, end)

        open_set = []
        heapq.heappush(open_set, (start.h, start))
        start.visited = True

        while open_set:
            current_h, current = heapq.heappop(open_set)

            if current != start and current != end:
                visited.append({'node': current, 'type': 'visited'})

            if current == end:
                return {'visited': visited, 'path': self.build_path(end)}

            for neighbor in self.get_neighbors(current):
                if not neighbor.visited:
                    neighbor.visited = True
                    neighbor.h = self.h_dist(neighbor, end)
                    neighbor.parent = current
                    heapq.heappush(open_set, (neighbor.h, neighbor))
                    if neighbor != end:
                        visited.append({'node': neighbor, 'type': 'frontier'})

        return {'visited': visited, 'path': []}

    def algo_beam(self, start, end):
        visited = []
        start.h = self.h_dist(start, end)
        beam = [start]
        start.visited = True

        while beam:
            next_beam = []
            for current in beam:
                if current != start and current != end:
                    visited.append({'node': current, 'type': 'visited'})

                if current == end:
                    return {'visited': visited, 'path': self.build_path(end)}

                for neighbor in self.get_neighbors(current):
                    if not neighbor.visited:
                        neighbor.visited = True
                        neighbor.h = self.h_dist(neighbor, end)
                        neighbor.parent = current
                        next_beam.append(neighbor)
                        if neighbor != end:
                            visited.append({'node': neighbor, 'type': 'frontier'})

            next_beam.sort(key=lambda n: n.h)
            beam = next_beam[:self.beam_width]

        return {'visited': visited, 'path': []}

    def algo_bidi_bfs(self, start, end):
        visited = []
        front_a = {start: None}
        start.visited = True
        start._bidi_side = 'A'

        front_b = {end: None}
        end.visited = True
        end._bidi_side = 'B'

        queue_a = deque([start])
        queue_b = deque([end])
        meet = None

        while queue_a and queue_b:
            # Expand from start
            next_a = []
            for current in queue_a:
                if current != start and current != end:
                    visited.append({'node': current, 'type': 'visited'})

                for neighbor in self.get_neighbors(current):
                    if not neighbor.visited:
                        neighbor.visited = True
                        neighbor._bidi_side = 'A'
                        neighbor.parent = current
                        front_a[neighbor] = current
                        next_a.append(neighbor)
                        if neighbor != end:
                            visited.append({'node': neighbor, 'type': 'frontier'})
                    elif neighbor._bidi_side == 'B':
                        meet = current
                        break
                if meet:
                    break
            queue_a = next_a
            if meet:
                break

            # Expand from end
            next_b = []
            for current in queue_b:
                if current != start and current != end:
                    visited.append({'node': current, 'type': 'visited'})

                for neighbor in self.get_neighbors(current):
                    if not neighbor.visited:
                        neighbor.visited = True
                        neighbor._bidi_side = 'B'
                        neighbor._bidi_parent = current
                        front_b[neighbor] = current
                        next_b.append(neighbor)
                        if neighbor != start:
                            visited.append({'node': neighbor, 'type': 'frontier'})
                    elif neighbor._bidi_side == 'A':
                        meet = neighbor
                        break
                if meet:
                    break
            queue_b = next_b
            if meet:
                break

        # Build path
        path = []
        if meet:
            current = meet
            while current:
                path.insert(0, current)
                current = current.parent

            current = front_b.get(meet)
            if current:
                while current:
                    path.append(current)
                    current = current._bidi_parent or front_b.get(current)

        return {'visited': visited, 'path': path}

    def build_path(self, end):
        path = []
        current = end
        while current:
            path.insert(0, current)
            current = current.parent
        return path

    def select_algorithm(self):
        self.selected_algo = self.algo_var.get()
        algo_info = self.algo_data[self.selected_algo]
        self.info_name.config(text=algo_info['name'])
        self.info_desc.config(text=algo_info['desc'])

    def set_draw_mode(self):
        self.draw_mode = self.mode_var.get()

    def update_stats(self):
        for key, label in self.stats_labels.items():
            if key == 'time':
                label.config(text=f"{self.stats[key]}ms")
            else:
                label.config(text=str(self.stats[key]))

    def start_visualization(self):
        if self.is_running or not self.start_node or not self.end_node:
            return

        self.clear_path(False)
        self.stop_flag = False
        self.is_running = True
        self.status_label.config(text="Running...", fg=COLORS['amber'])

        start_time = time.time() * 1000

        # Run selected algorithm
        if self.selected_algo == 'bfs':
            result = self.algo_bfs(self.start_node, self.end_node)
        elif self.selected_algo == 'dfs':
            result = self.algo_dfs(self.start_node, self.end_node)
        elif self.selected_algo == 'dijkstra':
            result = self.algo_dijkstra(self.start_node, self.end_node)
        elif self.selected_algo == 'astar':
            result = self.algo_astar(self.start_node, self.end_node)
        elif self.selected_algo == 'greedy':
            result = self.algo_greedy(self.start_node, self.end_node)
        elif self.selected_algo == 'aostarsim':
            result = self.algo_astar(self.start_node, self.end_node)  # AO* simulated as obstacle-aware A*
        elif self.selected_algo == 'beam':
            result = self.algo_beam(self.start_node, self.end_node)
        elif self.selected_algo == 'bidibfs':
            result = self.algo_bidi_bfs(self.start_node, self.end_node)

        elapsed = time.time() * 1000 - start_time

        self.viz_queue = result['visited']
        self.viz_path = result['path']
        self.viz_index = 0
        self.viz_path_index = 0
        self.viz_phase = 'exploring'

        self.animate_step(elapsed)

    def animate_step(self, elapsed):
        if self.stop_flag:
            self.is_running = False
            self.status_label.config(text="Stopped", fg=COLORS['red'])
            return

        self.anim_speed = self.speed_var.get()
        delay = max(10, 101 - self.anim_speed)  # Convert to milliseconds

        if self.viz_phase == 'exploring':
            batch = max(1, self.anim_speed // 10)
            for _ in range(batch):
                if self.viz_index >= len(self.viz_queue):
                    break
                node_data = self.viz_queue[self.viz_index]
                node = node_data['node']
                if node != self.start_node and node != self.end_node:
                    node.state = node_data['type']
                self.viz_index += 1

            self.draw_grid()

            if self.viz_index >= len(self.viz_queue):
                self.viz_phase = 'pathing'
                self.stats['visited'] = len(self.viz_queue)
                self.update_stats()
                self.root.after(delay, lambda: self.animate_step(elapsed))
            else:
                self.root.after(delay, lambda: self.animate_step(elapsed))

        else:  # pathing
            batch = max(1, self.anim_speed // 5)
            for _ in range(batch):
                if self.viz_path_index >= len(self.viz_path):
                    break
                node = self.viz_path[self.viz_path_index]
                if node != self.start_node and node != self.end_node:
                    node.state = 'path'
                self.viz_path_index += 1

            self.draw_grid()

            if self.viz_path_index >= len(self.viz_path):
                self.is_running = False
                path_len = len(self.viz_path)
                cost = sum(node.weight for node in self.viz_path)
                self.stats.update({
                    'path': path_len,
                    'time': int(elapsed),
                    'cost': cost
                })
                self.update_stats()
                self.status_label.config(text="Complete!", fg=COLORS['green'])
                messagebox.showinfo("Path Found", f"Path found! {path_len} steps, {len(self.viz_queue)} visited")
            else:
                self.root.after(delay // 2, lambda: self.animate_step(elapsed))

    def stop_visualization(self):
        self.stop_flag = True
        self.is_running = False
        self.status_label.config(text="Stopped", fg=COLORS['red'])

    def clear_path(self, draw=True):
        self.is_running = False
        self.stop_flag = False
        self.reset_path_state()
        self.stats = {'visited': 0, 'path': 0, 'time': 0, 'cost': 0}
        self.update_stats()
        self.status_label.config(text="Ready", fg=COLORS['green'])
        if draw:
            self.draw_grid()

    def clear_all(self):
        self.is_running = False
        self.stop_flag = False
        self.init_grid()
        self.stats = {'visited': 0, 'path': 0, 'time': 0, 'cost': 0}
        self.update_stats()
        self.status_label.config(text="Ready", fg=COLORS['green'])
        self.draw_grid()

    def run(self):
        self.root.mainloop()

if __name__ == "__main__":
    visualizer = PathfindingVisualizer()
    visualizer.run()