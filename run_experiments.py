
import csv
import json
from pathlib import Path
from statistics import median

from src.generator import generate
from src.model import Grid
from src.registry import ROOT, run_search


ALGORITHMS = ["bfs", "ucs", "astar"]
COST_MODES = ["uniform", "terrain"]

MAP_FILES = [
    "maps/easy_01.json",
    "maps/easy_02.json",
    "maps/medium_01.json",
    "maps/weighted_trap.json",
    "maps/no_solution.json",
]

SEEDS = [2026, 2027, 2028, 2029, 2030]
REPETITIONS = 3

WIDTH = 16
HEIGHT = 12
WALL_DENSITY = 0.22
VICTIMS = 1
GUARANTEE_PATH = True


def load_maps():
    maps = []

    # Load the five standard maps
    for map_file in MAP_FILES:
        path = ROOT / map_file
        grid = Grid.load(path)
        maps.append((Path(map_file).stem, grid))

    # Generate and save five reproducible maps
    maps_folder = ROOT / "maps"
    maps_folder.mkdir(parents=True, exist_ok=True)

    for seed in SEEDS:
        grid = generate(
            seed=seed,
            width=WIDTH,
            height=HEIGHT,
            wall_density=WALL_DENSITY,
            victims=VICTIMS,
            solvable=GUARANTEE_PATH
        )

        map_name = f"generated_{seed}"
        output_path = maps_folder / f"{map_name}.json"

        output_path.write_text(
            json.dumps(grid.as_dict(), ensure_ascii=False, indent=4),
            encoding="utf-8"
        )

        maps.append((map_name, grid))

        print(f"Saved map: {output_path.name}")

    return maps


def run_experiments():
    maps = load_maps()
    rows = []

    total = len(maps) * len(ALGORITHMS) * len(COST_MODES)

    print("\nStarting experiments...")
    print("Maps:", len(maps))
    print("Algorithms:", len(ALGORITHMS))
    print("Cost modes:", len(COST_MODES))
    print("Repetitions:", REPETITIONS)
    print("Total combinations:", total)
    print()

    completed = 0

    for map_name, grid in maps:
        for mode in COST_MODES:
            for algorithm in ALGORITHMS:

                results = []

                for _ in range(REPETITIONS):
                    result = run_search(
                        grid,
                        algorithm,
                        mode,
                        trace=False
                    )
                    results.append(result)

                times = [result.elapsed_ms for result in results]
                representative = results[-1]

                found = representative.status == "found"

                row = {
                    "map": map_name,
                    "algorithm": algorithm,
                    "cost_mode": mode,
                    "status": representative.status,
                    "path_cost": representative.cost if found else "N/A",
                    "steps": representative.as_dict()["steps"] if found else "N/A",
                    "expanded": representative.expanded,
                    "generated": representative.generated,
                    "frontier_peak": representative.frontier_peak,
                    "time_1_ms": times[0],
                    "time_2_ms": times[1],
                    "time_3_ms": times[2],
                    "median_time_ms": median(times),
                }

                rows.append(row)
                completed += 1

                print(
                    f"[{completed}/{total}] "
                    f"{map_name} | {algorithm} | {mode} | "
                    f"{representative.status} | "
                    f"Median: {median(times):.3f} ms"
                )

    output = ROOT / "results.csv"

    with output.open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

    print("\nAll experiments completed.")
    print("Results saved to:", output)


if __name__ == "__main__":
    run_experiments()
