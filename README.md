# Pathfinding Visualizer

A Python implementation of a pathfinding visualizer that demonstrates various pathfinding algorithms on a grid-based map.

## Features

- **Multiple Algorithms**: BFS, DFS, Dijkstra, A*, Greedy Best-First, AO* (simulated), Beam Search, Bidirectional BFS
- **Interactive Grid**: Click to place walls, start/end points, and weighted cells
- **Real-time Visualization**: Watch algorithms explore the grid step by step
- **Performance Metrics**: Track visited nodes, path length, execution time, and path cost
- **Draw Modes**: Wall placement, start/end positioning, weight assignment

## Requirements

- Python 3.6+
- Pygame

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Run the visualizer:
```bash
python pathfinding_visualizer.py
```

## Controls

### Mouse Controls
- **Left Click + Drag**: Draw walls or place start/end points (depending on mode)
- **Right Click + Drag**: Erase walls or weights

### Keyboard Shortcuts

#### Algorithm Selection
- **1**: BFS (Breadth First Search)
- **2**: DFS (Depth First Search)
- **3**: Dijkstra
- **4**: A* (A-Star)
- **5**: Greedy Best-First
- **6**: AO* (simulated)
- **7**: Beam Search
- **8**: Bidirectional BFS

#### Draw Modes
- **W**: Wall mode
- **S**: Start point mode
- **E**: End point mode
- **Q**: Weight mode

#### Controls
- **Space**: Start visualization
- **C**: Clear path (keep walls)
- **X**: Clear all
- **P**: Stop visualization
- **[ / ]**: Decrease/Increase animation speed

## Algorithms

### BFS (Breadth First Search)
- Explores all neighbors level by level
- Guarantees shortest path in unweighted graphs
- Time Complexity: O(V+E)

### DFS (Depth First Search)
- Explores as far as possible before backtracking
- Fast but not optimal
- Time Complexity: O(V+E)

### Dijkstra
- Finds shortest path using edge weights
- Optimal for weighted graphs
- Time Complexity: O((V+E)logV)

### A* (A-Star)
- Uses heuristic to guide search
- Optimal and efficient with admissible heuristic
- Time Complexity: O(b^d)

### Greedy Best-First
- Always expands node closest to goal by heuristic
- Fast but not optimal
- Time Complexity: O(b^m)

### AO* (Simulated)
- AND-OR graph search simulated on 2D grid
- Time Complexity: O(b^d)

### Beam Search
- Keeps only k best nodes at each level
- Memory efficient but incomplete
- Time Complexity: O(b*d*w)

### Bidirectional BFS
- Searches from both start and end simultaneously
- Faster in practice
- Time Complexity: O(b^d/2)

## Color Legend

- **Green Circle**: Start node
- **Red Circle**: End node
- **Dark Gray**: Walls
- **Purple**: Visited nodes
- **Light Purple**: Frontier (to be explored)
- **Bright Purple**: Final path
- **Orange**: Weighted cells (cost = 5)

## Tips

- Place walls to create mazes and see how different algorithms handle obstacles
- Use weighted cells to see how Dijkstra and A* handle different terrain costs
- Try the same maze with different algorithms to compare performance
- Adjust animation speed with [ and ] keys for faster/slower visualization