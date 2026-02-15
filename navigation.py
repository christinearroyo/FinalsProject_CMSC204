import flet as ft
import heapq

# ---------------- GRAPH DATA ----------------
campus_graph = {
    "Gate": {"Library": 5, "Cafeteria": 7},
    "Library": {"Gate": 5, "Science Building": 4},
    "Cafeteria": {"Gate": 7, "Gym": 3},
    "Science Building": {"Library": 4, "Gym": 6},
    "Gym": {"Cafeteria": 3, "Science Building": 6},
}

# ---------------- DIJKSTRA ----------------
def dijkstra(graph, start, end):
    pq = [(0, start, [])]
    visited = set()

    while pq:
        cost, node, path = heapq.heappop(pq)

        if node in visited:
            continue

        path = path + [node]
        visited.add(node)

        if node == end:
            return cost, path

        for neighbor, weight in graph[node].items():
            if neighbor not in visited:
                heapq.heappush(pq, (cost + weight, neighbor, path))

    return float("inf"), []

# ---------------- FLET APP ----------------
def main(page: ft.Page):
    page.title = "Campus Navigation System"
    page.window_width = 500
    page.window_height = 550
    page.vertical_alignment = ft.MainAxisAlignment.CENTER

    buildings = list(campus_graph.keys())

    start_dd = ft.Dropdown(
        label="Start Location",
        options=[ft.dropdown.Option(b) for b in buildings],
        width=300,
    )

    end_dd = ft.Dropdown(
        label="Destination",
        options=[ft.dropdown.Option(b) for b in buildings],
        width=300,
    )

    result_text = ft.Text(size=16, weight="bold")

    def find_path(e):
        if not start_dd.value or not end_dd.value:
            result_text.value = "⚠ Please select both locations."
            page.update()
            return

        distance, path = dijkstra(
            campus_graph, start_dd.value, end_dd.value
        )

        if distance == float("inf"):
            result_text.value = "No path found."
        else:
            route = " → ".join(path)
            result_text.value = (
                f"📏 Distance: {distance} units\n"
                f"🧭 Route: {route}"
            )

        page.update()

    page.add(
        ft.Column(
            [
                ft.Text("🏫 Campus Navigation App", size=22, weight="bold"),
                start_dd,
                end_dd,
                ft.ElevatedButton("Find Shortest Path", on_click=find_path),
                result_text,
            ],
            alignment=ft.MainAxisAlignment.CENTER,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=20,
        )
    )

ft.app(target=main)
