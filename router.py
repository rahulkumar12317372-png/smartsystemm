"""
VGU Smart Campus Navigation System
Routing Engine (Dijkstra Algorithm)
Calculates optimal campus navigation paths with turn-by-turn multilingual directions.
"""

import heapq
from database import get_all_edges, get_location_by_id, get_all_locations


class CampusRouter:
    def __init__(self):
        self.graph = {}
        self.edge_hints = {}  # (u, v) -> hints
        self.load_graph()

    def load_graph(self):
        """Construct the adjacency list and direction hints from database edges."""
        self.graph = {}
        self.edge_hints = {}

        edges = get_all_edges()
        for edge in edges:
            u = edge['source_id']
            v = edge['target_id']
            w = float(edge['weight'])

            if u not in self.graph:
                self.graph[u] = []
            self.graph[u].append((v, w))

            # Store hints
            self.edge_hints[(u, v)] = {
                'en': edge['direction_hint_en'] or f"Proceed towards {v.replace('_', ' ').title()}.",
                'hi': edge['direction_hint_hi'] or f"{v.replace('_', ' ').title()} की ओर आगे बढ़ें।",
                'hinglish': edge['direction_hint_hinglish'] or f"{v.replace('_', ' ').title()} ki taraf aage badhein."
            }

    def find_shortest_path(self, start_id, end_id):
        """
        Calculates the shortest route using Dijkstra's Algorithm.
        Returns a dictionary with status, distance, walking_time, path_nodes, and turn instructions.
        """
        # 1. Validation
        if not start_id or not end_id:
            return {
                'success': False,
                'error': 'Both starting location and destination must be provided.'
            }

        start_loc = get_location_by_id(start_id)
        end_loc = get_location_by_id(end_id)

        if not start_loc:
            return {
                'success': False,
                'error': f"Starting location '{start_id}' was not found in campus database."
            }

        if not end_loc:
            return {
                'success': False,
                'error': f"Destination location '{end_id}' was not found in campus database."
            }

        # 2. Identical start and end
        if start_id == end_id:
            return {
                'success': True,
                'is_same_location': True,
                'start': start_loc,
                'destination': end_loc,
                'total_distance_m': 0.0,
                'estimated_walking_time_min': 0.0,
                'estimated_walking_time_text': '0 min',
                'node_ids': [start_id],
                'path': [start_loc],
                'instructions_en': [f"You are already at {start_loc['name']}."],
                'instructions_hi': [f"आप पहले से ही {start_loc['name']} पर उपस्थित हैं।"],
                'instructions_hinglish': [f"Aap pehle se hi {start_loc['name']} par hain."],
                'voice_text_en': f"You are already at {start_loc['name']}.",
                'voice_text_hi': f"आप पहले से ही {start_loc['name']} पर हैं।",
                'voice_text_hinglish': f"Aap pehle se hi {start_loc['name']} par hain."
            }

        # Ensure graph is populated
        if start_id not in self.graph or end_id not in self.graph:
            # Try reloading graph in case of recent DB updates
            self.load_graph()
            if start_id not in self.graph or end_id not in self.graph:
                return {
                    'success': False,
                    'error': f"No route available between '{start_loc['name']}' and '{end_loc['name']}' (unconnected map node)."
                }

        # 3. Dijkstra's Algorithm
        distances = {node: float('inf') for node in self.graph}
        previous = {node: None for node in self.graph}
        distances[start_id] = 0.0

        # Priority queue stores (distance, node_id)
        pq = [(0.0, start_id)]

        while pq:
            curr_dist, curr_node = heapq.heappop(pq)

            if curr_node == end_id:
                break

            if curr_dist > distances[curr_node]:
                continue

            for neighbor, weight in self.graph.get(curr_node, []):
                new_dist = curr_dist + weight
                if new_dist < distances.get(neighbor, float('inf')):
                    distances[neighbor] = new_dist
                    previous[neighbor] = curr_node
                    heapq.heappush(pq, (new_dist, neighbor))

        # Check if destination was reached
        if distances[end_id] == float('inf'):
            return {
                'success': False,
                'error': f"No connecting walking route could be found from '{start_loc['name']}' to '{end_loc['name']}'."
            }

        # 4. Reconstruct Path
        path_ids = []
        curr = end_id
        while curr:
            path_ids.append(curr)
            curr = previous.get(curr)
        path_ids.reverse()

        total_distance = round(distances[end_id], 1)
        # Standard average walking speed: ~1.2 m/s or 72 m/min, with floor stairs overhead
        walking_time_min = round(max(1.0, total_distance / 75.0), 1)
        time_text = f"{int(walking_time_min)} min" if walking_time_min >= 1 else "Less than 1 min"

        # 5. Build rich path details
        full_path_nodes = []
        for nid in path_ids:
            loc = get_location_by_id(nid)
            if loc:
                full_path_nodes.append(loc)

        # 6. Generate Step-by-Step Instructions
        instructions_en = []
        instructions_hi = []
        instructions_hinglish = []

        # Initial step
        instructions_en.append(f"Start from {start_loc['name']}.")
        instructions_hi.append(f"{start_loc['name']} से शुरू करें।")
        instructions_hinglish.append(f"{start_loc['name']} se start karein.")

        for i in range(len(path_ids) - 1):
            u = path_ids[i]
            v = path_ids[i + 1]
            hints = self.edge_hints.get((u, v), {
                'en': f"Walk towards {v.replace('_', ' ').title()}.",
                'hi': f"{v.replace('_', ' ').title()} की ओर आगे बढ़ें।",
                'hinglish': f"{v.replace('_', ' ').title()} ki taraf aage badhein."
            })
            instructions_en.append(hints['en'])
            instructions_hi.append(hints['hi'])
            instructions_hinglish.append(hints['hinglish'])

        # Destination step
        instructions_en.append(f"You have reached your destination: {end_loc['name']}.")
        instructions_hi.append(f"आप अपने गंतव्य {end_loc['name']} पर पहुँच गए हैं।")
        instructions_hinglish.append(f"Aap apni destination {end_loc['name']} par pahunch gaye hain.")

        # Consolidated single voice prompt texts
        voice_text_en = f"Start from {start_loc['name']}. " + " ".join(instructions_en[1:-1]) + f" You have reached {end_loc['name']}."
        voice_text_hi = f"{start_loc['name']} से शुरू करें। " + " ".join(instructions_hi[1:-1]) + f" आप अपने गंतव्य {end_loc['name']} पर पहुँच गए हैं।"
        voice_text_hinglish = f"Aap {start_loc['name']} se start kar rahe hain. " + " ".join(instructions_hinglish[1:-1]) + f" Aap apni destination {end_loc['name']} par pahunch gaye hain."

        return {
            'success': True,
            'is_same_location': False,
            'start': start_loc,
            'destination': end_loc,
            'total_distance_m': total_distance,
            'estimated_walking_time_min': walking_time_min,
            'estimated_walking_time_text': time_text,
            'node_ids': path_ids,
            'path': full_path_nodes,
            'instructions_en': instructions_en,
            'instructions_hi': instructions_hi,
            'instructions_hinglish': instructions_hinglish,
            'voice_text_en': voice_text_en,
            'voice_text_hi': voice_text_hi,
            'voice_text_hinglish': voice_text_hinglish
        }


# Singleton instance
campus_router = CampusRouter()


def get_route(start_id, end_id):
    """Convenience helper to compute campus route."""
    return campus_router.find_shortest_path(start_id, end_id)


if __name__ == '__main__':
    # Test sample routes
    print("Testing Route: Main Gate 3 -> Admin Block Room 101")
    res = get_route('gate_3', 'admin_room_101')
    print("Success:", res['success'])
    print("Distance:", res.get('total_distance_m'), "meters")
    print("Time:", res.get('estimated_walking_time_text'))
    print("Path nodes:", res.get('node_ids'))
    print("Voice Hinglish:", res.get('voice_text_hinglish'))
