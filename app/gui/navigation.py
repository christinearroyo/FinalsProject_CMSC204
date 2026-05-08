import os
import osmnx as ox
import networkx as nx
import folium


BASE_DIR = os.path.dirname(
    os.path.abspath(__file__)
)

MAP_PATH = os.path.join(
    BASE_DIR,
    "../maps/map.osm"
)


campus_buildings = {
    "Gate1": [14.261641, 121.397952],
    "Gate2": [14.263746, 121.398545],
    "CCS": [14.262205, 121.397252],
    "CIT": [14.263499, 121.396222],
    "COE": [14.263697, 121.398019],
    "CONAH": [14.263536, 121.397467],
    "CHMT": [14.263031, 121.397032],
    "CBAA": [14.262875, 121.396372],
    "CAS": [14.262345, 121.396270],
    "CCJE": [14.263239, 121.395916],
    "CTE": [14.262413, 121.396268],
    "Academic Building": [14.262709, 121.396458],
    "Old Admin Building": [14.262449, 121.396726],
    "Administration Building": [14.262288, 121.397660],
    "University Library": [14.262033, 121.398041],
    "University Cafeteria": [14.262652, 121.397080],
    "University Clinic": [14.263400, 121.397445],
    "Activity Center": [14.263078, 121.397708],
    "Student Services": [14.261773, 121.397767],
    "University Chapel": [14.262335, 121.397016],
    "Open Field": [14.262818, 121.398363],
    "Business Affairs Office": [14.262626, 121.397595],
    "Human Kinetics Center": [14.263317, 121.397611],
    "LSPU Supply Office": [14.262797, 121.396866],
    "LSPU Hotel": [14.262860, 121.397107],
    "Grandstand": [14.262678, 121.398802],
    "The Gears Publication": [14.263193, 121.398593],
    "Landbank ATM": [14.261672, 121.398041],
    "Commission on Audit Office": [14.261986, 121.397724],
    "Old Basic Education Building": [14.263442, 121.398537]
}


WALKABLE_TYPES = {
    "footway",
    "path",
    "pedestrian",
    "steps",
    "living_street",
    "service"
}


# ================= LOAD GRAPH =================
def load_campus_map():

    G = ox.graph_from_xml(
        MAP_PATH,
        simplify=True
    )

    G = ox.distance.add_edge_lengths(
        G
    )

    G = G.to_undirected()

    edges_to_remove = []

    for u, v, k, data in G.edges(
        keys=True,
        data=True
    ):

        highway = data.get(
            "highway"
        )

        if isinstance(
            highway,
            list
        ):

            allowed = any(
                h in WALKABLE_TYPES
                for h in highway
            )

        else:

            allowed = (
                highway
                in WALKABLE_TYPES
            )

        if not allowed:

            edges_to_remove.append(
                (u, v, k)
            )

    for edge in edges_to_remove:

        if G.has_edge(
            *edge
        ):

            G.remove_edge(
                *edge
            )

    G.remove_nodes_from(
        list(
            nx.isolates(
                G
            )
        )
    )

    return G


# ================= ROUTING =================
def find_route(
    graph,
    start_lat,
    start_lon,
    end_lat,
    end_lon
):

    start_node = ox.distance.nearest_nodes(
        graph,
        X=start_lon,
        Y=start_lat
    )

    end_node = ox.distance.nearest_nodes(
        graph,
        X=end_lon,
        Y=end_lat
    )

    road_route = nx.shortest_path(
        graph,
        source=start_node,
        target=end_node,
        weight="length",
        method="dijkstra"
    )

    return {
        "route": road_route,

        "start_pin": (
            start_lat,
            start_lon
        ),

        "end_pin": (
            end_lat,
            end_lon
        ),

        "start_snap": (
            graph.nodes[start_node]["y"],
            graph.nodes[start_node]["x"]
        ),

        "end_snap": (
            graph.nodes[end_node]["y"],
            graph.nodes[end_node]["x"]
        )
    }


# ================= MAP RENDER =================
def create_route_map(
    graph,
    route=None,
    start_name=None,
    end_name=None,
    center=None,
    zoom_start=17,
    single_marker=None
):

    # default center
    if center is None:

        avg_lat = sum(
            v[0]
            for v in campus_buildings.values()
        ) / len(campus_buildings)

        avg_lon = sum(
            v[1]
            for v in campus_buildings.values()
        ) / len(campus_buildings)

        center = (
            avg_lat,
            avg_lon
        )

    # create map
    m = folium.Map(
        location=center,
        zoom_start=zoom_start
    )

    # route drawing
    if route:

        road_nodes = route["route"]

        road_coords = [
            (
                graph.nodes[node]["y"],
                graph.nodes[node]["x"]
            )
            for node in road_nodes
        ]

        start_pin = route["start_pin"]

        end_pin = route["end_pin"]

        start_snap = route["start_snap"]

        end_snap = route["end_snap"]

        folium.PolyLine(
            [start_pin, start_snap],
            weight=4,
            dash_array="5,5"
        ).add_to(m)

        folium.PolyLine(
            road_coords,
            weight=6
        ).add_to(m)

        folium.PolyLine(
            [end_snap, end_pin],
            weight=4,
            dash_array="5,5"
        ).add_to(m)

        folium.Marker(
            start_pin,
            popup="Start",
            icon=folium.Icon(
                color="green"
            )
        ).add_to(m)

        folium.Marker(
            end_pin,
            popup="Destination",
            icon=folium.Icon(
                color="red"
            )
        ).add_to(m)

    # searched marker
    if single_marker:

        lat, lon, name = single_marker

        folium.Marker(
            [lat, lon],
            popup=name
        ).add_to(m)

    # all campus markers
    for name, coords in campus_buildings.items():

        folium.CircleMarker(
            location=coords,
            radius=5,
            fill=True,
            popup=name
        ).add_to(m)

    output_file = "route.html"

    m.save(
        output_file
    )

    return output_file