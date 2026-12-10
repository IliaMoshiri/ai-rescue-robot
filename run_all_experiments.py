
import csv
import json
from pathlib import Path
from statistics import median

from src.generator import generate
from src.model import Grid
from src.registry import ROOT, run_search, capabilities


# Standard maps
MAP_FILES = [
    "maps/easy_01.json",
    "maps/easy_02.json",
    "maps/medium_01.json",
    "maps/weighted_trap.json",
    "maps/no_solution.json",
]

# Five generated maps with one victim
SINGLE_SEEDS = [2026, 2027, 2028, 2029, 2030]

# Three maps with different numbers of victims
MULTI_CONFIGS = [
    (2027, 2),
    (2028, 3),
    (2029, 4),
]

# Map generation settings
WIDTH = 16
HEIGHT = 12
WALL_DENSITY = 0.22
REPETITIONS = 3

# Weighted A* settings
WEIGHTS = [1, 1.5, 2, 3, 5]

COST_MODES = ["uniform", "terrain"]

SINGLE_GOAL_ALGORITHMS = [
    "bfs",
    "ucs",
    "astar",
    "greedy",
    "weighted_astar",
]


def save_map(grid, filename):
    maps_folder = ROOT / "maps"
    maps_folder.mkdir(parents=True, exist_ok=True)

    path = maps_folder / filename

    path.write_text(
        json.dumps(grid.as_dict(), ensure_ascii=False, indent=4),
        encoding="utf-8"
    )

    return path


def load_maps():
    maps = []

    # Load standard maps
    for map_file in MAP_FILES:
        path = ROOT / map_file
        grid = Grid.load(path)
        maps.append((Path(map_file).stem, grid))

    # Generate single-victim maps
    for seed in SINGLE_SEEDS:
        grid = generate(
            seed=seed,
            width=WIDTH,
            height=HEIGHT,
            wall_density=WALL_DENSITY,
            victims=1,
            solvable=True
        )

        name = f"generated_{seed}"
        save_map(grid, f"{name}.json")
        maps.append((name, grid))

    # Generate multi-victim maps
    for seed, victims in MULTI_CONFIGS:
        grid = generate(
            seed=seed,
            width=8,
            height=8,
            wall_density=0.15,
            victims=victims,
            solvable=True
        )

        name = f"multi_rescue_{seed}_{victims}"
        save_map(grid, f"{name}.json")
        maps.append((name, grid))

    return maps


def build_jobs(maps):
    jobs = []

    for map_name, grid in maps:
        algorithms = []

        # Single-goal algorithms only work with one victim
        if len(grid.goals) == 1:
            algorithms.extend(SINGLE_GOAL_ALGORITHMS)

        # Multi-Rescue supports one or multiple victims
        algorithms.append("multi_rescue")

        for algorithm in algorithms:
            weights = WEIGHTS if algorithm == "weighted_astar" else [None]

            for mode in COST_MODES:
                for weight in weights:
                    jobs.append((map_name, grid, algorithm, mode, weight))

    return jobs


def run_experiments():
    available = {
        item["id"]: item["enabled"]
        for item in capabilities()
    }

    required_bonuses = ["greedy", "weighted_astar", "multi_rescue"]
    disabled = [name for name in required_bonuses if not available.get(name)]

    if disabled:
        raise RuntimeError(
            "Enable these bonuses in config.json first: "
            + ", ".join(disabled)
        )

    maps = load_maps()
    jobs = build_jobs(maps)

    rows = []
    total = len(jobs)

    print("\nStarting comprehensive experiments...")
    print("Maps:", len(maps))
    print("Experiment combinations:", total)
    print("Repetitions:", REPETITIONS)
    print("Total search runs:", total * REPETITIONS)
    print()

    for index, job in enumerate(jobs, start=1):
        map_name, grid, algorithm, mode, weight = job

        results = []

        for _ in range(REPETITIONS):
            result = run_search(
                grid,
                algorithm,
                mode,
                weight=weight if weight is not None else 2.0,
                trace=False
            )
            results.append(result)

        representative = results[-1]
        times = [result.elapsed_ms for result in results]
        found = representative.status == "found"

        row = {
            "map": map_name,
            "victims": len(grid.goals),
            "algorithm": algorithm,
            "cost_mode": mode,
            "weight": weight if weight is not None else "",
            "status": representative.status,
            "path_cost": representative.cost if found else "N/A",
            "steps": (
                representative.as_dict().get("steps", "N/A")
                if found else "N/A"
            ),
            "expanded": representative.expanded,
            "generated": representative.generated,
            "frontier_peak": representative.frontier_peak,
            "time_1_ms": times[0],
            "time_2_ms": times[1],
            "time_3_ms": times[2],
            "median_time_ms": median(times),
        }

        rows.append(row)

        weight_text = f" | w={weight}" if weight is not None else ""

        print(
            f"[{index}/{total}] "
            f"{map_name} | {algorithm} | {mode}"
            f"{weight_text} | {representative.status} | "
            f"Median: {median(times):.3f} ms"
        )

    output = ROOT / "results_all.csv"

    fieldnames = [
        "map",
        "victims",
        "algorithm",
        "cost_mode",
        "weight",
        "status",
        "path_cost",
        "steps",
        "expanded",
        "generated",
        "frontier_peak",
        "time_1_ms",
        "time_2_ms",
        "time_3_ms",
        "median_time_ms",
    ]

    with output.open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    print("\nAll experiments completed.")
    print("Total combinations:", total)
    print("Total executions:", total * REPETITIONS)
    print("Results saved to:", output)


if __name__ == "__main__":
    run_experiments()
