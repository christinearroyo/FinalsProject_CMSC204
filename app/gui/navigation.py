import os
import osmnx as ox
import networkx as nx
import folium
from shapely.geometry import Polygon, Point

# Absolute path to map.osm
BASE_DIR = os.path.dirname(os.path.abspath(__file__))  # app/gui
MAP_PATH = os.path.join(BASE_DIR, "../maps/map.osm")    # app/maps/map.osm

# Campus building coordinates
campus_buildings = {
    "CCS": [14.262205, 121.397252],
    "CIT": [14.263499, 121.396222],
    "COE": [14.263697, 121.398019],
    "CONAH": [14.263536, 121.397467],
    "CHMT": [14.263031, 121.397032],
    "CBAA": [14.262875, 121.396372],
    "CAS": [14.262345, 121.396270],
    "CCJE": [14.263239, 121.395916],
    "Academic Building": [14.262709, 121.396458],
    "Old Admin Building": [14.262449, 121.396726],
    "Administration Building": [14.262288, 121.397660],
    "Business Affairs Office": [14.262626, 121.397595],
    "University Library": [14.262033, 121.398041],
    "University Cafeteria": [14.262652, 121.397080],
    "University Clinic": [14.263400, 121.397445],
    "Activity Center": [14.263078, 121.397708],
    "Human Kinetics Center": [14.263317, 121.397611],
    "Student Services": [14.261773, 121.397767],
    "University Chapel": [14.262335, 121.397016],
    "LSPU Supply Office": [14.262797, 121.396866],
    "LSPU Hotel": [14.262860, 121.397107],
    "Open Field": [14.262818, 121.398363],
    "Grandstand": [14.262678, 121.398802],
    "The Gears Publication": [14.263193, 121.398593],
    "Landbank ATM": [14.261672, 121.398041],
    "Commision on Audit Office": [14.261986, 121.397724],
    "Old Basic Education Building": [14.263442, 121.398537],
    "Gate1": [14.261641, 121.397952],
    "Gate2": [14.263746, 121.398545]
}

# Rough polygon covering campus
campus_polygon = Polygon([
    (14.261500, 121.395800),
    (14.261500, 121.399000),
    (14.264000, 121.399000),
    (14.264000, 121.395800)
])

def load_campus_map():
    """Load OSM graph restricted to campus polygon"""
    G = ox.graph_from_xml(MAP_PATH, simplify=True)
    nodes_inside = [n for n, data in G.nodes(data=True)
                    if campus_polygon.contains(Point(data['y'], data['x']))]
    G_sub = G.subgraph(nodes_inside).copy()
    return G_sub

def find_route(graph, start_lat, start_lon, end_lat, end_lon):
    """Shortest path restricted to campus graph"""
    start_node = ox.distance.nearest_nodes(graph, start_lon, start_lat)
    end_node = ox.distance.nearest_nodes(graph, end_lon, end_lat)
    route = nx.shortest_path(graph, start_node, end_node, weight="length")
    return route

def create_route_map(graph, route=None, start_name=None, end_name=None, zoom_start=17, single_marker=None):
    """Generate folium map"""
    if route:
        route_coords = [(graph.nodes[n]['y'], graph.nodes[n]['x']) for n in route]
        center_lat = sum(lat for lat, lon in route_coords) / len(route_coords)
        center_lon = sum(lon for lat, lon in route_coords) / len(route_coords)
        m = folium.Map(location=[center_lat, center_lon], zoom_start=zoom_start)
        folium.PolyLine(route_coords, weight=5, color="blue").add_to(m)
        folium.Marker(route_coords[0], popup=f"Start: {start_name}", icon=folium.Icon(color="green")).add_to(m)
        folium.Marker(route_coords[-1], popup=f"Destination: {end_name}", icon=folium.Icon(color="red")).add_to(m)
    else:
        if single_marker:
            lat, lon, name = single_marker
            m = folium.Map(location=[lat, lon], zoom_start=zoom_start)
            folium.Marker([lat, lon], popup=name, icon=folium.Icon(color="red")).add_to(m)
        else:
            avg_lat = sum(lat for lat, lon in campus_buildings.values()) / len(campus_buildings)
            avg_lon = sum(lon for lat, lon in campus_buildings.values()) / len(campus_buildings)
            m = folium.Map(location=[avg_lat, avg_lon], zoom_start=zoom_start)

    # Draw all campus buildings
    for name, coords in campus_buildings.items():
        folium.CircleMarker(location=coords, radius=4, color="blue", fill=True, popup=name).add_to(m)

    m.save("route.html")
    return "route.html"