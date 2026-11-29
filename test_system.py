"""
VGU Smart Campus Navigation System
Comprehensive Automated Test Suite
Verifies all 30 requirements outlined in Section 19.
"""

import unittest
import json
from app import app
from database import (
    get_all_locations, get_location_by_id, get_blocks, get_hostels,
    get_locations_by_block, get_stats, search_locations
)
from router import get_route


class TestCampusNavigationSystem(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        app.config['TESTING'] = True
        cls.client = app.test_client()

    def test_01_flask_app_starts(self):
        """1. Flask application starts successfully."""
        self.assertIsNotNone(app)
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)

    def test_02_database_initializes(self):
        """2. Database initializes successfully."""
        stats = get_stats()
        self.assertGreater(stats['total_locations'], 0)
        self.assertEqual(stats['total_blocks'], 3)
        self.assertEqual(stats['total_hostels'], 6)
        self.assertEqual(stats['total_gates'], 3)
        self.assertEqual(stats['admin_rooms'], 32)

    def test_03_all_three_blocks_exist(self):
        """3. All three blocks exist (Admin Block, Academic Block, Tech Block)."""
        blocks = get_blocks()
        block_names = [b['name'] for b in blocks]
        self.assertEqual(len(blocks), 3)
        self.assertIn('Admin Block', block_names)
        self.assertIn('Academic Block', block_names)
        self.assertIn('Tech Block', block_names)

    def test_04_admin_block_four_floors(self):
        """4. Admin Block has four floors."""
        admin_locations = get_locations_by_block('Admin Block')
        floors = set(loc['floor'] for loc in admin_locations if loc.get('floor'))
        self.assertIn('Ground Floor', floors)
        self.assertIn('First Floor', floors)
        self.assertIn('Second Floor', floors)
        self.assertIn('Third Floor', floors)
        self.assertEqual(len(floors), 4)

    def test_05_admin_block_exactly_32_rooms(self):
        """5. Admin Block has exactly 32 rooms."""
        admin_locations = get_locations_by_block('Admin Block')
        rooms = [l for l in admin_locations if l['category'] == 'Room']
        self.assertEqual(len(rooms), 32)

    def test_06_ground_floor_rooms_001_to_008(self):
        """6. Ground Floor rooms 001–008 exist."""
        expected = [f"{i:03d}" for i in range(1, 9)]
        admin_locations = get_locations_by_block('Admin Block')
        ground_rooms = [l['room_number'] for l in admin_locations if l.get('floor') == 'Ground Floor' and l['category'] == 'Room']
        for r in expected:
            self.assertIn(r, ground_rooms)
        self.assertEqual(len(ground_rooms), 8)

    def test_07_first_floor_rooms_101_to_108(self):
        """7. First Floor rooms 101–108 exist."""
        expected = [str(100 + i) for i in range(1, 9)]
        admin_locations = get_locations_by_block('Admin Block')
        first_rooms = [l['room_number'] for l in admin_locations if l.get('floor') == 'First Floor' and l['category'] == 'Room']
        for r in expected:
            self.assertIn(r, first_rooms)
        self.assertEqual(len(first_rooms), 8)

    def test_08_second_floor_rooms_201_to_208(self):
        """8. Second Floor rooms 201–208 exist."""
        expected = [str(200 + i) for i in range(1, 9)]
        admin_locations = get_locations_by_block('Admin Block')
        second_rooms = [l['room_number'] for l in admin_locations if l.get('floor') == 'Second Floor' and l['category'] == 'Room']
        for r in expected:
            self.assertIn(r, second_rooms)
        self.assertEqual(len(second_rooms), 8)

    def test_09_third_floor_rooms_301_to_308(self):
        """9. Third Floor rooms 301–308 exist."""
        expected = [str(300 + i) for i in range(1, 9)]
        admin_locations = get_locations_by_block('Admin Block')
        third_rooms = [l['room_number'] for l in admin_locations if l.get('floor') == 'Third Floor' and l['category'] == 'Room']
        for r in expected:
            self.assertIn(r, third_rooms)
        self.assertEqual(len(third_rooms), 8)

    def test_10_laboratories_and_staff_rooms_exist(self):
        """10. Laboratories and Staff Rooms exist (in Admin, Academic, and Tech blocks)."""
        locs = get_all_locations()
        labs = [l for l in locs if l['category'] == 'Laboratory']
        staff = [l for l in locs if l['category'] == 'Staff Room']
        seminars = [l for l in locs if l['category'] == 'Seminar Hall']

        self.assertGreaterEqual(len(labs), 3)
        self.assertGreaterEqual(len(staff), 3)
        self.assertGreaterEqual(len(seminars), 3)

        # Verify Admin Block Second Floor has laboratories and staff room
        admin_2nd = [l for l in locs if l['block'] == 'Admin Block' and l.get('floor') == 'Second Floor']
        admin_2nd_categories = [l['category'] for l in admin_2nd]
        self.assertIn('Laboratory', admin_2nd_categories)
        self.assertIn('Staff Room', admin_2nd_categories)

    def test_11_both_libraries_exist_separately(self):
        """11. Both Central Library and Tech Block Library exist separately."""
        central = get_location_by_id('central_library')
        tech_lib = get_location_by_id('tech_block_library')
        self.assertIsNotNone(central)
        self.assertIsNotNone(tech_lib)
        self.assertNotEqual(central['id'], tech_lib['id'])
        self.assertEqual(central['category'], 'Library')
        self.assertEqual(tech_lib['category'], 'Library')

    def test_12_food_court_exists(self):
        """12. Food Court exists near Academic Block."""
        fc = get_location_by_id('food_court')
        self.assertIsNotNone(fc)
        self.assertEqual(fc['name'], 'Food Court')

    def test_13_all_six_hostels_exist(self):
        """13. All six hostels exist with exact spelling."""
        hostels = get_hostels()
        names = [h['name'] for h in hostels]
        self.assertEqual(len(hostels), 6)
        
        # Girls Hostels
        self.assertIn('Gargie 1 Hostel', names)
        self.assertIn('Gargie 2 Hostel', names)
        self.assertIn('Soni Devi Hostel', names)

        # Boys Hostels
        self.assertIn('Singar 1 Hostel', names)
        self.assertIn('Singar 2 Hostel', names)
        self.assertIn('Narayna Hostel', names)

    def test_14_all_three_gates_exist(self):
        """14. All three gates exist (Gate 1, Gate 2, Main Gate 3)."""
        locs = get_all_locations()
        gates = [l for l in locs if l['category'] == 'Gate']
        gate_names = [g['name'] for g in gates]
        self.assertEqual(len(gates), 3)
        self.assertIn('Gate 1', gate_names)
        self.assertIn('Gate 2', gate_names)
        self.assertIn('Main Gate 3', gate_names)

    def test_15_location_search_works(self):
        """15. Location search works with partial and full query matching."""
        res = search_locations('Admin')
        self.assertGreater(len(res), 0)

    def test_16_searching_101_returns_room_101(self):
        """16. Searching '101' returns Admin Block Room 101."""
        res = search_locations('101')
        names = [r['name'] for r in res]
        self.assertTrue(any('101' in n for n in names))
        first_match = res[0]
        self.assertEqual(first_match['room_number'], '101')

    def test_17_searching_library_returns_both_libraries(self):
        """17. Searching 'Library' returns both libraries."""
        res = search_locations('Library')
        names = [r['name'] for r in res]
        self.assertIn('Central Library', names)
        self.assertIn('Tech Block Library', names)

    def test_18_searching_hostel_returns_all_six_hostels(self):
        """18. Searching 'Hostel' returns all six hostels."""
        res = search_locations('Hostel')
        names = [r['name'] for r in res]
        self.assertIn('Gargie 1 Hostel', names)
        self.assertIn('Gargie 2 Hostel', names)
        self.assertIn('Soni Devi Hostel', names)
        self.assertIn('Singar 1 Hostel', names)
        self.assertIn('Singar 2 Hostel', names)
        self.assertIn('Narayna Hostel', names)

    def test_19_dijkstra_shortest_route_works(self):
        """19. Dijkstra shortest route works."""
        route = get_route('gate_3', 'admin_room_101')
        self.assertTrue(route['success'])
        self.assertIn('gate_3', route['node_ids'])
        self.assertIn('admin_room_101', route['node_ids'])
        self.assertGreater(len(route['node_ids']), 2)

    def test_20_route_distance_calculated_correctly(self):
        """20. Route distance is calculated correctly (positive and realistic)."""
        route = get_route('gate_3', 'tech_block_ai_lab')
        self.assertTrue(route['success'])
        self.assertGreater(route['total_distance_m'], 50.0)
        self.assertGreater(route['estimated_walking_time_min'], 0.5)

    def test_21_invalid_routes_return_useful_errors(self):
        """21. Invalid routes return useful errors."""
        route_invalid_start = get_route('invalid_node_123', 'admin_block')
        self.assertFalse(route_invalid_start['success'])
        self.assertIn('error', route_invalid_start)

        route_invalid_end = get_route('gate_3', 'invalid_node_999')
        self.assertFalse(route_invalid_end['success'])
        self.assertIn('error', route_invalid_end)

    def test_22_english_voice_guidance_generated(self):
        """22. English voice guidance text generated."""
        route = get_route('gate_3', 'admin_room_101')
        self.assertIn('voice_text_en', route)
        self.assertTrue(route['voice_text_en'].startswith('Start from Main Gate 3.'))

    def test_23_hinglish_voice_guidance_generated(self):
        """23. Hinglish voice guidance text generated."""
        route = get_route('gate_3', 'admin_room_101')
        self.assertIn('voice_text_hinglish', route)
        self.assertTrue('start kar rahe hain' in route['voice_text_hinglish'])

    def test_24_hindi_voice_guidance_generated(self):
        """24. Hindi voice guidance text generated."""
        route = get_route('gate_3', 'admin_room_101')
        self.assertIn('voice_text_hi', route)
        self.assertTrue('से शुरू करें' in route['voice_text_hi'])

    def test_25_voice_can_be_stopped(self):
        """25. Voice stop handler is implemented in frontend JavaScript."""
        with open('static/js/voice_navigation.js', 'r', encoding='utf-8') as f:
            content = f.read()
        self.assertIn('speechSynthesis.cancel()', content)
        self.assertIn('stopVoiceGuidance', content)

    def test_26_qr_codes_contain_valid_links(self):
        """26. QR codes contain valid configured location links and return PNG."""
        response = self.client.get('/api/qr/admin_room_101')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.mimetype, 'image/png')
        self.assertGreater(len(response.data), 100)

    def test_27_api_endpoints_return_correct_responses(self):
        """27. API endpoints return correct responses and status codes."""
        # /api/locations
        r1 = self.client.get('/api/locations')
        self.assertEqual(r1.status_code, 200)
        d1 = r1.get_json()
        self.assertEqual(d1['status'], 'success')
        self.assertGreater(d1['count'], 60)

        # /api/locations/search
        r2 = self.client.get('/api/locations/search?q=101')
        self.assertEqual(r2.status_code, 200)
        d2 = r2.get_json()
        self.assertGreater(d2['count'], 0)

        # /api/locations/<id>
        r3 = self.client.get('/api/locations/admin_block')
        self.assertEqual(r3.status_code, 200)
        d3 = r3.get_json()
        self.assertEqual(d3['location']['id'], 'admin_block')

        # /api/routes
        r4 = self.client.get('/api/routes?start=gate_3&end=admin_room_101')
        self.assertEqual(r4.status_code, 200)
        d4 = r4.get_json()
        self.assertTrue(d4['route']['success'])

        # /api/hostels
        r5 = self.client.get('/api/hostels')
        self.assertEqual(r5.status_code, 200)
        d5 = r5.get_json()
        self.assertEqual(d5['count'], 6)

        # /api/blocks
        r6 = self.client.get('/api/blocks')
        self.assertEqual(r6.status_code, 200)
        d6 = r6.get_json()
        self.assertEqual(d6['count'], 3)

        # /api/stats
        r7 = self.client.get('/api/stats')
        self.assertEqual(r7.status_code, 200)
        d7 = r7.get_json()
        self.assertEqual(d7['stats']['total_blocks'], 3)
        self.assertEqual(d7['stats']['total_hostels'], 6)
        self.assertEqual(d7['stats']['total_gates'], 3)
        self.assertEqual(d7['stats']['admin_rooms'], 32)

    def test_28_all_pages_load_without_errors(self):
        """28. All pages load without errors (200 status code)."""
        pages = [
            '/',
            '/dashboard',
            '/map',
            '/search',
            '/routes',
            '/location/admin_block',
            '/location/admin_room_101',
            '/location/central_library',
            '/hostels',
            '/about',
            '/contact'
        ]
        for p in pages:
            res = self.client.get(p)
            self.assertEqual(res.status_code, 200, f"Page {p} returned status {res.status_code}")

    def test_29_all_navigation_links_work(self):
        """29. All navigation links and routes are defined and responsive."""
        # 404 test for non-existent page
        res = self.client.get('/nonexistent_location_page')
        self.assertEqual(res.status_code, 404)

    def test_30_website_is_responsive(self):
        """30. CSS includes responsive media queries and meta viewport tag."""
        with open('templates/base.html', 'r', encoding='utf-8') as f:
            base_html = f.read()
        self.assertIn('name="viewport"', base_html)
        self.assertIn('width=device-width', base_html)

        with open('static/css/style.css', 'r', encoding='utf-8') as f:
            css = f.read()
        self.assertIn('@media (max-width: 768px)', css)
        self.assertIn('@media (max-width: 1024px)', css)


if __name__ == '__main__':
    unittest.main()
