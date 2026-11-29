"""
VGU Smart Campus Navigation System
Flask Web Application
Backend API & Server Controller for Vivekananda Global University (VGU), Jaipur.
"""

import os
import io
import json
from flask import Flask, render_template, request, jsonify, send_file, redirect, url_for, abort
import qrcode
from qrcode.image.pil import PilImage

from database import (
    init_db, get_all_locations, get_location_by_id, search_locations,
    get_locations_by_category, get_locations_by_block, get_hostels,
    get_blocks, get_recent_searches, save_search_query, get_stats
)
from router import get_route

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'vgu-campus-secret-key-2026')
app.config['JSON_SORT_KEYS'] = False

# Ensure database is initialized on startup
with app.app_context():
    init_db()


def get_base_url():
    """Retrieve configurable Base URL for QR codes and deep links."""
    return os.environ.get('BASE_URL', request.host_url.rstrip('/'))


# -----------------------------------------------------------------------------
# Web Page Routes
# -----------------------------------------------------------------------------
@app.route('/')
def home():
    """Home / Landing Page."""
    stats = get_stats()
    blocks = get_blocks()
    hostels = get_hostels()
    # Featured popular destinations
    locations = get_all_locations()
    popular = [l for l in locations if l.get('is_popular')]
    return render_template('home.html', stats=stats, blocks=blocks, hostels=hostels, popular=popular, active_page='home')


@app.route('/dashboard')
def dashboard():
    """Student Dashboard."""
    stats = get_stats()
    blocks = get_blocks()
    hostels = get_hostels()
    recent = get_recent_searches(limit=6)
    locations = get_all_locations()
    popular = [l for l in locations if l.get('is_popular')]
    return render_template('dashboard.html', stats=stats, blocks=blocks, hostels=hostels, recent=recent, popular=popular, active_page='dashboard')


@app.route('/map')
def campus_map():
    """Interactive Campus Map Page."""
    locations = get_all_locations()
    blocks = get_blocks()
    hostels = get_hostels()
    stats = get_stats()
    # Pre-select destination if passed via query params
    selected_id = request.args.get('select')
    start_id = request.args.get('start')
    return render_template('map.html', locations=locations, blocks=blocks, hostels=hostels,
                           stats=stats, selected_id=selected_id, start_id=start_id, active_page='map')


@app.route('/search')
def search_page():
    """Smart Location Search Page."""
    query = request.args.get('q', '').strip()
    results = []
    if query:
        results = search_locations(query)
        save_search_query(query)
    recent = get_recent_searches(limit=8)
    blocks = get_blocks()
    return render_template('search.html', query=query, results=results, recent=recent, blocks=blocks, active_page='search')


@app.route('/routes')
def route_page():
    """Shortest Route Navigation & Voice Guidance Page."""
    locations = get_all_locations()
    start_id = request.args.get('start', 'gate_3')  # Default from Main Gate 3
    end_id = request.args.get('end', '')
    return render_template('routes.html', locations=locations, start_id=start_id, end_id=end_id, active_page='routes')


@app.route('/location/<loc_id>')
def location_detail(loc_id):
    """Detailed location view with QR code, facilities, floor info, and navigation links."""
    location = get_location_by_id(loc_id)
    if not location:
        abort(404)

    # Nearby or in-block sibling locations if in a block
    siblings = []
    if location.get('block'):
        siblings = [l for l in get_locations_by_block(location['block']) if l['id'] != loc_id][:6]

    base_url = get_base_url()
    qr_url = f"{base_url}/location/{loc_id}"

    return render_template('location_detail.html', location=location, siblings=siblings, qr_url=qr_url, active_page='map')


@app.route('/hostels')
def hostels_page():
    """Campus Hostels Directory (3 Girls Hostels, 3 Boys Hostels)."""
    hostels = get_hostels()
    girls_hostels = [h for h in hostels if 'Girls' in (h.get('metadata') or '') or 'Gargie' in h['name'] or 'Soni' in h['name']]
    boys_hostels = [h for h in hostels if 'Boys' in (h.get('metadata') or '') or 'Singar' in h['name'] or 'Narayna' in h['name']]
    return render_template('hostels.html', girls_hostels=girls_hostels, boys_hostels=boys_hostels, active_page='hostels')


@app.route('/about')
def about():
    """About Us - VGU Smart Campus Navigation System."""
    stats = get_stats()
    return render_template('about.html', stats=stats, active_page='about')


@app.route('/contact')
def contact():
    """Contact & Help Information Page."""
    return render_template('contact.html', active_page='contact')


