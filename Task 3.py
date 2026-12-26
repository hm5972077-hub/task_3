"""
Road Network Designer
Find the cheapest way to connect all cities using a Minimum Spanning Tree (MST).
This project implements both Prim's and Kruskal's algorithms.
"""

import matplotlib.pyplot as plt


# -------------------- Input: cities and possible roads --------------------

CITIES = ["Cairo", "Alexandria", "Giza", "Mansoura", "Tanta", "Suez"]

# Each road is (city_1, city_2, construction_cost)
ROADS = [
    ("Cairo", "Giza", 4),
    ("Cairo", "Suez", 7),
    ("Cairo", "Tanta", 8),
    ("Giza", "Tanta", 5),
    ("Giza", "Alexandria", 10),
    ("Tanta", "Mansoura", 3),
    ("Tanta", "Alexandria", 6),
    ("Mansoura", "Alexandria", 4),
    ("Suez", "Mansoura", 9),
    ("Suez", "Tanta", 11),
]

# Approximate positions used only to draw the network map.
POSITIONS = {
    "Alexandria": (0.5, 3.2),
    "Mansoura": (3.0, 3.5),
    "Tanta": (2.5, 2.4),
    "Giza": (1.7, 1.5),
    "Cairo": (3.0, 1.2),
    "Suez": (4.5, 0.8),
}


# -------------------- Prim's Algorithm --------------------

def prim_mst(cities, roads, start_city=None):
    """Return MST edges and total cost using Prim's algorithm."""
    if not cities:
        return [], 0

    start_city = start_city or cities[0]
    if start_city not in cities:
        raise ValueError("Start city must exist in CITIES.")

    adjacency = {city: [] for city in cities}
    for city1, city2, cost in roads:
        if city1 not in adjacency or city2 not in adjacency:
            raise ValueError(f"Unknown city in road: {city1}, {city2}")
        adjacency[city1].append((cost, city2))
        adjacency[city2].append((cost, city1))

    visited = {start_city}
    mst_edges = []
    total_cost = 0

    while len(visited) < len(cities):
        best_edge = None

        # Find the cheapest road from a visited city to an unvisited city.
        for current_city in visited:
            for cost, next_city in adjacency[current_city]:
                if next_city not in visited:
                    if best_edge is None or cost < best_edge[0]:
                        best_edge = (cost, current_city, next_city)

        if best_edge is None:
            raise ValueError("The road network is disconnected; not all cities can be connected.")

        cost, city1, city2 = best_edge
        visited.add(city2)
        mst_edges.append((city1, city2, cost))
        total_cost += cost

    return mst_edges, total_cost


# -------------------- Kruskal's Algorithm --------------------

def kruskal_mst(cities, roads):
    """Return MST edges and total cost using Kruskal's algorithm."""
    parent = {city: city for city in cities}
    rank = {city: 0 for city in cities}

    def find(city):
        if parent[city] != city:
            parent[city] = find(parent[city])
        return parent[city]

    def union(city1, city2):
        root1, root2 = find(city1), find(city2)
        if root1 == root2:
            return False

        if rank[root1] < rank[root2]:
            parent[root1] = root2
        elif rank[root1] > rank[root2]:
            parent[root2] = root1
        else:
            parent[root2] = root1
            rank[root1] += 1
        return True

    mst_edges = []
    total_cost = 0

    for city1, city2, cost in sorted(roads, key=lambda road: road[2]):
        if union(city1, city2):
            mst_edges.append((city1, city2, cost))
            total_cost += cost
            if len(mst_edges) == len(cities) - 1:
                break

    if len(mst_edges) != len(cities) - 1:
        raise ValueError("The road network is disconnected; not all cities can be connected.")

    return mst_edges, total_cost


# -------------------- Display and visualization --------------------

def print_result(title, edges, total_cost):
    print(f"\n{title}")
    print("-" * len(title))
    for city1, city2, cost in edges:
        print(f"{city1:12s} -- {city2:12s} : {cost}")
    print(f"Total minimum cost: {total_cost}")


def draw_network(cities, roads, mst_edges):
    """Draw all possible roads in grey and selected MST roads in green."""
    mst_pairs = {
        frozenset((city1, city2))
        for city1, city2, _ in mst_edges
    }

    fig, ax = plt.subplots(figsize=(10, 6))

    # Draw all candidate roads.
    for city1, city2, cost in roads:
        x1, y1 = POSITIONS[city1]
        x2, y2 = POSITIONS[city2]
        ax.plot([x1, x2], [y1, y2], color="lightgray", linewidth=1.5, zorder=1)

        mid_x, mid_y = (x1 + x2) / 2, (y1 + y2) / 2
        ax.text(mid_x, mid_y, str(cost), color="dimgray", fontsize=9,
                bbox=dict(facecolor="white", edgecolor="none", alpha=0.8), zorder=2)

    # Highlight roads selected by the MST.
    for city1, city2, cost in mst_edges:
        x1, y1 = POSITIONS[city1]
        x2, y2 = POSITIONS[city2]
        ax.plot([x1, x2], [y1, y2], color="seagreen", linewidth=3.5, zorder=3)

    # Draw city nodes and labels.
    for city in cities:
        x, y = POSITIONS[city]
        ax.scatter(x, y, s=650, color="steelblue", edgecolors="white",
                   linewidths=2, zorder=4)
        ax.text(x, y, city, color="white", ha="center", va="center",
                fontsize=9, fontweight="bold", zorder=5)

    ax.set_title("Road Network Designer - Minimum Spanning Tree", fontsize=14)
    ax.text(0.02, 0.02, "Green = selected minimum-cost roads | Grey = other possible roads",
            transform=ax.transAxes, fontsize=9)
    ax.axis("off")
    ax.margins(0.15)
    plt.tight_layout()
    plt.savefig("road_network_mst.png", dpi=200)
    plt.show()


if __name__ == "__main__":
    prim_edges, prim_cost = prim_mst(CITIES, ROADS, start_city="Cairo")
    kruskal_edges, kruskal_cost = kruskal_mst(CITIES, ROADS)

    print("Cities:", ", ".join(CITIES))
    print_result("Prim's Algorithm", prim_edges, prim_cost)
    print_result("Kruskal's Algorithm", kruskal_edges, kruskal_cost)

    # Both algorithms must produce the same minimum total cost.
    assert prim_cost == kruskal_cost
    print("\nVerification: Prim and Kruskal found the same minimum cost.")

    draw_network(CITIES, ROADS, prim_edges)
