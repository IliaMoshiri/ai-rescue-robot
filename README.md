# AI Rescue Robot

A Python-based search algorithm laboratory for grid-based rescue missions. The project compares classical and heuristic search strategies in environments with obstacles, varying traversal costs, and multiple victims, using an interactive Pygame visualization and reproducible experiments.

## Features

- Six search algorithms: BFS, UCS, A*, Greedy Best-First Search, Weighted A*, and Multi-Rescue.
- Four-directional movement with walls, rubble, and hazardous terrain.
- Uniform and terrain-based movement costs.
- Interactive visualization of search progress and the final rescue route.
- Seed-based random map generation and predefined benchmark maps.
- JSON command-line output, automated tests, and CSV experiment results.

## Search Algorithms

| Algorithm | Priority | Objective / guarantee |
| --- | --- | --- |
| Breadth-First Search (BFS) | FIFO / depth | Minimum number of moves |
| Uniform-Cost Search (UCS) | `g(n)` | Minimum path cost |
| A* | `g(n) + h(n)` | Minimum path cost with the Manhattan heuristic |
| Greedy Best-First Search | `h(n)` | Goal-directed search; no optimality guarantee |
| Weighted A* | `g(n) + w * h(n)` | Adjustable search bias; optimal at weight 1 in this environment |
| Multi-Rescue | UCS on `(row, col, mask)` | Minimum total cost to rescue all victims |

Here, `g(n)` is the accumulated path cost and `h(n)` is the Manhattan distance to the goal. The heuristic is admissible and consistent in both cost modes because movement is restricted to four directions and every legal move costs at least 1.

Multi-Rescue extends the state with a bitmask representing rescued victims. For `V` traversable cells and `k` victims, the state space contains at most `V * 2^k` states.

## Environment and Cost Models

| Cell type | Uniform | Terrain |
| --- | ---: | ---: |
| Normal | 1 | 1 |
| Rubble | 1 | 5 |
| Hazard | 1 | 10 |
| Wall | Impassable | Impassable |

The robot can move up, right, down, or left. Costs are charged when entering a cell; the initial position has zero cost.

## Getting Started

### Prerequisites

- Python 3 (the project was developed using Python 3.14).
- Git.
- A graphical desktop environment for the Pygame viewer.

### Installation

```bash
git clone git@github.com:IliaMoshiri/ai-rescue-robot.git
cd ai-rescue-robot
python -m venv venv
```

Activate the virtual environment on Windows (PowerShell):

```powershell
.\venv\Scripts\Activate.ps1
```

On Linux or macOS:

```bash
source venv/bin/activate
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

### Run the Application

```bash
python main.py
```

Edit `run_setup.py` to configure the algorithm, cost mode, map source, random seed, victim count, heuristic weight, and animation settings. Optional algorithms are enabled through `config.json`.

### Example Commands

Compare BFS and UCS on a map where the shortest route is not the cheapest:

```bash
python main.py --map maps/two_rows.json --algorithm bfs --mode terrain
python main.py --map maps/two_rows.json --algorithm ucs --mode terrain
```

Run A* on a larger map:

```bash
python main.py --map maps/medium_01.json --algorithm astar --mode terrain
```

Run the optional algorithms:

```bash
python main.py --map maps/weighted_trap.json --algorithm greedy --mode terrain
python main.py --map maps/medium_01.json --algorithm weighted_astar --mode terrain --weight 5
python main.py --map maps/multi_rescue_2029_4.json --algorithm multi_rescue --mode terrain
```

Use `--cli` for JSON output without opening the graphical viewer:

```bash
python main.py --cli --map maps/medium_01.json --algorithm astar --mode terrain
```

### Visualization Controls

| Key | Action |
| --- | --- |
| Space | Pause / resume |
| Right Arrow | Advance one step |
| Home | Restart playback |
| Esc | Close the viewer |

Set `SHOW_SEARCH = True` in `run_setup.py` to visualize the search process as well as the final route.

## Map Generation

Generate a reproducible single-victim map:

```bash
python generate_map.py --seed 2026 --width 16 --height 12 --wall-density 0.22 --victims 1 --output maps/custom.json
```

Run a search on the generated map:

```bash
python main.py --map maps/custom.json --algorithm astar --mode terrain
```

For maps containing multiple victims, use `multi_rescue` instead of a single-goal algorithm.

## Experimental Results

The repository includes 60 core experiment configurations in `results.csv` and 206 comprehensive configurations in `results_all.csv`. Experiments use three repetitions per configuration and report the median execution time. Generated benchmarks use seeds 2026–2030.

### Medium Map — Terrain Mode

| Algorithm | Path cost | Steps | Expanded | Generated | Frontier peak | Median time (ms) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| BFS | 51 | 34 | 327 | 335 | 16 | 0.633 |
| UCS | 38 | 34 | 333 | 343 | 20 | 0.955 |
| A* | 38 | 34 | 176 | 219 | 49 | 0.609 |

A* achieves the same optimal cost as UCS while expanding approximately 47% fewer states in this benchmark. Its frontier peak is higher, illustrating that fewer expansions do not necessarily imply lower memory usage.

### Weighted Trap — Terrain Mode

| Algorithm | Path cost | Steps | Expanded |
| --- | ---: | ---: | ---: |
| Greedy | 102 | 12 | 13 |
| A* | 16 | 16 | 32 |

Greedy expands fewer states but returns a substantially more expensive route, demonstrating the trade-off between search effort and solution quality.

### Performance Metrics

- **Path cost:** Total traversal cost of the returned route.
- **Steps:** Number of moves in the route.
- **Expanded:** Number of valid recorded expansions, including the goal when found.
- **Generated:** Total frontier insertions, including the initial state and any repeated insertions.
- **Frontier peak:** Maximum recorded physical frontier size.
- **Execution time:** Search and recording time, excluding animation playback.

Reported timings are historical benchmark measurements and may vary across machines.

To reproduce the experiments:

```bash
python run_experiments.py
python run_all_experiments.py
```

These scripts regenerate the corresponding CSV result files.

## Testing

```bash
python -m unittest discover -s tests -v
```

The test suite includes public coursework tests and additional student-written tests for the Manhattan heuristic and weighted-terrain pathfinding behavior.

## Project Structure

```text
ai-rescue-robot/
├── main.py                 # Application entry point
├── run_setup.py            # Experiment and visualization settings
├── config.json             # Optional algorithm configuration
├── generate_map.py         # Random map generation CLI
├── requirements.txt        # Python dependencies
├── run_experiments.py      # Core benchmark runner
├── run_all_experiments.py  # Comprehensive benchmark runner
├── results.csv             # Core experiment results
├── results_all.csv         # Comprehensive experiment results
├── maps/                   # Predefined and generated maps
├── src/
│   ├── search.py           # BFS, UCS, and A*
│   ├── bonus.py            # Greedy, Weighted A*, and Multi-Rescue
│   ├── heuristics.py       # Manhattan distance
│   ├── model.py            # Grid model and traversal costs
│   ├── contracts.py        # Recording and search result contracts
│   ├── generator.py        # Seed-based map generation
│   ├── registry.py         # Algorithm registration
│   ├── runner.py           # Experiment orchestration
│   └── visualizer.py       # Pygame visualization
└── tests/                  # Automated tests
```

## Author and Acknowledgments

**Ilia Moshiri** — [GitHub](https://github.com/IliaMoshiri)

Developed as part of an Artificial Intelligence university course. The project builds on the provided coursework starter framework, including its interfaces, visualization infrastructure, and public tests. The student work focuses on search algorithm implementations, the heuristic, additional tests, and experimental evaluation.

No open-source license is asserted for the provided coursework materials. Redistribution of those materials is subject to the original course permissions.