# -----------------------------------------------------------------------------
# REST API Endpoints
# -----------------------------------------------------------------------------
@app.route('/api/locations', methods=['GET'])
def api_locations():
    """
    GET /api/locations
    Returns all campus locations with optional category or block filtering.
    """
    category = request.args.get('category')
    block = request.args.get('block')

    if category:
        locations = get_locations_by_category(category)
    elif block:
        locations = get_locations_by_block(block)
    else:
        locations = get_all_locations()

    return jsonify({
        'status': 'success',
        'count': len(locations),
        'locations': locations
    }), 200


@app.route('/api/locations/search', methods=['GET'])
def api_locations_search():
    """
    GET /api/locations/search?q=query
    Performs smart keyword and room-number search.
    """
    q = request.args.get('q', '').strip()
    if not q:
        return jsonify({
            'status': 'success',
            'count': 0,
            'query': '',
            'results': []
        }), 200

    results = search_locations(q)
    save_search_query(q)

    return jsonify({
        'status': 'success',
        'count': len(results),
        'query': q,
        'results': results
    }), 200


@app.route('/api/locations/<loc_id>', methods=['GET'])
def api_location_detail(loc_id):
    """
    GET /api/locations/<id>
    Returns location metadata, position, and facilities.
    """
    location = get_location_by_id(loc_id)
    if not location:
        return jsonify({
            'status': 'error',
            'message': f"Location with ID '{loc_id}' was not found."
        }), 404

    base_url = get_base_url()
    location['qr_link'] = f"{base_url}/location/{loc_id}"

    return jsonify({
        'status': 'success',
        'location': location
    }), 200


@app.route('/api/routes', methods=['GET'])
def api_routes():
    """
    GET /api/routes?start=start_id&end=end_id
    Executes Dijkstra shortest path algorithm between start and end nodes.
    """
    start_id = request.args.get('start')
    end_id = request.args.get('end')

    if not start_id or not end_id:
        return jsonify({
            'status': 'error',
            'message': "Missing required query parameters: 'start' and 'end' location IDs."
        }), 400

    result = get_route(start_id, end_id)
    if not result.get('success'):
        return jsonify({
            'status': 'error',
            'message': result.get('error', 'Route computation failed.')
        }), 404

    return jsonify({
        'status': 'success',
        'route': result
    }), 200


@app.route('/api/hostels', methods=['GET'])
def api_hostels():
    """
    GET /api/hostels
    Returns all six campus hostels.
    """
    hostels = get_hostels()
    return jsonify({
        'status': 'success',
        'count': len(hostels),
        'hostels': hostels
    }), 200


@app.route('/api/blocks', methods=['GET'])
def api_blocks():
    """
    GET /api/blocks
    Returns the three main campus blocks.
    """
    blocks = get_blocks()
    return jsonify({
        'status': 'success',
        'count': len(blocks),
        'blocks': blocks
    }), 200


@app.route('/api/stats', methods=['GET'])
def api_stats():
    """
    GET /api/stats
    Returns campus summary metrics.
    """
    stats = get_stats()
    return jsonify({
        'status': 'success',
        'stats': stats
    }), 200


@app.route('/api/recent-searches', methods=['GET', 'POST'])
def api_recent_searches():
    """
    GET: Retrieve recent search queries.
    POST: Store a search query.
    """
    if request.method == 'POST':
        data = request.get_json(silent=True) or {}
        query = data.get('query', '').strip()
        if query:
            save_search_query(query)
            return jsonify({'status': 'success', 'message': 'Search saved.'}), 201
        return jsonify({'status': 'error', 'message': 'Empty query.'}), 400

    recent = get_recent_searches(limit=8)
    return jsonify({
        'status': 'success',
        'recent_searches': recent
    }), 200


@app.route('/api/qr/<loc_id>', methods=['GET'])
def api_qr_code(loc_id):
    """
    GET /api/qr/<id>
    Generates and returns a PNG QR code image encoding the location link.
    """
    location = get_location_by_id(loc_id)
    if not location:
        return jsonify({'status': 'error', 'message': 'Location not found'}), 404

    base_url = get_base_url()
    target_url = f"{base_url}/location/{loc_id}"

    # Generate QR Code image
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=8,
        border=3,
    )
    qr.add_data(target_url)
    qr.make(fit=True)

    # Use Navy primary color #101C3A for styling
    img = qr.make_image(fill_color="#101C3A", back_color="#FFFFFF")

    img_io = io.BytesIO()
    img.save(img_io, 'PNG')
    img_io.seek(0)

    return send_file(img_io, mimetype='image/png', download_name=f"vgu_qr_{loc_id}.png")


# -----------------------------------------------------------------------------
# Error Handlers
# -----------------------------------------------------------------------------
@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404


@app.errorhandler(500)
def internal_server_error(e):
    return render_template('500.html'), 500


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    # Production-ready local execution
    app.run(host='0.0.0.0', port=port, debug=False)
