/**
 * VGU Smart Campus Navigation System
 * Interactive Campus Map Engine (Leaflet CRS.Simple)
 */

document.addEventListener('DOMContentLoaded', () => {
  const mapElement = document.getElementById('campusMap');
  if (!mapElement) return;

  const locations = window.CAMPUS_LOCATIONS || [];
  const preselectId = window.CAMPUS_PRESELECT_ID || '';
  const startId = window.CAMPUS_START_ID || '';

  // 1. Initialize Leaflet Map with CRS.Simple (schematic 1000x800 coordinate plane)
  const mapBounds = [[0, 0], [800, 1000]];
  const map = L.map('campusMap', {
    crs: L.CRS.Simple,
    minZoom: -1,
    maxZoom: 3,
    zoomSnap: 0.25,
    attributionControl: false
  });

  // 2. Generate schematic campus vector backdrop
  const svgOverlayUrl = createCampusSvgOverlay();
  L.imageOverlay(svgOverlayUrl, mapBounds).addTo(map);

  map.fitBounds(mapBounds);

  // Helper: map data (x, y) to Leaflet latLng (invert Y so gates are at bottom)
  function toLatLng(x, y) {
    return L.latLng(800 - y, x);
  }

  // 3. Category Styles and Color Definitions
  const categoryStyles = {
    'Block': { color: '#101C3A', bg: '#101C3A', icon: 'building-2', radius: 14, priority: 1 },
    'Gate': { color: '#D97706', bg: '#FEF3C7', icon: 'door-open', radius: 12, priority: 2 },
    'Hostel': { color: '#BE185D', bg: '#FCE7F3', icon: 'home', radius: 11, priority: 3 },
    'Library': { color: '#4338CA', bg: '#E0E7FF', icon: 'book-open', radius: 11, priority: 4 },
    'Food Court': { color: '#059669', bg: '#D1FAE5', icon: 'coffee', radius: 11, priority: 5 },
    'Laboratory': { color: '#6D28D9', bg: '#EDE9FE', icon: 'flask-conical', radius: 9, priority: 6 },
    'Staff Room': { color: '#B45309', bg: '#FEF3C7', icon: 'users', radius: 8, priority: 7 },
    'Seminar Hall': { color: '#0369A1', bg: '#E0F2FE', icon: 'mic', radius: 9, priority: 8 },
    'Department': { color: '#2563EB', bg: '#DBEAFE', icon: 'briefcase', radius: 9, priority: 9 },
    'Room': { color: '#3157A4', bg: '#DCE8F8', icon: 'tag', radius: 6, priority: 10 },
    'Corridor': { color: '#64748B', bg: '#F1F5F9', icon: 'navigation', radius: 6, priority: 11 }
  };

  // 4. Create Location Markers
  const markers = {};
  const markerLayerGroup = L.layerGroup().addTo(map);

  locations.forEach(loc => {
    if (loc.category === 'Junction') return; // internal path junctions hidden from marker list

    const latlng = toLatLng(loc.x, loc.y);
    const style = categoryStyles[loc.category] || categoryStyles['Room'];

    // Custom HTML Marker Icon
    const customIcon = L.divIcon({
      className: 'custom-campus-pin',
      html: `
        <div class="pin-marker-wrapper" id="pin-${loc.id}" title="${loc.name}">
          <div class="pin-circle" style="background-color: ${style.color}; border: 2px solid #FFFFFF;">
            <span class="pin-dot"></span>
          </div>
          <div class="pin-label-text ${loc.is_main_block ? 'main-block-label' : ''}">${loc.name}</div>
        </div>
      `,
      iconSize: [30, 30],
      iconAnchor: [15, 15],
      popupAnchor: [0, -18]
    });

    const marker = L.marker(latlng, { icon: customIcon });

    // Interactive Popup Content
    const popupHtml = `
      <div class="campus-map-popup">
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:4px;">
          <span class="badge badge-${loc.category.toLowerCase().replace(' ', '-')}">${loc.category}</span>
          ${loc.floor ? `<span style="font-size:0.72rem; color:#64748B; font-weight:600;">${loc.floor}</span>` : ''}
        </div>
        <h4 style="font-size:0.96rem; font-weight:700; color:#101C3A; margin: 4px 0 2px;">${loc.name}</h4>
        <div style="font-size:0.75rem; color:#64748B; margin-bottom:8px;">${loc.block || 'Campus Grounds'}</div>
        <p style="font-size:0.78rem; color:#334155; line-height:1.35; margin-bottom:10px;">${loc.description || ''}</p>
        <div style="display:flex; gap:6px;">
          <a href="/routes?start=gate_3&end=${loc.id}" class="btn btn-sm btn-primary" style="padding:4px 8px; font-size:0.75rem;">
            Navigate from Gate 3
          </a>
          <a href="/location/${loc.id}" class="btn btn-sm btn-secondary" style="padding:4px 8px; font-size:0.75rem;">
            Details & QR
          </a>
        </div>
      </div>
    `;

    marker.bindPopup(popupHtml);

    // Marker click listener
    marker.on('click', () => {
      displaySelectedLocation(loc);
    });

    markers[loc.id] = {
      marker: marker,
      data: loc
    };

    markerLayerGroup.addLayer(marker);
  });

  // 5. Selected Location Panel Display
  function displaySelectedLocation(loc) {
    const card = document.getElementById('selectedLocationCard');
    if (!card) return;

    card.style.display = 'block';
    document.getElementById('selectedLocName').textContent = loc.name;
    document.getElementById('selectedLocCategory').textContent = loc.category;
    document.getElementById('selectedLocBlock').textContent = `${loc.block || ''} ${loc.floor ? '• ' + loc.floor : ''}`;
    document.getElementById('selectedLocDesc').textContent = loc.description || '';
    
    const routeBtn = document.getElementById('selectedLocRouteBtn');
    if (routeBtn) {
      routeBtn.href = `/routes?start=gate_3&end=${loc.id}`;
    }

    const detailBtn = document.getElementById('selectedLocDetailBtn');
    if (detailBtn) {
      detailBtn.href = `/location/${loc.id}`;
    }

    if (window.refreshIcons) window.refreshIcons();
  }

  const closeBtn = document.getElementById('closeSelectedLoc');
  if (closeBtn) {
    closeBtn.addEventListener('click', () => {
      document.getElementById('selectedLocationCard').style.display = 'none';
    });
  }

  // 6. Pre-select destination if passed via URL (e.g. /map?select=admin_block)
  if (preselectId && markers[preselectId]) {
    const target = markers[preselectId];
    map.setView(target.marker.getLatLng(), 1.5, { animate: true });
    target.marker.openPopup();
    displaySelectedLocation(target.data);
  }

  // 7. Category Filter Buttons
  const filterBtns = document.querySelectorAll('.filter-btn');
  filterBtns.forEach(btn => {
    btn.addEventListener('click', () => {
      filterBtns.forEach(b => b.classList.remove('active', 'btn-navy'));
      btn.classList.add('active', 'btn-navy');

      const filter = btn.getAttribute('data-filter');

      markerLayerGroup.clearLayers();
      Object.keys(markers).forEach(id => {
        const item = markers[id];
        if (filter === 'all' || item.data.category === filter) {
          markerLayerGroup.addLayer(item.marker);
        }
      });
    });
  });

  // 8. Admin Block Floor Selector Widget
  const floorBtns = document.querySelectorAll('.floor-selector-btn');
  const floorRoomsList = document.getElementById('floorRoomsList');

  floorBtns.forEach(btn => {
    btn.addEventListener('click', () => {
      floorBtns.forEach(b => b.classList.remove('btn-primary'));
      btn.classList.add('btn-primary');

      const selectedFloor = btn.getAttribute('data-floor');
      const floorRooms = locations.filter(l => l.block === 'Admin Block' && l.floor === selectedFloor && l.category === 'Room');

      if (floorRoomsList) {
        floorRoomsList.style.display = 'block';
        floorRoomsList.innerHTML = `
          <div style="font-weight:700; color:#101C3A; margin-bottom:4px;">${selectedFloor} Rooms:</div>
          <div style="display:flex; flex-wrap:wrap; gap:4px;">
            ${floorRooms.map(r => `
              <button class="btn btn-sm btn-secondary room-quick-btn" data-room-id="${r.id}" style="padding:2px 8px; font-size:0.75rem;">
                ${r.room_number || r.name}
              </button>
            `).join('')}
          </div>
        `;

        // Room quick button clicks
        document.querySelectorAll('.room-quick-btn').forEach(rBtn => {
          rBtn.addEventListener('click', (e) => {
            const rid = e.target.getAttribute('data-room-id');
            if (markers[rid]) {
              map.setView(markers[rid].marker.getLatLng(), 2, { animate: true });
              markers[rid].marker.openPopup();
              displaySelectedLocation(markers[rid].data);
            }
          });
        });
      }

      // Zoom towards Admin Block
      map.setView(toLatLng(500, 480), 1.5, { animate: true });
    });
  });

  // 9. Quick Search Autocomplete on Map
  const searchInput = document.getElementById('mapSearchInput');
  const searchResults = document.getElementById('mapSearchResults');

  if (searchInput && searchResults) {
    searchInput.addEventListener('input', () => {
      const q = searchInput.value.trim().toLowerCase();
      if (!q) {
        searchResults.style.display = 'none';
        searchResults.innerHTML = '';
        return;
      }

      const matches = locations.filter(l => 
        l.category !== 'Junction' && (
          l.name.toLowerCase().includes(q) ||
          (l.room_number && l.room_number.toLowerCase().includes(q)) ||
          l.category.toLowerCase().includes(q) ||
          (l.block && l.block.toLowerCase().includes(q))
        )
      ).slice(0, 8);

      if (matches.length > 0) {
        searchResults.style.display = 'block';
        searchResults.innerHTML = matches.map(m => `
          <div class="search-result-row" data-id="${m.id}" style="padding:8px 12px; cursor:pointer; border-bottom:1px solid #F1F5F9; font-size:0.82rem;">
            <strong>${m.name}</strong>
            <span style="color:#64748B; font-size:0.74rem;"> • ${m.block || m.category}</span>
          </div>
        `).join('');

        document.querySelectorAll('.search-result-row').forEach(row => {
          row.addEventListener('click', () => {
            const id = row.getAttribute('data-id');
            if (markers[id]) {
              map.setView(markers[id].marker.getLatLng(), 2, { animate: true });
              markers[id].marker.openPopup();
              displaySelectedLocation(markers[id].data);
              searchResults.style.display = 'none';
              searchInput.value = '';
            }
          });
        });
      } else {
        searchResults.style.display = 'block';
        searchResults.innerHTML = `<div style="padding:10px; font-size:0.8rem; color:#64748B;">No matching campus location.</div>`;
      }
    });
  }

  // 10. Map Control Buttons
  const resetBtn = document.getElementById('btnResetView');
  if (resetBtn) {
    resetBtn.addEventListener('click', () => {
      map.fitBounds(mapBounds, { animate: true });
    });
  }

  const toggleLabelsBtn = document.getElementById('btnToggleLabels');
  let labelsVisible = true;
  if (toggleLabelsBtn) {
    toggleLabelsBtn.addEventListener('click', () => {
      labelsVisible = !labelsVisible;
      document.querySelectorAll('.pin-label-text').forEach(el => {
        el.style.display = labelsVisible ? 'block' : 'none';
      });
    });
  }
});

