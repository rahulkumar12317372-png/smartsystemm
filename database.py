"""
VGU Smart Campus Navigation System
Database Module (SQLite)
Manages locations, map nodes, graph edges, and search history.
"""

import sqlite3
import os
import json
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'campus.db')


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Initialize database tables and populate sample seed data."""
    conn = get_db()
    cursor = conn.cursor()

    # Create locations table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS locations (
        id TEXT PRIMARY KEY,
        name TEXT NOT NULL,
        category TEXT NOT NULL,
        block TEXT,
        floor TEXT,
        room_number TEXT,
        description TEXT,
        facilities TEXT,
        x REAL NOT NULL,
        y REAL NOT NULL,
        is_searchable INTEGER DEFAULT 1,
        is_popular INTEGER DEFAULT 0,
        is_main_block INTEGER DEFAULT 0,
        image_url TEXT,
        metadata TEXT
    )
    ''')

    # Create graph edges table for Dijkstra routing
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS edges (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        source_id TEXT NOT NULL,
        target_id TEXT NOT NULL,
        weight REAL NOT NULL,
        direction_hint_en TEXT,
        direction_hint_hi TEXT,
        direction_hint_hinglish TEXT,
        FOREIGN KEY (source_id) REFERENCES locations (id),
        FOREIGN KEY (target_id) REFERENCES locations (id)
    )
    ''')

    # Create search history table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS search_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        query TEXT NOT NULL,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    ''')

    conn.commit()

    # Populate seed data if table is empty
    cursor.execute('SELECT COUNT(*) FROM locations')
    count = cursor.fetchone()[0]

    if count == 0:
        seed_data(cursor)
        conn.commit()

    conn.close()


def seed_data(cursor):
    """Seed campus data conforming strictly to VGU Campus Navigation specifications."""

    locations = []
    edges = []

    # -------------------------------------------------------------------------
    # 1. THREE MAIN CAMPUS GATES
    # -------------------------------------------------------------------------
    locations.append((
        'gate_1', 'Gate 1', 'Gate', 'Campus Perimeter', None, None,
        'West entrance gate of Vivekananda Global University campus.',
        'Security checkpoint, Vehicle entry, Visitor registry',
        200.0, 750.0, 1, 1, 0, '/static/images/gate.jpg',
        json.dumps({'type': 'entrance', 'landmark': 'West Ring Road'})
    ))

    locations.append((
        'gate_2', 'Gate 2', 'Gate', 'Campus Perimeter', None, None,
        'East entrance gate connecting to hostels and sports grounds.',
        'Security post, Pedestrian walkway, Two-wheeler parking',
        800.0, 750.0, 1, 1, 0, '/static/images/gate.jpg',
        json.dumps({'type': 'entrance', 'landmark': 'East Access Road'})
    ))

    locations.append((
        'gate_3', 'Main Gate 3', 'Gate', 'Campus Perimeter', None, None,
        'Main ceremonial entrance of Vivekananda Global University (VGU), Jaipur.',
        'Main security pavilion, Reception, Bus drop-off, Welcome signage',
        500.0, 750.0, 1, 1, 0, '/static/images/main_gate.jpg',
        json.dumps({'type': 'main_entrance', 'is_main': True, 'landmark': 'Campus Boulevard'})
    ))

    # Junction nodes for navigation pathing
    locations.append(('junction_main', 'Central Quad Junction', 'Junction', 'Campus Outdoors', None, None,
                     'Intersection connecting Main Boulevard, Admin Block, and Academic areas.', '',
                     500.0, 600.0, 0, 0, 0, None, json.dumps({'type': 'path_node'})))
    
    locations.append(('junction_west', 'West Boulevard Junction', 'Junction', 'Campus Outdoors', None, None,
                     'West pathway connecting Gate 1, Academic Block, and Girls Hostels.', '',
                     280.0, 600.0, 0, 0, 0, None, json.dumps({'type': 'path_node'})))

    locations.append(('junction_east', 'East Boulevard Junction', 'Junction', 'Campus Outdoors', None, None,
                     'East pathway connecting Gate 2, Tech Block, and Boys Hostels.', '',
                     720.0, 600.0, 0, 0, 0, None, json.dumps({'type': 'path_node'})))

    locations.append(('junction_north', 'North Quad Junction', 'Junction', 'Campus Outdoors', None, None,
                     'North intersection between Academic Block, Central Library, and Tech Block.', '',
                     500.0, 360.0, 0, 0, 0, None, json.dumps({'type': 'path_node'})))

    # -------------------------------------------------------------------------
    # 2. THREE MAIN CAMPUS BLOCKS (EXACTLY THREE)
    # -------------------------------------------------------------------------
    locations.append((
        'admin_block', 'Admin Block', 'Block', 'Admin Block', 'Ground Floor', None,
        'Administrative Headquarters of VGU housing Admissions, Registrar, Accounts, Examination, Dean Offices, and 4 floor corridors.',
        'Elevator, Helpdesk, Waiting Lounge, Washrooms, Drinking Water, Wi-Fi',
        500.0, 490.0, 1, 1, 1, '/static/images/admin_block.jpg',
        json.dumps({'total_floors': 4, 'total_rooms': 32, 'block_type': 'administrative'})
    ))

    locations.append((
        'academic_block', 'Academic Block', 'Block', 'Academic Block', 'Ground Floor', None,
        'Main Academic Block hosting Engineering, Basic & Applied Sciences, Classrooms, Seminar Hall, and Labs.',
        'Lecture Theatres, Audio-Visual Rooms, Smart Classrooms, Faculty Lounges, Elevators',
        280.0, 380.0, 1, 1, 1, '/static/images/academic_block.jpg',
        json.dumps({'total_floors': 3, 'block_type': 'academic'})
    ))

    locations.append((
        'tech_block', 'Tech Block', 'Block', 'Tech Block', 'Ground Floor', None,
        'State-of-the-art Technology Block dedicated to Computer Science, AI, Robotics, Software Labs, and Tech Library.',
        'High-Performance Computing Labs, Robotics Hub, Project Studios, High-Speed Fiber Internet',
        720.0, 380.0, 1, 1, 1, '/static/images/tech_block.jpg',
        json.dumps({'total_floors': 3, 'block_type': 'technology'})
    ))

    # -------------------------------------------------------------------------
    # 3. SEPARATE FACILITIES NEAR ACADEMIC BLOCK
    # -------------------------------------------------------------------------
    locations.append((
        'central_library', 'Central Library', 'Library', 'Near Academic Block', 'Ground Floor', None,
        'Comprehensive University Central Library with over 50,000 books, digital research journals, and quiet study spaces (SAMPLE CAMPUS MAP DATA).',
        'Digital Reading Room, E-Resource Center, Journal Section, Discussion Cubicles, Wi-Fi',
        350.0, 270.0, 1, 1, 0, '/static/images/library.jpg',
        json.dumps({'near': 'academic_block', 'sample_data': True})
    ))

    locations.append((
        'food_court', 'Food Court', 'Food Court', 'Near Academic Block', 'Ground Floor', None,
        'Multi-cuisine University Food Court and Cafeteria serving hygienic meals, snacks, and beverages (SAMPLE CAMPUS MAP DATA).',
        'Seating for 300+, Juice Counter, Coffee Bar, Vegetarian & Non-vegetarian Stalls',
        200.0, 480.0, 1, 1, 0, '/static/images/food_court.jpg',
        json.dumps({'near': 'academic_block', 'sample_data': True})
    ))

    # -------------------------------------------------------------------------
    # 4. TECH BLOCK SPECIFIC FACILITIES
    # -------------------------------------------------------------------------
    locations.append((
        'tech_block_library', 'Tech Block Library', 'Library', 'Tech Block', 'First Floor', None,
        'Specialized Technology & Engineering Reference Library featuring coding handbooks, IEEE proceedings, and computing archives.',
        'E-Library terminals, Open-source dev workstations, Technical manuals',
        770.0, 340.0, 1, 1, 0, '/static/images/tech_library.jpg',
        json.dumps({'in_block': 'tech_block', 'is_separate_from_central': True})
    ))

    locations.append((
        'tech_block_seminar_hall', 'Tech Block Seminar Hall', 'Seminar Hall', 'Tech Block', 'Ground Floor', None,
        'Modern 200-seater air-conditioned tech symposium hall with 4K projection and surround sound.',
        'Dual 4K Projectors, Conference Podiums, Stage Lighting, Acoustic Panels',
        740.0, 410.0, 1, 1, 0, None,
        json.dumps({'in_block': 'tech_block', 'capacity': 200})
    ))

    locations.append((
        'tech_block_staff_room', 'Tech Block Staff Room', 'Staff Room', 'Tech Block', 'Second Floor', None,
        'Faculty office and consultation space for Department of Computer Science and Information Technology.',
        'Faculty cubicles, Meeting table, Department notice board',
        700.0, 350.0, 1, 1, 0, None,
        json.dumps({'in_block': 'tech_block'})
    ))

    locations.append((
        'tech_block_ai_lab', 'AI & Robotics Laboratory', 'Laboratory', 'Tech Block', 'Ground Floor', None,
        'Cutting-edge Artificial Intelligence, Machine Learning, and Robotics Research Lab.',
        'GPU Workstations, Robot Kits, Sensor Benches, 3D Printer',
        750.0, 430.0, 1, 1, 0, None,
        json.dumps({'in_block': 'tech_block', 'dept': 'Computer Science'})
    ))

    locations.append((
        'tech_block_cloud_lab', 'Cloud & IoT Laboratory', 'Laboratory', 'Tech Block', 'First Floor', None,
        'Specialized laboratory for cloud infrastructure, embedded systems, and IoT prototyping.',
        'Server racks, IoT development boards, Oscilloscopes, High-speed LAN',
        690.0, 410.0, 1, 1, 0, None,
        json.dumps({'in_block': 'tech_block', 'dept': 'Computer Science'})
    ))

    locations.append((
        'tech_dept_cse', 'Department of Computer Science & Engineering', 'Department', 'Tech Block', 'First Floor', None,
        'Department office for B.Tech & M.Tech Computer Science and Engineering programmes.',
        'HOD Office, Department Secretariat, Counseling Desk',
        710.0, 390.0, 1, 1, 0, None,
        json.dumps({'in_block': 'tech_block'})
    ))

    locations.append((
        'tech_dept_ai_ds', 'Department of AI & Data Science', 'Department', 'Tech Block', 'Second Floor', None,
        'Academic department specializing in Artificial Intelligence, Big Data, and Analytics.',
        'Program Director Office, Faculty Cabins, Project Display Gallery',
        730.0, 370.0, 1, 1, 0, None,
        json.dumps({'in_block': 'tech_block'})
    ))

    locations.append((
        'tech_class_tb101', 'Tech Classroom TB-101', 'Classroom', 'Tech Block', 'First Floor', 'TB-101',
        'Smart interactive lecture hall with tiered seating and digital writing board.',
        'Smartboard, Podium mic, Central air-conditioning',
        680.0, 360.0, 1, 0, 0, None,
        json.dumps({'in_block': 'tech_block', 'capacity': 70})
    ))

    # -------------------------------------------------------------------------
    # 5. ACADEMIC BLOCK SPECIFIC FACILITIES
    # -------------------------------------------------------------------------
    locations.append((
        'acad_dept_eng', 'Department of Engineering & Technology', 'Department', 'Academic Block', 'Ground Floor', None,
        'Dean & Head office overseeing core Civil, Mechanical, and Electrical Engineering streams.',
        'Dean Office, Student Affairs Desk, Meeting Room',
        250.0, 360.0, 1, 1, 0, None,
        json.dumps({'in_block': 'academic_block'})
    ))

    locations.append((
        'acad_dept_sciences', 'Department of Basic & Applied Sciences', 'Department', 'Academic Block', 'First Floor', None,
        'Academic department for Physics, Chemistry, Mathematics, and Environmental Sciences.',
        'HOD Office, Research Scholar Cabin, Science Notice Wall',
        290.0, 350.0, 1, 1, 0, None,
        json.dumps({'in_block': 'academic_block'})
    ))

    locations.append((
        'acad_seminar_hall', 'Academic Block Seminar Hall', 'Seminar Hall', 'Academic Block', 'Ground Floor', None,
        'Grand multi-purpose auditorium for academic guest lectures, conferences, and student orientations.',
        'Acoustic sound system, Stage, Green room, Tiered seating for 250',
        260.0, 420.0, 1, 1, 0, None,
        json.dumps({'in_block': 'academic_block', 'capacity': 250})
    ))

    locations.append((
        'acad_staff_room', 'Academic Block Staff Room', 'Staff Room', 'Academic Block', 'First Floor', None,
        'Central faculty staff room for Engineering and Sciences faculty members.',
        'Private workstations, Pantry, Meeting area',
        310.0, 390.0, 1, 1, 0, None,
        json.dumps({'in_block': 'academic_block'})
    ))

    locations.append((
        'acad_physics_lab', 'Engineering Physics Laboratory', 'Laboratory', 'Academic Block', 'Ground Floor', None,
        'Experimental physics lab equipped with optics tables, lasers, spectrometers, and dark room.',
        'Optical benches, Spectrometers, Laser kits, Digital multimeters',
        240.0, 400.0, 1, 1, 0, None,
        json.dumps({'in_block': 'academic_block'})
    ))

    locations.append((
        'acad_chemistry_lab', 'Applied Chemistry Laboratory', 'Laboratory', 'Academic Block', 'Ground Floor', None,
        'State-of-the-art chemical laboratory for analytical titration, synthesis, and materials testing.',
        'Fume hoods, Analytical balances, Eye-wash station, Safety shower',
        300.0, 410.0, 1, 1, 0, None,
        json.dumps({'in_block': 'academic_block'})
    ))

    locations.append((
        'acad_class_ac101', 'Academic Classroom AC-101', 'Classroom', 'Academic Block', 'First Floor', 'AC-101',
        'Main academic lecture hall equipped with AV projection system.',
        'Digital projector, Audio amplifier, Whiteboard',
        270.0, 370.0, 1, 0, 0, None,
        json.dumps({'in_block': 'academic_block', 'capacity': 80})
    ))

    # -------------------------------------------------------------------------
    # 6. ALL SIX HOSTELS (EXACT NAMES AND SPELLING)
    # -------------------------------------------------------------------------
    # Girls Hostels
    locations.append((
        'hostel_gargie_1', 'Gargie 1 Hostel', 'Hostel', 'Girls Hostel Campus', 'Ground Floor', None,
        'Girls Residence Hostel 1 featuring furnished rooms, 24x7 security, and dedicated warden office.',
        'Warden Office, Mess Hall, Wi-Fi, Solar Water Heating, Badminton Court',
        170.0, 170.0, 1, 1, 0, '/static/images/hostel.jpg',
        json.dumps({'hostel_type': 'Girls', 'gender': 'Female', 'capacity': 250})
    ))

    locations.append((
        'hostel_gargie_2', 'Gargie 2 Hostel', 'Hostel', 'Girls Hostel Campus', 'Ground Floor', None,
        'Girls Residence Hostel 2 with modern attached washroom rooms and study halls.',
        'Common TV Room, Gym, Wi-Fi, Indoor Games Lounge, Round-the-clock CCTV',
        240.0, 140.0, 1, 1, 0, '/static/images/hostel.jpg',
        json.dumps({'hostel_type': 'Girls', 'gender': 'Female', 'capacity': 300})
    ))

    locations.append((
        'hostel_soni_devi', 'Soni Devi Hostel', 'Hostel', 'Girls Hostel Campus', 'Ground Floor', None,
        'Soni Devi Girls Residence Hostel providing peaceful accommodation for senior students and scholars.',
        'Reading Room, Dining Hall, Laundry Facility, Garden Courtyard',
        120.0, 240.0, 1, 1, 0, '/static/images/hostel.jpg',
        json.dumps({'hostel_type': 'Girls', 'gender': 'Female', 'capacity': 200})
    ))

    # Boys Hostels
    locations.append((
        'hostel_singar_1', 'Singar 1 Hostel', 'Hostel', 'Boys Hostel Campus', 'Ground Floor', None,
        'Boys Residence Singar 1 Hostel with spacious multi-occupancy rooms and sports recreation.',
        'Dining Hall, Table Tennis Room, Basketball Half-Court, Wi-Fi, Night Warden Post',
        780.0, 170.0, 1, 1, 0, '/static/images/hostel.jpg',
        json.dumps({'hostel_type': 'Boys', 'gender': 'Male', 'capacity': 350})
    ))

    locations.append((
        'hostel_singar_2', 'Singar 2 Hostel', 'Hostel', 'Boys Hostel Campus', 'Ground Floor', None,
        'Boys Residence Singar 2 Hostel featuring contemporary amenities and air-cooled living quarters.',
        'Study Lounge, Gymnasium, 24-hr Water Purifier, Outdoor Volleyball Court',
        860.0, 140.0, 1, 1, 0, '/static/images/hostel.jpg',
        json.dumps({'hostel_type': 'Boys', 'gender': 'Male', 'capacity': 350})
    ))

    locations.append((
        'hostel_narayna', 'Narayna Hostel', 'Hostel', 'Boys Hostel Campus', 'Ground Floor', None,
        'Narayna Boys Residence Hostel offering quiet study-friendly environment for research scholars and students.',
        'Cafeteria, Medical Room, Generator Backup, High-Speed Wi-Fi',
        860.0, 240.0, 1, 1, 0, '/static/images/hostel.jpg',
        json.dumps({'hostel_type': 'Boys', 'gender': 'Male', 'capacity': 280})
    ))

    # Hostel Junction nodes
    locations.append(('junction_girls_hostel', 'Girls Hostel Plaza', 'Junction', 'Girls Hostel Zone', None, None,
                     'Plaza connecting Gargie 1, Gargie 2, and Soni Devi Hostels.', '',
                     180.0, 220.0, 0, 0, 0, None, json.dumps({'type': 'path_node'})))

    locations.append(('junction_boys_hostel', 'Boys Hostel Plaza', 'Junction', 'Boys Hostel Zone', None, None,
                     'Plaza connecting Singar 1, Singar 2, and Narayna Hostels.', '',
                     820.0, 220.0, 0, 0, 0, None, json.dumps({'type': 'path_node'})))

    # -------------------------------------------------------------------------
    # 7. ADMIN BLOCK FLOORS & ROOMS (EXACTLY 4 FLOORS, 8 ROOMS PER FLOOR = 32)
    # -------------------------------------------------------------------------
    # Floor corridor navigation nodes inside Admin Block
    locations.append(('admin_fl_ground', 'Admin Block - Ground Floor Corridor', 'Corridor', 'Admin Block', 'Ground Floor', None,
                     'Main entrance foyer of Admin Block connecting to Rooms 001–008, Admissions and Registrar.',
                     'Reception desk, Visitor Waiting area, Water Dispenser',
                     490.0, 500.0, 1, 0, 0, None, json.dumps({'floor_level': 0})))

    locations.append(('admin_fl_1', 'Admin Block - First Floor Corridor', 'Corridor', 'Admin Block', 'First Floor', None,
                     'First floor corridor connecting Rooms 101–108 and Academic Examination Division.',
                     'Display boards, Seating, Elevator access',
                     490.0, 480.0, 1, 0, 0, None, json.dumps({'floor_level': 1})))

    locations.append(('admin_fl_2', 'Admin Block - Second Floor Corridor', 'Corridor', 'Admin Block', 'Second Floor', None,
                     'Second floor corridor connecting Rooms 201–208, Computer Laboratories, and Staff Room.',
                     'Elevator, Restrooms, Notice Board',
                     490.0, 460.0, 1, 0, 0, None, json.dumps({'floor_level': 2})))

    locations.append(('admin_fl_3', 'Admin Block - Third Floor Corridor', 'Corridor', 'Admin Block', 'Third Floor', None,
                     'Third floor corridor connecting Rooms 301–308, Seminar Hall, and Dean Conference Suite.',
                     'Elevator, Executive Lounge, Restrooms',
                     490.0, 440.0, 1, 0, 0, None, json.dumps({'floor_level': 3})))

    # Admin Block Special Facilities:
    # Second Floor: Computer laboratories, Other laboratories, Staff Room
    locations.append((
        'admin_lab_comp', 'Admin Block Computer Laboratory', 'Laboratory', 'Admin Block', 'Second Floor', 'Lab-2A',
        'Central administrative computing and online testing laboratory with 60 high-performance workstations.',
        'High-speed LAN, UPS Backup, Laser printers, Online testing software',
        520.0, 460.0, 1, 1, 0, None,
        json.dumps({'in_block': 'admin_block', 'floor': 'Second Floor', 'sample_data': True})
    ))

    locations.append((
        'admin_lab_multimedia', 'Admin Digital Media & Language Lab', 'Laboratory', 'Admin Block', 'Second Floor', 'Lab-2B',
        'Language enhancement and digital communication lab for student soft-skills development.',
        'Headsets, Audio recording booths, Interactive software',
        530.0, 460.0, 1, 1, 0, None,
        json.dumps({'in_block': 'admin_block', 'floor': 'Second Floor', 'sample_data': True})
    ))

    locations.append((
        'admin_staff_room', 'Admin Block Staff Room', 'Staff Room', 'Admin Block', 'Second Floor', 'SR-201',
        'Staff Room on Second Floor for administrative officers, examiners, and academic coordinators.',
        'Workstations, Conference desk, Pantry, Secure filing cabinets',
        540.0, 460.0, 1, 1, 0, None,
        json.dumps({'in_block': 'admin_block', 'floor': 'Second Floor', 'sample_data': True})
    ))

    # Seminar Hall in Admin Block
    locations.append((
        'admin_seminar_hall', 'Admin Block Seminar Hall', 'Seminar Hall', 'Admin Block', 'Third Floor', 'SH-301',
        'Executive 150-capacity air-conditioned seminar hall for university governing council meetings and symposia.',
        'Tiered seating, Audio console, Video conference codec, Stage podium',
        530.0, 440.0, 1, 1, 0, None,
        json.dumps({'in_block': 'admin_block', 'floor': 'Third Floor', 'sample_data': True})
    ))

    # Define all 32 rooms with exact numbers specified:
    # Ground Floor: 001 - 008
    ground_rooms = [
        ('001', 'Admissions Office (Room 001)', 'Admission queries, document verification, campus prospectuses'),
        ('002', 'Accounts & Fee Section (Room 002)', 'Tuition fee payments, scholarships, financial clearances'),
        ('003', 'Registrar Office (Room 003)', 'Official transcripts, degree attestations, student enrollment records'),
        ('004', 'Student Welfare Center (Room 004)', 'Student council helpdesk, ID card distribution, bus passes'),
        ('005', 'Visitor Lounge & Reception (Room 005)', 'Guest welcome lounge and VIP reception desk'),
        ('006', 'Security Administration (Room 006)', 'Campus security control, parking permits, lost & found desk'),
        ('007', 'Medical Dispensary (Room 007)', 'Emergency first-aid, resident doctor, student health clinic'),
        ('008', 'Estate & Facilities Office (Room 008)', 'Campus maintenance, facility bookings, hostel coordination')
    ]
    for idx, (num, title, desc) in enumerate(ground_rooms):
        rx = 450.0 + (idx % 4) * 25.0
        ry = 505.0 + (idx // 4) * 15.0
        locations.append((
            f'admin_room_{num}', f'Admin Block Room {num}', 'Room', 'Admin Block', 'Ground Floor', num,
            f'{title}. Located on the Ground Floor of Admin Block (SAMPLE CAMPUS MAP DATA). {desc}.',
            'Air Conditioning, Wi-Fi, Help Desk, Waiting Chairs',
            rx, ry, 1, 1 if num in ['001', '002', '003'] else 0, 0, None,
            json.dumps({'floor': 'Ground Floor', 'room_num': num, 'in_block': 'admin_block'})
        ))

    # First Floor: 101 - 108
    first_rooms = [
        ('101', 'Dean Academics Office (Room 101)', 'Academic planning, syllabus curriculum revision, credit transfer'),
        ('102', 'Examination Cell (Room 102)', 'Exam hall tickets, question paper archival, result declaration'),
        ('103', 'Controller of Examinations (Room 103)', 'Confidential assessment records, university examinations'),
        ('104', 'Human Resources Division (Room 104)', 'Faculty recruitment, staff grievance desk, payroll management'),
        ('105', 'Training & Placement Cell (Room 105)', 'Campus recruitment, internship drives, company interview suites'),
        ('106', 'Corporate Relations Cell (Room 106)', 'Industry MOUs, corporate guest sessions, student mentorships'),
        ('107', 'Research & Development Cell (Room 107)', 'Ph.D. research desk, patent filing, funded research projects'),
        ('108', 'International Affairs Office (Room 108)', 'Foreign student admissions, student exchange programs, VISA support')
    ]
    for idx, (num, title, desc) in enumerate(first_rooms):
        rx = 450.0 + (idx % 4) * 25.0
        ry = 485.0 + (idx // 4) * 15.0
        locations.append((
            f'admin_room_{num}', f'Admin Block Room {num}', 'Room', 'Admin Block', 'First Floor', num,
            f'{title}. Located on the First Floor of Admin Block (SAMPLE CAMPUS MAP DATA). {desc}.',
            'Air Conditioning, Wi-Fi, Interview Cabins, Waiting Lobby',
            rx, ry, 1, 1 if num in ['101', '102', '105'] else 0, 0, None,
            json.dumps({'floor': 'First Floor', 'room_num': num, 'in_block': 'admin_block'})
        ))

    # Second Floor: 201 - 208
    second_rooms = [
        ('201', 'Faculty Consultation Suite (Room 201)', 'Academic guidance, student mentoring, internal assessment review'),
        ('202', 'Senior Coordinator Office (Room 202)', 'Time table scheduling, classroom allocation, LMS admin'),
        ('203', 'Departmental Archive (Room 203)', 'Historical records, accreditation documentation (NAAC/NBA)'),
        ('204', 'IQAC Cell (Room 204)', 'Internal Quality Assurance Cell monitoring institutional excellence'),
        ('205', 'Alumni Association Center (Room 205)', 'VGU Alumni relations, network events, endowment funds'),
        ('206', 'ERP & Software Systems (Room 206)', 'Campus ERP management, student portal tech support'),
        ('207', 'Publication & Media Cell (Room 207)', 'University magazine, public relations, press releases'),
        ('208', 'Faculty Conference Room (Room 208)', 'Academic committee meetings, syllabus review workshops')
    ]
    for idx, (num, title, desc) in enumerate(second_rooms):
        rx = 450.0 + (idx % 4) * 25.0
        ry = 465.0 + (idx // 4) * 15.0
        locations.append((
            f'admin_room_{num}', f'Admin Block Room {num}', 'Room', 'Admin Block', 'Second Floor', num,
            f'{title}. Located on the Second Floor of Admin Block (SAMPLE CAMPUS MAP DATA). {desc}.',
            'Air Conditioning, Wi-Fi, Video Conferencing, High-Speed Internet',
            rx, ry, 1, 1 if num in ['201', '206'] else 0, 0, None,
            json.dumps({'floor': 'Second Floor', 'room_num': num, 'in_block': 'admin_block'})
        ))

    # Third Floor: 301 - 308
    third_rooms = [
        ('301', 'Vice Chancellor Secretariat (Room 301)', 'Office of the Vice Chancellor, executive secretarial suites'),
        ('302', 'Pro-Vice Chancellor Chamber (Room 302)', 'Academic governance, faculty affairs, strategic projects'),
        ('303', 'Board of Management Room (Room 303)', 'Executive round-table for University Governing Council meetings'),
        ('304', 'Legal & Compliance Bureau (Room 304)', 'Statutory regulatory filings, university legal council'),
        ('305', 'President Office (Room 305)', 'University Presidency and Trustee executive office'),
        ('306', 'Conference Room A (Room 306)', 'High-level committee meetings, video-conferencing facility'),
        ('307', 'Conference Room B (Room 307)', 'Academic council syndicate meetings, press conferences'),
        ('308', 'VIP Guest Suite (Room 308)', 'Reception room for visiting dignitaries and accreditation teams')
    ]
    for idx, (num, title, desc) in enumerate(third_rooms):
        rx = 450.0 + (idx % 4) * 25.0
        ry = 445.0 + (idx // 4) * 15.0
        locations.append((
            f'admin_room_{num}', f'Admin Block Room {num}', 'Room', 'Admin Block', 'Third Floor', num,
            f'{title}. Located on the Third Floor of Admin Block (SAMPLE CAMPUS MAP DATA). {desc}.',
            'Central Air Conditioning, Fiber Wi-Fi, Executive Audio System, Private Lounge',
            rx, ry, 1, 1 if num in ['301', '303'] else 0, 0, None,
            json.dumps({'floor': 'Third Floor', 'room_num': num, 'in_block': 'admin_block'})
        ))

    # Insert all locations into database
    cursor.executemany('''
    INSERT INTO locations (
        id, name, category, block, floor, room_number,
        description, facilities, x, y, is_searchable, is_popular, is_main_block, image_url, metadata
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', locations)

    # -------------------------------------------------------------------------
    # 8. BUILD FULLY CONNECTED NAVIGATION GRAPH (EDGES)
    # -------------------------------------------------------------------------
    # Helper to add bi-directional edge
    def add_edge(src, tgt, weight, en, hi, hinglish):
        edges.append((src, tgt, weight, en, hi, hinglish))
        # Opposite direction hint
        edges.append((tgt, src, weight,
                      f"Head back from {tgt.replace('_', ' ').title()} towards {src.replace('_', ' ').title()}.",
                      f"{tgt.replace('_', ' ').title()} से वापस {src.replace('_', ' ').title()} की ओर बढ़ें।",
                      f"{tgt.replace('_', ' ').title()} se wapas {src.replace('_', ' ').title()} ki taraf aage badhein."))

    # Gates to Road Junctions
    add_edge('gate_3', 'junction_main', 80.0,
             'Walk straight north along the Main Campus Boulevard towards the Central Quad.',
             'मेन कैंपस बुलेवार्ड से सीधे उत्तर की ओर सेंट्रल क्वाड की दिशा में आगे बढ़ें।',
             'Main Campus Boulevard se seedhe north ki taraf Central Quad ki or aage badhein.')

    add_edge('gate_1', 'junction_west', 70.0,
             'Proceed straight through Gate 1 along the West Ring walkway.',
             'गेट 1 से सीधे वेस्ट रिंग वॉकवे के रास्ते आगे बढ़ें।',
             'Gate 1 se seedhe West Ring walkway ke saath aage badhiye.')

    add_edge('gate_2', 'junction_east', 75.0,
             'Enter through Gate 2 and walk west towards the East Boulevard junction.',
             'गेट 2 से प्रवेश करें और ईस्ट बुलेवार्ड जंक्शन की ओर पश्चिम की ओर बढ़ें।',
             'Gate 2 se enter karke East Boulevard junction ki or west side chaliye.')

    # Cross-campus perimeter boulevard connections
    add_edge('junction_west', 'junction_main', 110.0,
             'Follow the southern pathway towards the Central Quad.',
             'साउदर्न पाथवे से सेंट्रल क्वाड की ओर बढ़ें।',
             'Southern pathway follow karke Central Quad ki taraf aage badhein.')

    add_edge('junction_main', 'junction_east', 110.0,
             'Walk along the main road towards the East Boulevard.',
             'मुख्य मार्ग से ईस्ट बुलेवार्ड की दिशा में आगे बढ़ें।',
             'Main road se East Boulevard ki taraf chaliye.')

    # Junction Main to Admin Block Entrance
    add_edge('junction_main', 'admin_block', 60.0,
             'Proceed directly to the grand portico of the Admin Block.',
             'एडमिन ब्लॉक के मुख्य प्रवेश द्वार की ओर सीधे आगे बढ़ें।',
             'Admin Block ke main entry portico ki taraf seedhe aage badhiye.')

    # Junctions to Academic & Tech Blocks
    add_edge('junction_west', 'academic_block', 90.0,
             'Walk northwards towards the Academic Block main reception.',
             'एकेडेमिक ब्लॉक के मुख्य रिसेप्शन की ओर उत्तर दिशा में बढ़ें।',
             'Academic Block main reception ki taraf north side aage badhiye.')

    add_edge('junction_west', 'food_court', 60.0,
             'Turn slightly left towards the University Food Court.',
             'यूनिवर्सिटी फूड कोर्ट की ओर थोड़ा बाएँ मुड़ें।',
             'University Food Court ki taraf thoda left turn lijiye.')

    add_edge('academic_block', 'food_court', 70.0,
             'Walk south from Academic Block towards the Food Court plaza.',
             'एकेडेमिक ब्लॉक से दक्षिण की ओर फूड कोर्ट प्लाजा की दिशा में बढ़ें।',
             'Academic Block se south side Food Court plaza ki taraf chaliye.')

    add_edge('academic_block', 'central_library', 65.0,
             'Walk north from Academic Block towards the Central Library entrance.',
             'एकेडेमिक ब्लॉक से उत्तर की ओर सेंट्रल लाइब्रेरी के प्रवेश द्वार की ओर बढ़ें।',
             'Academic Block se north ki taraf Central Library entrance ki or aage badhein.')

    add_edge('junction_east', 'tech_block', 90.0,
             'Walk north towards the main glass entrance of Tech Block.',
             'टेक ब्लॉक के मुख्य ग्लास एंट्रेंस की ओर उत्तर दिशा में आगे बढ़ें।',
             'Tech Block ke main glass entrance ki taraf north direction mein aage badhein.')

    # North Quad interconnecting Academic Block, Central Library, Admin Block, and Tech Block
    add_edge('academic_block', 'junction_north', 100.0,
             'Follow the central academic promenade towards the North Quad.',
             'सेंट्रल एकेडेमिक प्रोमेनेड से नॉर्थ क्वाड की ओर चलें।',
             'Central academic promenade se North Quad ki taraf aage badhiye.')

    add_edge('central_library', 'junction_north', 80.0,
             'Exit Central Library and proceed to the North Quad intersection.',
             'सेंट्रल लाइब्रेरी से बाहर आकर नॉर्थ क्वाड चौराहे की ओर बढ़ें।',
             'Central Library se bahar aakar North Quad intersection ki or aage badhein.')

    add_edge('admin_block', 'junction_north', 95.0,
             'Walk from the north rear of Admin Block across the landscaped lawn to North Quad.',
             'एडमिन ब्लॉक के उत्तर भाग से लॉन पार करते हुए नॉर्थ क्वाड की ओर बढ़ें।',
             'Admin Block ke north lawn se hokar North Quad ki or aage badhein.')

    add_edge('junction_north', 'tech_block', 100.0,
             'Head east from North Quad towards Tech Block.',
             'नॉर्थ क्वाड से पूर्व की ओर टेक ब्लॉक की दिशा में चलें।',
             'North Quad se east ki taraf Tech Block ki or aage badhein.')

    # Tech Block internal facilities
    add_edge('tech_block', 'tech_block_library', 35.0,
             'Take the stairs/lift to First Floor for Tech Block Library.',
             'सीढ़ियों या लिफ्ट से पहली मंजिल पर टेक ब्लॉक लाइब्रेरी की ओर जाएँ।',
             'Stairs ya lift se First Floor par Tech Block Library ki taraf jaayein.')

    add_edge('tech_block', 'tech_block_seminar_hall', 30.0,
             'Turn right down the main corridor to Tech Block Seminar Hall.',
             'टेक ब्लॉक सेमिनार हॉल के लिए मुख्य कॉरिडोर में दाएँ मुड़ें।',
             'Tech Block Seminar Hall ke liye main corridor mein right turn lijiye.')

    add_edge('tech_block', 'tech_block_staff_room', 45.0,
             'Proceed to the Second Floor faculty wing for Tech Block Staff Room.',
             'टेक ब्लॉक स्टाफ रूम के लिए दूसरी मंजिल की फैकल्टी विंग में जाएँ।',
             'Tech Block Staff Room ke liye Second Floor faculty wing ki taraf jaayein.')

    add_edge('tech_block', 'tech_block_ai_lab', 35.0,
             'Walk along the Ground Floor west wing to AI & Robotics Lab.',
             'भूतल की पश्चिमी विंग में AI व रोबोटिक्स लैब की ओर आगे बढ़ें।',
             'Ground Floor west wing mein AI aur Robotics Lab ki taraf aage badhein.')

    add_edge('tech_block', 'tech_block_cloud_lab', 40.0,
             'Proceed to First Floor corridor for Cloud & IoT Laboratory.',
             'क्लाउड और आईओटी लैब के लिए पहली मंजिल के गलियारे में जाएँ।',
             'Cloud aur IoT Lab ke liye First Floor corridor ki taraf jaayein.')

    add_edge('tech_block', 'tech_dept_cse', 35.0,
             'Head up to First Floor for Department of Computer Science & Engineering.',
             'पहली मंजिल पर कंप्यूटर साइंस विभाग के कार्यालय की ओर जाएँ।',
             'First Floor par Computer Science Department office ki taraf jaayein.')

    add_edge('tech_block', 'tech_dept_ai_ds', 45.0,
             'Head up to Second Floor for Department of AI & Data Science.',
             'दूसरी मंजिल पर एआई और डेटा साइंस विभाग की ओर जाएँ।',
             'Second Floor par AI aur Data Science Department ki taraf jaayein.')

    add_edge('tech_block', 'tech_class_tb101', 30.0,
             'Walk into Classroom TB-101 in the First Floor tutorial wing.',
             'पहली मंजिल पर क्लासरूम TB-101 में प्रवेश करें।',
             'First Floor tutorial wing mein Classroom TB-101 ki taraf jaayein.')

    # Academic Block internal facilities
    add_edge('academic_block', 'acad_dept_eng', 25.0,
             'Walk straight into Department of Engineering on the Ground Floor.',
             'भूतल पर इंजीनियरिंग विभाग के मुख्य कार्यालय में प्रवेश करें।',
             'Ground Floor par Department of Engineering office mein enter karein.')

    add_edge('academic_block', 'acad_dept_sciences', 35.0,
             'Take the stairs to First Floor for Basic & Applied Sciences Department.',
             'पहली मंजिल पर बेसिक एंड एप्लाइड साइंसेज विभाग की ओर सीढ़ियाँ चढ़ें।',
             'First Floor par Basic & Applied Sciences Department ke liye stairs lijiye.')

    add_edge('academic_block', 'acad_seminar_hall', 30.0,
             'Turn left towards Academic Block Seminar Hall.',
             'एकेडेमिक ब्लॉक सेमिनार हॉल के लिए बाएँ मुड़ें।',
             'Academic Block Seminar Hall ke liye left turn lijiye.')

    add_edge('academic_block', 'acad_staff_room', 35.0,
             'Proceed to First Floor staff lounge for Academic Staff Room.',
             'पहली मंजिल पर एकेडेमिक स्टाफ रूम की ओर बढ़ें।',
             'First Floor staff lounge mein Academic Staff Room ki taraf chaliye.')

    add_edge('academic_block', 'acad_physics_lab', 30.0,
             'Walk towards the west wing for Engineering Physics Laboratory.',
             'इंजीनियरिंग फिजिक्स लैब के लिए पश्चिमी विंग की ओर बढ़ें।',
             'Engineering Physics Lab ke liye west wing ki taraf aage badhein.')

    add_edge('academic_block', 'acad_chemistry_lab', 30.0,
             'Walk towards the east wing for Applied Chemistry Laboratory.',
             'अप्लाइड केमिस्ट्री लैब के लिए पूर्वी विंग की ओर बढ़ें।',
             'Applied Chemistry Lab ke liye east wing ki taraf aage badhein.')

    add_edge('academic_block', 'acad_class_ac101', 30.0,
             'Proceed to First Floor classroom AC-101.',
             'पहली मंजिल पर क्लासरूम AC-101 की ओर बढ़ें।',
             'First Floor par classroom AC-101 ki taraf aage badhein.')

    # Hostels connections
    # Girls Hostels to North-West Area
    add_edge('junction_west', 'junction_girls_hostel', 150.0,
             'Follow the paved footpath north-west towards the Girls Hostel Complex.',
             'गर्ल्स हॉस्टल परिसर की ओर उत्तर-पश्चिम में बने फुटपाथ पर आगे बढ़ें।',
             'Girls Hostel Complex ki taraf north-west paved pathway par aage badhein.')

    add_edge('central_library', 'junction_girls_hostel', 120.0,
             'Walk north-west from Central Library along the hostel trail.',
             'सेंट्रल लाइब्रेरी से उत्तर-पश्चिम हॉस्टल ट्रेल पर चलें।',
             'Central Library se north-west hostel trail par aage badhiye.')

    add_edge('junction_girls_hostel', 'hostel_gargie_1', 40.0,
             'Arrive at Gargie 1 Girls Hostel on the left wing.',
             'बाईं विंग में गार्गी 1 गर्ल्स हॉस्टल पर पहुँचें।',
             'Left wing mein Gargie 1 Girls Hostel par pahunchiye.')

    add_edge('junction_girls_hostel', 'hostel_gargie_2', 45.0,
             'Arrive at Gargie 2 Girls Hostel ahead in the central garden court.',
             'सेंट्रल गार्डन कोर्ट में सामने गार्गी 2 गर्ल्स हॉस्टल की ओर बढ़ें।',
             'Central garden court mein aage Gargie 2 Girls Hostel ki taraf chaliye.')

    add_edge('junction_girls_hostel', 'hostel_soni_devi', 40.0,
             'Walk straight south-west into Soni Devi Girls Hostel.',
             'सीधे दक्षिण-पश्चिम की ओर सोनी देवी गर्ल्स हॉस्टल में प्रवेश करें।',
             'Seedhe south-west Soni Devi Girls Hostel mein enter karein.')

    # Boys Hostels to North-East Area
    add_edge('junction_east', 'junction_boys_hostel', 150.0,
             'Follow the eastern campus road north-east towards the Boys Hostel Complex.',
             'ईस्टर्न कैंपस रोड से उत्तर-पूर्व बॉयज हॉस्टल परिसर की ओर बढ़ें।',
             'Eastern campus road se north-east Boys Hostel Complex ki taraf aage badhein.')

    add_edge('tech_block', 'junction_boys_hostel', 120.0,
             'Walk north-east past Tech Block sports field to Boys Hostel Plaza.',
             'टेक ब्लॉक स्पोर्ट्स फील्ड पार करके उत्तर-पूर्व बॉयज हॉस्टल प्लाजा की ओर जाएँ।',
             'Tech Block sports field cross karke north-east Boys Hostel Plaza ki taraf jaayein.')

    add_edge('junction_boys_hostel', 'hostel_singar_1', 40.0,
             'Arrive at Singar 1 Boys Hostel on the western pavilion.',
             'वेस्टर्न पवेलियन में सिंगार 1 बॉयज हॉस्टल पर पहुँचें।',
             'Western pavilion mein Singar 1 Boys Hostel par pahunchiye.')

    add_edge('junction_boys_hostel', 'hostel_singar_2', 45.0,
             'Walk to Singar 2 Boys Hostel in the north-east residential block.',
             'उत्तर-पूर्वी आवासीय ब्लॉक में सिंगार 2 बॉयज हॉस्टल की ओर बढ़ें।',
             'North-east residential block mein Singar 2 Boys Hostel ki taraf chaliye.')

    add_edge('junction_boys_hostel', 'hostel_narayna', 40.0,
             'Arrive at Narayna Boys Hostel south wing.',
             'नारायणा बॉयज हॉस्टल की दक्षिणी विंग में प्रवेश करें।',
             'Narayna Boys Hostel ki south wing mein enter karein.')

    # -------------------------------------------------------------------------
    # 9. ADMIN BLOCK INTERNAL NAVIGATION (FLOORS & 32 ROOMS)
    # -------------------------------------------------------------------------
    # Entrance to Ground Floor corridor
    add_edge('admin_block', 'admin_fl_ground', 10.0,
             'Step through the main glass revolving doors into the Admin Ground Floor lobby.',
             'एडमिन ब्लॉक के मुख्य दरवाजों से भूतल लॉबी में प्रवेश करें।',
             'Admin Block ke main doors se Ground Floor lobby mein enter karein.')

    # Vertical circulation (Stairs / Elevators) between floors
    add_edge('admin_fl_ground', 'admin_fl_1', 20.0,
             'Take the main central staircase or passenger elevator to the First Floor.',
             'सेंट्रल सीढ़ियों या पैसेंजर लिफ्ट से पहली मंजिल पर जाएँ।',
             'Main central stairs ya elevator se First Floor par jaayein.')

    add_edge('admin_fl_1', 'admin_fl_2', 20.0,
             'Take the elevator or staircase up to the Second Floor.',
             'लिफ्ट या सीढ़ियों से दूसरी मंजिल की ओर ऊपर जाएँ।',
             'Elevator ya staircase se Second Floor ki taraf upar jaayein.')

    add_edge('admin_fl_2', 'admin_fl_3', 20.0,
             'Ascend via the elevator or stairs to the Third Floor executive level.',
             'लिफ्ट या सीढ़ियों से तीसरी मंजिल के एग्जीक्यूटिव लेवल पर जाएँ।',
             'Elevator ya stairs se Third Floor executive level par jaayein.')

    # Ground floor rooms 001 - 008 connected to admin_fl_ground
    for num, _, _ in ground_rooms:
        add_edge('admin_fl_ground', f'admin_room_{num}', 15.0,
                 f'Walk along the Ground Floor corridor to Room {num}.',
                 f'भूतल कॉरिडोर में रूम {num} की ओर बढ़ें।',
                 f'Ground Floor corridor mein Room {num} ki taraf aage badhein.')

    # First floor rooms 101 - 108 connected to admin_fl_1
    for num, _, _ in first_rooms:
        add_edge('admin_fl_1', f'admin_room_{num}', 15.0,
                 f'Walk along the First Floor hallway to Room {num}.',
                 f'पहली मंजिल के हॉलवे में रूम {num} की ओर बढ़ें।',
                 f'First Floor hallway mein Room {num} ki taraf aage badhein.')

    # Second floor rooms 201 - 208 and special facilities connected to admin_fl_2
    for num, _, _ in second_rooms:
        add_edge('admin_fl_2', f'admin_room_{num}', 15.0,
                 f'Walk along the Second Floor corridor to Room {num}.',
                 f'दूसरी मंजिल के गलियारे में रूम {num} की ओर बढ़ें।',
                 f'Second Floor corridor mein Room {num} ki taraf aage badhein.')

    add_edge('admin_fl_2', 'admin_lab_comp', 20.0,
             'Turn into Admin Block Computer Laboratory on the Second Floor.',
             'दूसरी मंजिल पर एडमिन ब्लॉक कंप्यूटर लैब में प्रवेश करें।',
             'Second Floor par Admin Block Computer Lab mein enter karein.')

    add_edge('admin_fl_2', 'admin_lab_multimedia', 20.0,
             'Proceed to Digital Media & Language Lab on the Second Floor.',
             'दूसरी मंजिल पर डिजिटल मीडिया और लैंग्वेज लैब की ओर बढ़ें।',
             'Second Floor par Digital Media aur Language Lab ki taraf jaayein.')

    add_edge('admin_fl_2', 'admin_staff_room', 20.0,
             'Enter Admin Block Staff Room on the Second Floor.',
             'दूसरी मंजिल पर एडमिन ब्लॉक स्टाफ रूम में प्रवेश करें।',
             'Second Floor par Admin Block Staff Room mein enter karein.')

    # Third floor rooms 301 - 308 and Seminar Hall connected to admin_fl_3
    for num, _, _ in third_rooms:
        add_edge('admin_fl_3', f'admin_room_{num}', 15.0,
                 f'Walk along the Third Floor executive wing to Room {num}.',
                 f'तीसरी मंजिल की एग्जीक्यूटिव विंग में रूम {num} की ओर बढ़ें।',
                 f'Third Floor executive wing mein Room {num} ki taraf aage badhein.')

    add_edge('admin_fl_3', 'admin_seminar_hall', 25.0,
             'Enter Admin Block Seminar Hall on the Third Floor.',
             'तीसरी मंजिल पर एडमिन ब्लॉक सेमिनार हॉल में प्रवेश करें।',
             'Third Floor par Admin Block Seminar Hall mein enter karein.')

    # Insert edges into database
    cursor.executemany('''
    INSERT INTO edges (
        source_id, target_id, weight,
        direction_hint_en, direction_hint_hi, direction_hint_hinglish
    ) VALUES (?, ?, ?, ?, ?, ?)
    ''', edges)


# -----------------------------------------------------------------------------
# Database Access Functions
# -----------------------------------------------------------------------------
def get_all_locations(include_junctions=False):
    """Retrieve all locations."""
    conn = get_db()
    cursor = conn.cursor()
    if include_junctions:
        cursor.execute('SELECT * FROM locations ORDER BY name ASC')
    else:
        cursor.execute("SELECT * FROM locations WHERE category != 'Junction' ORDER BY name ASC")
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_location_by_id(loc_id):
    """Retrieve a single location by its ID."""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM locations WHERE id = ?', (loc_id,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None


def search_locations(query):
    """Smart search for locations supporting room numbers, blocks, categories, and keywords."""
    if not query or not query.strip():
        return []

    q = query.strip()
    term = f'%{q}%'

    conn = get_db()
    cursor = conn.cursor()

    # Priority matching: exact room number match, name match, then category/block/description
    cursor.execute('''
    SELECT *,
        CASE
            WHEN LOWER(room_number) = LOWER(?) THEN 100
            WHEN LOWER(name) = LOWER(?) THEN 90
            WHEN LOWER(name) LIKE LOWER(?) THEN 80
            WHEN LOWER(category) = LOWER(?) THEN 70
            WHEN LOWER(block) LIKE LOWER(?) THEN 60
            WHEN LOWER(room_number) LIKE LOWER(?) THEN 50
            ELSE 30
        END as relevance
    FROM locations
    WHERE is_searchable = 1 AND (
        name LIKE ? OR
        category LIKE ? OR
        block LIKE ? OR
        floor LIKE ? OR
        room_number LIKE ? OR
        facilities LIKE ? OR
        description LIKE ?
    )
    ORDER BY relevance DESC, name ASC
    ''', (q, q, term, q, term, term, term, term, term, term, term, term, term))

    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_locations_by_category(category):
    """Retrieve locations by category."""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM locations WHERE LOWER(category) = LOWER(?) ORDER BY name ASC', (category,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_locations_by_block(block_name):
    """Retrieve locations belonging to a specific block."""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM locations WHERE LOWER(block) LIKE LOWER(?) ORDER BY floor ASC, name ASC', (f'%{block_name}%',))
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_hostels():
    """Retrieve all six hostels."""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM locations WHERE category = 'Hostel' ORDER BY name ASC")
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_blocks():
    """Retrieve the three main campus blocks."""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM locations WHERE is_main_block = 1 ORDER BY name ASC")
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_all_edges():
    """Retrieve all edges for building the graph."""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM edges')
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def save_search_query(query):
    """Record search query in search history."""
    if not query or not query.strip():
        return
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('INSERT INTO search_history (query) VALUES (?)', (query.strip(),))
    conn.commit()
    conn.close()


def get_recent_searches(limit=8):
    """Retrieve unique recent search queries."""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('''
    SELECT query, MAX(timestamp) as latest_time
    FROM search_history
    GROUP BY LOWER(query)
    ORDER BY latest_time DESC
    LIMIT ?
    ''', (limit,))
    rows = cursor.fetchall()
    conn.close()
    return [row['query'] for row in rows]


def get_stats():
    """Return campus summary counts."""
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM locations WHERE category != 'Junction'")
    total_locations = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM locations WHERE is_main_block = 1")
    total_blocks = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM locations WHERE category = 'Hostel'")
    total_hostels = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM locations WHERE category = 'Gate'")
    total_gates = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM locations WHERE block = 'Admin Block' AND category = 'Room'")
    admin_rooms = cursor.fetchone()[0]

    conn.close()
    return {
        'total_locations': total_locations,
        'total_blocks': total_blocks,
        'total_hostels': total_hostels,
        'total_gates': total_gates,
        'admin_rooms': admin_rooms
    }


if __name__ == '__main__':
    # Initialize and verify
    init_db()
    print("Database initialized successfully!")
    stats = get_stats()
    print("Stats:", stats)
