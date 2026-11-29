/**
 * VGU Smart Campus Navigation System
 * Route Navigation & Multilingual Voice Guidance Engine
 */

document.addEventListener('DOMContentLoaded', () => {
  const routeForm = document.getElementById('routeForm');
  if (!routeForm) return;

  const startSelect = document.getElementById('startLocationSelect');
  const endSelect = document.getElementById('endLocationSelect');
  const clearBtn = document.getElementById('btnClearRoute');
  const summaryBar = document.getElementById('routeSummaryBar');
  const distVal = document.getElementById('routeDistanceVal');
  const timeVal = document.getElementById('routeTimeVal');
  const instructionsList = document.getElementById('instructionsList');
  const instructionsPlaceholder = document.getElementById('instructionsPlaceholder');
  const stepCountBadge = document.getElementById('stepCountBadge');
  const alertBox = document.getElementById('routeAlertBox');

  // Voice Elements
  const btnStartVoice = document.getElementById('btnStartVoice');
  const btnStopVoice = document.getElementById('btnStopVoice');
  const langBtns = document.querySelectorAll('.lang-btn');
  const voiceTranscriptBox = document.getElementById('voiceTranscriptBox');
  const voiceTranscriptText = document.getElementById('voiceTranscriptText');
  const voiceLanguageLabel = document.getElementById('voiceLanguageLabel');

  let currentRouteData = null;
  let currentLanguage = 'hinglish'; // Default language as specified
  let isSpeaking = false;
  let routeMap = null;
  let routePolyline = null;
  let routeMarkersGroup = null;

  // Initialize Route Preview Map
  initRouteMap();

  // Pre-fill from query params if present
  if (window.INITIAL_START_ID && startSelect) {
    startSelect.value = window.INITIAL_START_ID;
  }
  if (window.INITIAL_END_ID && endSelect) {
    endSelect.value = window.INITIAL_END_ID;
  }
  if (startSelect && endSelect && startSelect.value && endSelect.value) {
    calculateRoute(startSelect.value, endSelect.value);
  }

  // 1. Form Submit Handler
  routeForm.addEventListener('submit', (e) => {
    e.preventDefault();
    const start = startSelect.value;
    const end = endSelect.value;
    if (!start || !end) {
      showAlert('Please select both a starting location and a destination.', 'danger');
      return;
    }
    calculateRoute(start, end);
  });

  // 2. Clear Route Handler
  clearBtn.addEventListener('click', () => {
    stopVoiceGuidance();
    if (startSelect) startSelect.value = 'gate_3'; // default start at Main Gate 3
    if (endSelect) endSelect.value = '';
    currentRouteData = null;
    summaryBar.style.display = 'none';
    alertBox.style.display = 'none';
    instructionsList.style.display = 'none';
    instructionsPlaceholder.style.display = 'block';
    voiceTranscriptBox.style.display = 'none';
    stepCountBadge.textContent = '0 Steps';

    if (routePolyline && routeMap) {
      routeMap.removeLayer(routePolyline);
      routePolyline = null;
    }
    if (routeMarkersGroup) {
      routeMarkersGroup.clearLayers();
    }
    if (routeMap) {
      routeMap.fitBounds([[0, 0], [800, 1000]], { animate: true });
    }
  });

  // 3. Language Selector Toggle
  langBtns.forEach(btn => {
    btn.addEventListener('click', () => {
      langBtns.forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      currentLanguage = btn.getAttribute('data-lang');

      if (currentRouteData) {
        renderInstructions(currentRouteData);
        // If already speaking, switch immediately to new language voice
        if (isSpeaking) {
          stopVoiceGuidance();
          startVoiceGuidance();
        }
      }
    });
  });

  // 4. Voice Button Handlers
  btnStartVoice.addEventListener('click', () => {
    startVoiceGuidance();
  });

  btnStopVoice.addEventListener('click', () => {
    stopVoiceGuidance();
  });

  // --------------------------------------------------------------------------
  // Core Route Fetching & Calculation
  // --------------------------------------------------------------------------
  async function calculateRoute(startId, endId) {
    stopVoiceGuidance();
    alertBox.style.display = 'none';

    try {
      const response = await fetch(`/api/routes?start=${encodeURIComponent(startId)}&end=${encodeURIComponent(endId)}`);
      const data = await response.json();

      if (!response.ok || !data.route || !data.route.success) {
        showAlert(data.message || 'No route could be calculated between the selected points.', 'danger');
        summaryBar.style.display = 'none';
        instructionsList.style.display = 'none';
        instructionsPlaceholder.style.display = 'block';
        return;
      }

      currentRouteData = data.route;

      // Handle same location
      if (currentRouteData.is_same_location) {
        showAlert(`You are already at ${currentRouteData.start.name}! No walking required.`, 'warning');
      }

      // Display metrics
      distVal.textContent = `${currentRouteData.total_distance_m} meters`;
      timeVal.textContent = currentRouteData.estimated_walking_time_text;
      summaryBar.style.display = 'flex';

      // Render step instructions
      renderInstructions(currentRouteData);

      // Draw route on map
      drawRouteOnMap(currentRouteData);

      if (window.refreshIcons) window.refreshIcons();

    } catch (err) {
      console.error("Routing error:", err);
      showAlert("Network error while calculating route. Please check connection and try again.", "danger");
    }
  }

  // --------------------------------------------------------------------------
  // Render Step-by-Step Instructions
  // --------------------------------------------------------------------------
  function renderInstructions(route) {
    instructionsPlaceholder.style.display = 'none';
    instructionsList.style.display = 'flex';
    instructionsList.innerHTML = '';

    let steps = [];
    if (currentLanguage === 'hi') {
      steps = route.instructions_hi || [];
    } else if (currentLanguage === 'hinglish') {
      steps = route.instructions_hinglish || [];
    } else {
      steps = route.instructions_en || [];
    }

    stepCountBadge.textContent = `${steps.length} Steps`;

    steps.forEach((step, idx) => {
      const li = document.createElement('li');
      li.className = 'step-instruction-item';
      li.innerHTML = `
        <div class="step-number">${idx + 1}</div>
        <div class="step-text">${step}</div>
      `;
      instructionsList.appendChild(li);
    });
  }

  // --------------------------------------------------------------------------
  // Multilingual SpeechSynthesis Voice Guidance
  // --------------------------------------------------------------------------
  function startVoiceGuidance() {
    if (!('speechSynthesis' in window)) {
      showAlert("Voice synthesis is not supported in this browser. Please use a modern browser such as Chrome or Edge.", "warning");
      return;
    }

    if (!currentRouteData) {
      showAlert("Please calculate a route first before starting voice guidance.", "warning");
      return;
    }

    // Cancel any active speech
    window.speechSynthesis.cancel();

    // Determine voice text by language
    let textToSpeak = '';
    let langCode = 'hi-IN';
    let langLabel = 'Hinglish';

    if (currentLanguage === 'hi') {
      textToSpeak = currentRouteData.voice_text_hi || '';
      langCode = 'hi-IN';
      langLabel = 'हिंदी';
    } else if (currentLanguage === 'hinglish') {
      textToSpeak = currentRouteData.voice_text_hinglish || '';
      langCode = 'hi-IN';
      langLabel = 'Hinglish';
    } else {
      textToSpeak = currentRouteData.voice_text_en || '';
      langCode = 'en-IN';
      langLabel = 'English';
    }

    if (!textToSpeak) return;

    const utterance = new SpeechSynthesisUtterance(textToSpeak);
    utterance.rate = 0.95;
    utterance.pitch = 1.0;

    // Pick best matching voice
    const voices = window.speechSynthesis.getVoices();
    let selectedVoice = null;

    if (currentLanguage === 'en') {
      selectedVoice = voices.find(v => v.lang === 'en-IN') ||
                      voices.find(v => v.lang.startsWith('en')) ||
                      null;
    } else {
      // Hinglish & Hindi: prefer hi-IN or Indian English voice fallback
      selectedVoice = voices.find(v => v.lang === 'hi-IN') ||
                      voices.find(v => v.lang.startsWith('hi')) ||
                      voices.find(v => v.lang === 'en-IN') ||
                      voices.find(v => v.lang.startsWith('en')) ||
                      null;
    }

    if (selectedVoice) {
      utterance.voice = selectedVoice;
    }
    utterance.lang = langCode;

    utterance.onstart = () => {
      isSpeaking = true;
      btnStartVoice.style.display = 'none';
      btnStopVoice.style.display = 'inline-flex';
      voiceTranscriptBox.style.display = 'block';
      voiceLanguageLabel.textContent = `Speaking (${langLabel}):`;
      voiceTranscriptText.textContent = textToSpeak;
    };

    utterance.onend = () => {
      isSpeaking = false;
      btnStartVoice.style.display = 'inline-flex';
      btnStopVoice.style.display = 'none';
      voiceTranscriptBox.style.display = 'none';
    };

    utterance.onerror = (e) => {
      console.warn("Speech synthesis notice:", e);
      isSpeaking = false;
      btnStartVoice.style.display = 'inline-flex';
      btnStopVoice.style.display = 'none';
      voiceTranscriptBox.style.display = 'none';
    };

    window.speechSynthesis.speak(utterance);
  }

  function stopVoiceGuidance() {
    if ('speechSynthesis' in window) {
      window.speechSynthesis.cancel();
    }
    isSpeaking = false;
    btnStartVoice.style.display = 'inline-flex';
    btnStopVoice.style.display = 'none';
    voiceTranscriptBox.style.display = 'none';
  }

  // Cancel speech if user leaves page
  window.addEventListener('beforeunload', () => {
    stopVoiceGuidance();
  });

  // --------------------------------------------------------------------------
  // Map Route Visualization (Leaflet)
  // --------------------------------------------------------------------------
  function initRouteMap() {
    const mapEl = document.getElementById('routeMap');
    if (!mapEl) return;

    const bounds = [[0, 0], [800, 1000]];
    routeMap = L.map('routeMap', {
      crs: L.CRS.Simple,
      minZoom: -1,
      maxZoom: 2.5,
      zoomSnap: 0.25,
      attributionControl: false
    });

    const svgUrl = createCampusSvgOverlay();
    L.imageOverlay(svgUrl, bounds).addTo(routeMap);
    routeMap.fitBounds(bounds);

    routeMarkersGroup = L.layerGroup().addTo(routeMap);
  }

  function drawRouteOnMap(route) {
    if (!routeMap) return;

    // Clear existing polyline & markers
    if (routePolyline) {
      routeMap.removeLayer(routePolyline);
      routePolyline = null;
    }
    if (routeMarkersGroup) {
      routeMarkersGroup.clearLayers();
    }

    const pathNodes = route.path || [];
    if (pathNodes.length === 0) return;

    // Convert nodes to latLng [800 - y, x]
    const latLngs = pathNodes.map(node => L.latLng(800 - node.y, node.x));

    // Draw prominent Royal Blue polyline with shadow line
    routePolyline = L.polyline(latLngs, {
      color: '#3157A4',
      weight: 6,
      opacity: 0.9,
      lineCap: 'round',
      lineJoin: 'round',
      dashArray: null
    }).addTo(routeMap);

    // Add Start Point Marker (Green)
    const startNode = pathNodes[0];
    const startIcon = L.divIcon({
      className: 'route-node-pin start-pin',
      html: `<div style="background:#10B981; color:#fff; width:28px; height:28px; border-radius:50%; border:3px solid #fff; box-shadow:0 3px 8px rgba(0,0,0,0.3); display:flex; align-items:center; justify-content:center; font-weight:800; font-size:12px;">S</div>`,
      iconSize: [28, 28],
      iconAnchor: [14, 14]
    });
    const startMarker = L.marker(L.latLng(800 - startNode.y, startNode.x), { icon: startIcon })
      .bindPopup(`<strong>Start:</strong> ${startNode.name}`);
    routeMarkersGroup.addLayer(startMarker);

    // Add Destination Marker (Red)
    const endNode = pathNodes[pathNodes.length - 1];
    const endIcon = L.divIcon({
      className: 'route-node-pin end-pin',
      html: `<div style="background:#EF4444; color:#fff; width:28px; height:28px; border-radius:50%; border:3px solid #fff; box-shadow:0 3px 8px rgba(0,0,0,0.3); display:flex; align-items:center; justify-content:center; font-weight:800; font-size:12px;">D</div>`,
      iconSize: [28, 28],
      iconAnchor: [14, 14]
    });
    const endMarker = L.marker(L.latLng(800 - endNode.y, endNode.x), { icon: endIcon })
      .bindPopup(`<strong>Destination:</strong> ${endNode.name}`);
    routeMarkersGroup.addLayer(endMarker);

    // Fit map view to show entire route with padding
    routeMap.fitBounds(routePolyline.getBounds(), { padding: [50, 50], animate: true });
  }

  function showAlert(message, type) {
    if (!alertBox) return;
    alertBox.style.display = 'block';
    alertBox.className = `alert alert-${type}`;
    alertBox.style.padding = '12px 18px';
    alertBox.style.borderRadius = '8px';
    alertBox.style.fontSize = '0.9rem';
    alertBox.style.fontWeight = '500';

    if (type === 'danger') {
      alertBox.style.backgroundColor = '#FEE2E2';
      alertBox.style.color = '#B91C1C';
      alertBox.style.border = '1px solid #F87171';
    } else if (type === 'warning') {
      alertBox.style.backgroundColor = '#FEF3C7';
      alertBox.style.color = '#92400E';
      alertBox.style.border = '1px solid #FCD34D';
    } else {
      alertBox.style.backgroundColor = '#D1FAE5';
      alertBox.style.color = '#065F46';
      alertBox.style.border = '1px solid #6EE7B7';
    }

    alertBox.textContent = message;
  }
});
