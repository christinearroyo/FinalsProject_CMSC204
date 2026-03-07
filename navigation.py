import osmnx as ox
import networkx as nx
import folium

# Campus building coordinates (added Gate1 and Gate2)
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

def load_campus_map():
    """
    Load campus OSM map graph.
    Make sure map.osm is exported from OpenStreetMap for your campus area.
    """
    graph = ox.graph_from_xml("map.osm", simplify=True)
    return graph

def find_route(graph, start_lat, start_lon, end_lat, end_lon):
    """
    Find the shortest route between two points using NetworkX and OSMnx.
    """
    start_node = ox.distance.nearest_nodes(graph, start_lon, start_lat)
    end_node = ox.distance.nearest_nodes(graph, end_lon, end_lat)

    route = nx.shortest_path(graph, start_node, end_node, weight="length")
    return route

def create_route_map(graph, route, start_name=None, end_name=None):
    """
    Generate a responsive Folium map that fits the right side and resizes automatically.
    """
    # Center map on campus or route
    if not route:
        avg_lat = sum(lat for lat, lon in campus_buildings.values()) / len(campus_buildings)
        avg_lon = sum(lon for lat, lon in campus_buildings.values()) / len(campus_buildings)
        m = folium.Map(location=[avg_lat, avg_lon], zoom_start=17, control_scale=True)
    else:
        route_coords = [(graph.nodes[n]['y'], graph.nodes[n]['x']) for n in route]
        center_lat = sum(lat for lat, lon in route_coords) / len(route_coords)
        center_lon = sum(lon for lat, lon in route_coords) / len(route_coords)
        m = folium.Map(location=[center_lat, center_lon], zoom_start=17, control_scale=True)

        # Draw route
        folium.PolyLine(route_coords, weight=4, color="blue", opacity=0.7).add_to(m)
        # Start marker
        folium.Marker(route_coords[0], popup=f"Start: {start_name}" if start_name else "Start",
                      icon=folium.Icon(color="green", icon="play")).add_to(m)
        # Destination marker
        folium.Marker(route_coords[-1], popup=f"Destination: {end_name}" if end_name else "Destination",
                      icon=folium.Icon(color="red", icon="flag")).add_to(m)

    # Add all campus buildings as smaller blue circles
    for name, coords in campus_buildings.items():
        folium.CircleMarker(location=coords, radius=4, color="blue",
                            fill=True, fill_opacity=0.6, popup=name).add_to(m)

    # Save map
    m.save("route.html")
    return "route.html"