/**
 * Creates schematic vector campus base map SVG overlay
 */
function createCampusSvgOverlay() {
  const svg = `
  <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 800" width="1000" height="800">
    <defs>
      <linearGradient id="bgGrad" x1="0%" y1="0%" x2="100%" y2="100%">
        <stop offset="0%" stop-color="#F1F6FD" />
        <stop offset="100%" stop-color="#E5EEF9" />
      </linearGradient>
      <linearGradient id="lawnGrad" x1="0%" y1="0%" x2="0%" y2="100%">
        <stop offset="0%" stop-color="#DDF2E6" />
        <stop offset="100%" stop-color="#CFE8D9" />
      </linearGradient>
      <filter id="cardShadow" x="-10%" y="-10%" width="125%" height="125%">
        <feDropShadow dx="0" dy="4" stdDeviation="6" flood-color="#101C3A" flood-opacity="0.12" />
      </filter>
    </defs>

    <!-- Campus Background -->
    <rect width="1000" height="800" fill="url(#bgGrad)" />

    <!-- Campus Boundary Line -->
    <rect x="30" y="30" width="940" height="740" rx="20" fill="none" stroke="#CBD5E1" stroke-width="2" stroke-dasharray="6,4" />

    <!-- Landscaped Lawns -->
    <rect x="360" y="440" width="280" height="130" rx="12" fill="url(#lawnGrad)" stroke="#BCE3CD" stroke-width="1.5" />
    <circle cx="500" cy="505" r="30" fill="#BCE3CD" />
    <text x="500" y="509" font-family="Inter, sans-serif" font-size="10" font-weight="600" fill="#047857" text-anchor="middle">Central Quad</text>

    <!-- Girls Hostel Garden Lawn -->
    <rect x="90" y="110" width="200" height="160" rx="16" fill="url(#lawnGrad)" stroke="#BCE3CD" stroke-width="1.5" />
    <text x="190" y="130" font-family="Inter, sans-serif" font-size="11" font-weight="700" fill="#047857" text-anchor="middle">Girls Hostel Complex</text>

    <!-- Boys Hostel Garden Lawn -->
    <rect x="710" y="110" width="200" height="160" rx="16" fill="url(#lawnGrad)" stroke="#BCE3CD" stroke-width="1.5" />
    <text x="810" y="130" font-family="Inter, sans-serif" font-size="11" font-weight="700" fill="#047857" text-anchor="middle">Boys Hostel Complex</text>

    <!-- Campus Paved Roads & Walkways (Network) -->
    <!-- Main Boulevard: Gate 3 to Central Quad -->
    <line x1="500" y1="750" x2="500" y2="600" stroke="#FFFFFF" stroke-width="20" stroke-linecap="round" />
    <line x1="500" y1="750" x2="500" y2="600" stroke="#3157A4" stroke-width="3" stroke-dasharray="6,6" />

    <!-- East-West Cross Boulevard -->
    <line x1="280" y1="600" x2="720" y2="600" stroke="#FFFFFF" stroke-width="18" stroke-linecap="round" />
    <line x1="280" y1="600" x2="720" y2="600" stroke="#94A3B8" stroke-width="2" />

    <!-- West Walkway to Gate 1 -->
    <line x1="200" y1="750" x2="280" y2="600" stroke="#FFFFFF" stroke-width="14" stroke-linecap="round" />
    <line x1="200" y1="750" x2="280" y2="600" stroke="#94A3B8" stroke-width="2" />

    <!-- East Walkway to Gate 2 -->
    <line x1="800" y1="750" x2="720" y2="600" stroke="#FFFFFF" stroke-width="14" stroke-linecap="round" />
    <line x1="800" y1="750" x2="720" y2="600" stroke="#94A3B8" stroke-width="2" />

    <!-- West Ring road to Academic Block & Girls Hostels -->
    <line x1="280" y1="600" x2="280" y2="380" stroke="#FFFFFF" stroke-width="16" stroke-linecap="round" />
    <line x1="280" y1="380" x2="180" y2="220" stroke="#FFFFFF" stroke-width="14" stroke-linecap="round" />

    <!-- East Ring road to Tech Block & Boys Hostels -->
    <line x1="720" y1="600" x2="720" y2="380" stroke="#FFFFFF" stroke-width="16" stroke-linecap="round" />
    <line x1="720" y1="380" x2="820" y2="220" stroke="#FFFFFF" stroke-width="14" stroke-linecap="round" />

    <!-- North Quad Walkways -->
    <line x1="280" y1="380" x2="500" y2="360" stroke="#FFFFFF" stroke-width="14" />
    <line x1="500" y1="360" x2="720" y2="380" stroke="#FFFFFF" stroke-width="14" />
    <line x1="500" y1="490" x2="500" y2="360" stroke="#FFFFFF" stroke-width="12" />

    <!-- Library & Food Court Access Paths -->
    <line x1="280" y1="380" x2="350" y2="270" stroke="#FFFFFF" stroke-width="12" />
    <line x1="280" y1="380" x2="200" y2="480" stroke="#FFFFFF" stroke-width="12" />

    <!-- ================= THREE MAIN CAMPUS BLOCKS ================= -->
    <!-- 1. ADMIN BLOCK (4 FLOORS) -->
    <rect x="420" y="440" width="160" height="90" rx="10" fill="#101C3A" filter="url(#cardShadow)" />
    <rect x="430" y="450" width="140" height="70" rx="6" fill="#1A2E5A" />
    <text x="500" y="482" font-family="Inter, sans-serif" font-size="14" font-weight="800" fill="#FFFFFF" text-anchor="middle">ADMIN BLOCK</text>
    <text x="500" y="500" font-family="Inter, sans-serif" font-size="10" font-weight="600" fill="#DCE8F8" text-anchor="middle">4 Floors • 32 Rooms</text>

    <!-- 2. ACADEMIC BLOCK -->
    <rect x="200" y="330" width="160" height="90" rx="10" fill="#1E3A8A" filter="url(#cardShadow)" />
    <rect x="210" y="340" width="140" height="70" rx="6" fill="#2563EB" />
    <text x="280" y="372" font-family="Inter, sans-serif" font-size="13" font-weight="800" fill="#FFFFFF" text-anchor="middle">ACADEMIC BLOCK</text>
    <text x="280" y="390" font-family="Inter, sans-serif" font-size="9.5" font-weight="600" fill="#DCE8F8" text-anchor="middle">Engineering &amp; Sciences</text>

    <!-- 3. TECH BLOCK -->
    <rect x="640" y="330" width="160" height="90" rx="10" fill="#0F172A" filter="url(#cardShadow)" />
    <rect x="650" y="340" width="140" height="70" rx="6" fill="#1E293B" />
    <text x="720" y="372" font-family="Inter, sans-serif" font-size="14" font-weight="800" fill="#FFFFFF" text-anchor="middle">TECH BLOCK</text>
    <text x="720" y="390" font-family="Inter, sans-serif" font-size="9.5" font-weight="600" fill="#38BDF8" text-anchor="middle">AI, CSE &amp; Tech Library</text>

    <!-- ================= SEPARATE FACILITIES ================= -->
    <!-- Central Library -->
    <rect x="300" y="240" width="100" height="55" rx="8" fill="#4338CA" filter="url(#cardShadow)" />
    <text x="350" y="267" font-family="Inter, sans-serif" font-size="11" font-weight="700" fill="#FFFFFF" text-anchor="middle">Central Library</text>
    <text x="350" y="282" font-family="Inter, sans-serif" font-size="8" fill="#E0E7FF" text-anchor="middle">Digital Reading</text>

    <!-- Food Court -->
    <rect x="150" y="455" width="100" height="50" rx="8" fill="#059669" filter="url(#cardShadow)" />
    <text x="200" y="480" font-family="Inter, sans-serif" font-size="11" font-weight="700" fill="#FFFFFF" text-anchor="middle">Food Court</text>
    <text x="200" y="494" font-family="Inter, sans-serif" font-size="8" fill="#D1FAE5" text-anchor="middle">Multi-Cuisine</text>

    <!-- ================= CAMPUS GATES ================= -->
    <!-- Main Gate 3 -->
    <rect x="440" y="735" width="120" height="35" rx="6" fill="#D97706" />
    <text x="500" y="757" font-family="Inter, sans-serif" font-size="12" font-weight="800" fill="#FFFFFF" text-anchor="middle">MAIN GATE 3</text>

    <!-- Gate 1 -->
    <rect x="155" y="735" width="90" height="32" rx="6" fill="#B45309" />
    <text x="200" y="755" font-family="Inter, sans-serif" font-size="11" font-weight="700" fill="#FFFFFF" text-anchor="middle">GATE 1</text>

    <!-- Gate 2 -->
    <rect x="755" y="735" width="90" height="32" rx="6" fill="#B45309" />
    <text x="800" y="755" font-family="Inter, sans-serif" font-size="11" font-weight="700" fill="#FFFFFF" text-anchor="middle">GATE 2</text>

    <!-- Watermark / Sample Tag -->
    <text x="500" y="70" font-family="Inter, sans-serif" font-size="16" font-weight="800" fill="#94A3B8" opacity="0.6" text-anchor="middle" letter-spacing="2">
      VIVEKANANDA GLOBAL UNIVERSITY (SAMPLE CAMPUS MAP DATA)
    </text>
  </svg>
  `;

  return 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg);
}
