let globe;
let globeData = [];
let globeUpdateInFlight = false;
let pendingGlobeRefresh = false;
let globeResizeObserver;
let lastClickedPointKey = null;
let locationSceneView = null;
let locationSceneReady = null;
let locationSceneMarker = null;
const GLOBE_API_BASE = `${window.location.origin}/api`;
const GLOBE_SOCKET_BASE = window.location.origin;

function getGlobeDimensions(container) {
    const width = Math.max(420, container.clientWidth);
    return {
        width,
        height: container.clientHeight
    };
}

function getPointKey(point) {
    return `${point.ip}:${point.lat}:${point.lng}:${point.attack_type}`;
}

function loadArcGISModules() {
    return new Promise((resolve, reject) => {
        if (typeof require !== 'function') {
            reject(new Error('ArcGIS loader unavailable'));
            return;
        }

        require([
            'esri/Map',
            'esri/views/MapView',
            'esri/Graphic',
            'esri/geometry/Point',
            'esri/layers/GraphicsLayer'
        ], (Map, MapView, Graphic, Point, GraphicsLayer) => {
            resolve({ Map, MapView, Graphic, Point, GraphicsLayer });
        }, reject);
    });
}

async function ensureLocationScene(point) {
    const mapNode = document.getElementById('location-map');
    if (!mapNode) return null;

    if (!locationSceneReady) {
        locationSceneReady = loadArcGISModules().then(async ({ Map, MapView, Graphic, Point, GraphicsLayer }) => {
            const graphicsLayer = new GraphicsLayer();
            const map = new Map({
                basemap: 'hybrid',
                layers: [graphicsLayer]
            });

            locationSceneMarker = { Graphic, Point, graphicsLayer };

            locationSceneView = new MapView({
                container: mapNode,
                map,
                center: [point.lng, point.lat],
                zoom: 10,
                constraints: {
                    minZoom: 2,
                    maxZoom: 18
                },
                ui: {
                    components: ['zoom', 'compass']
                }
            });

            await locationSceneView.when();
            return locationSceneView;
        }).catch((error) => {
            console.error('Failed to initialize 3D location scene:', error);
            locationSceneReady = null;
            return null;
        });
    } else if (locationSceneView && locationSceneView.container !== mapNode) {
        locationSceneView.container = mapNode;
    }

    return locationSceneReady;
}

async function openLocationScene(point) {
    const modal = document.getElementById('location-modal');
    const title = document.getElementById('location-modal-title');
    const subtitle = document.getElementById('location-modal-subtitle');

    if (!modal || !title || !subtitle) return;

    title.textContent = `${point.city}, ${point.country}`;
    subtitle.textContent = `${point.ip} | ${point.attack_type} | ${point.lat.toFixed(4)}, ${point.lng.toFixed(4)}`;
    modal.classList.add('open');
    modal.setAttribute('aria-hidden', 'false');
    document.body.style.overflow = 'hidden';

    const view = await ensureLocationScene(point);
    if (!view || !locationSceneMarker) return;

    const { Graphic, Point, graphicsLayer } = locationSceneMarker;
    graphicsLayer.removeAll();
    graphicsLayer.add(new Graphic({
        geometry: new Point({
            longitude: point.lng,
            latitude: point.lat
        }),
        symbol: {
            type: 'simple-marker',
            style: 'circle',
            size: 14,
            color: '#ff5d73',
            outline: {
                color: '#ffd4dc',
                width: 2
            }
        },
        attributes: {
            ip: point.ip,
            location: `${point.city}, ${point.country}`
        }
    }));

    await view.goTo({
        center: [point.lng, point.lat],
        zoom: 12
    }, {
        duration: 1400,
        easing: 'in-out-cubic'
    }).catch(() => {});
}

function closeLocationScene() {
    const modal = document.getElementById('location-modal');
    if (!modal) return;

    modal.classList.remove('open');
    modal.setAttribute('aria-hidden', 'true');
    document.body.style.overflow = '';

    if (locationSceneView) {
        locationSceneView.container = null;
    }
}

function initGlobe() {
    const container = document.getElementById('threat-globe');
    if (!container) return;
    const frame = container.parentElement || container;

    if (typeof THREE === 'undefined' || typeof Globe === 'undefined') {
        setTimeout(initGlobe, 1000);
        return;
    }

    if (globeResizeObserver) {
        globeResizeObserver.disconnect();
        globeResizeObserver = null;
    }

    container.innerHTML = '';
    const size = getGlobeDimensions(frame);

    globe = Globe()(container)
        .backgroundColor('rgba(0,0,0,0)')
        // Local asset to avoid CDN/CORS issues (Flask serves `frontend/` at `/`)
        .globeImageUrl('/assets/images/earth-blue-marble.jpg')
        .showAtmosphere(true)
        .atmosphereColor('#1d8fff')
        .atmosphereAltitude(0.18)
        .showGraticules(false)
        .pointsData(globeData)
        .pointAltitude(0.012)
        .pointRadius(0.55)
        .pointColor(() => '#ff5d73')
        .pointLabel((d) => `
            <div style="background: rgba(8,16,24,0.96); color: #e6edf6; padding: 14px; border-radius: 14px; min-width: 220px; border: 1px solid rgba(143,164,188,0.18);">
                <div style="color: #ff5d73; font-weight: 700; margin-bottom: 10px; font-size: 15px;">${d.ip}</div>
                <div style="color: #8fa4bc; font-size: 13px; line-height: 1.7;">
                    <div><strong style="color: #3fb6ff;">Location:</strong> ${d.city}, ${d.country}</div>
                    <div><strong style="color: #3fb6ff;">Type:</strong> ${d.attack_type}</div>
                    <div><strong style="color: #3fb6ff;">Risk:</strong> <span style="color: #ff5d73;">${d.risk_score}%</span></div>
                </div>
            </div>
        `)
        .onPointClick((point) => {
            const pointKey = getPointKey(point);
            if (lastClickedPointKey === pointKey) {
                openLocationScene(point);
                return;
            }

            lastClickedPointKey = pointKey;
            zoomToLocation(point);
            showThreatDetails(point);
        })
        .width(size.width)
        .height(size.height);

    const scene = globe.scene();
    scene.add(new THREE.AmbientLight(0x404040, 0.45));

    const mainLight = new THREE.DirectionalLight(0xffffff, 1.1);
    mainLight.position.set(1, 1, 1);
    scene.add(mainLight);

    const fillLight = new THREE.DirectionalLight(0x4080ff, 0.28);
    fillLight.position.set(-1, -1, -1);
    scene.add(fillLight);

    const starfieldGeometry = new THREE.SphereGeometry(1000, 40, 40);
    const canvas = document.createElement('canvas');
    canvas.width = 1536;
    canvas.height = 768;
    const ctx = canvas.getContext('2d');
    ctx.fillStyle = '#000000';
    ctx.fillRect(0, 0, canvas.width, canvas.height);

    for (let i = 0; i < 7000; i++) {
        const x = Math.random() * canvas.width;
        const y = Math.random() * canvas.height;
        const brightness = Math.random();
        let size;
        if (brightness < 0.92) size = Math.random() * 0.28 + 0.08;
        else if (brightness < 0.99) size = Math.random() * 0.3 + 0.28;
        else size = Math.random() * 0.4 + 0.45;

        const alpha = brightness < 0.95
            ? Math.random() * 0.35 + 0.08
            : Math.random() * 0.28 + 0.3;

        ctx.fillStyle = `rgba(225,235,255,${alpha})`;
        ctx.beginPath();
        ctx.arc(x, y, size, 0, Math.PI * 2);
        ctx.fill();
    }

    const starfieldTexture = new THREE.CanvasTexture(canvas);
    starfieldTexture.wrapS = THREE.RepeatWrapping;
    starfieldTexture.wrapT = THREE.RepeatWrapping;

    const starfield = new THREE.Mesh(
        starfieldGeometry,
        new THREE.MeshBasicMaterial({
            map: starfieldTexture,
            side: THREE.BackSide,
            transparent: true,
            opacity: 0.92
        })
    );
    scene.add(starfield);

    globe.pointOfView({ lat: 12, lng: -24, altitude: 1.78 });
    if (typeof globe.renderer === 'function') {
        globe.renderer().setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.25));
    }
    const controls = globe.controls();
    controls.enableZoom = true;
    controls.enableDamping = true;
    controls.dampingFactor = 0.12;
    controls.rotateSpeed = 0.5;
    controls.enablePan = false;
    controls.minDistance = 150;
    controls.maxDistance = 800;
    controls.autoRotate = true;
    controls.autoRotateSpeed = 0.1;

    window.addEventListener('resize', () => {
        if (globe && frame) {
            const nextSize = getGlobeDimensions(frame);
            globe.width(nextSize.width).height(nextSize.height);
        }
    });

    if (typeof ResizeObserver !== 'undefined') {
        globeResizeObserver = new ResizeObserver(() => {
            if (globe && frame) {
                const nextSize = getGlobeDimensions(frame);
                globe.width(nextSize.width).height(nextSize.height);
            }
        });
        globeResizeObserver.observe(frame);
    }

    setTimeout(() => updateGlobe(), 1500);
}

function zoomToLocation(point) {
    if (!globe) return;
    globe.controls().autoRotate = false;
    globe.pointOfView({ lat: point.lat, lng: point.lng, altitude: 1.62 }, 1500);
    highlightPoint(point);
    setTimeout(() => {
        if (globe) globe.controls().autoRotate = true;
    }, 10000);
}

function highlightPoint(point) {
    const originalData = [...globeData];
    const highlightedData = globeData.map((d) => {
        if (d.ip === point.ip && d.lat === point.lat && d.lng === point.lng) {
            return { ...d, highlighted: true };
        }
        return d;
    });

    globe
        .pointRadius((d) => (d.highlighted ? 0.82 : 0.42))
        .pointColor((d) => (d.highlighted ? '#ff5d73' : '#1e293b'))
        .pointsData(highlightedData);

    setTimeout(() => {
        globe
            .pointRadius(0.55)
            .pointColor(() => '#ff5d73')
            .pointsData(originalData);
    }, 3000);
}

function resetGlobeView() {
    if (!globe) return;
    lastClickedPointKey = null;
    globe
        .pointRadius(0.55)
        .pointColor(() => '#ff5d73')
        .pointsData(globeData);
    globe.pointOfView({ lat: 12, lng: -24, altitude: 1.78 }, 1500);
    globe.controls().autoRotate = true;
    showEmptyThreatState();
}

function showThreatDetails(point) {
    const infoDiv = document.getElementById('threat-info');
    if (!infoDiv) return;

    const severityColor = {
        CRITICAL: 'var(--red)',
        HIGH: 'var(--red)',
        MEDIUM: 'var(--amber)',
        LOW: 'var(--green)'
    }[point.severity] || 'var(--text-soft)';

    infoDiv.innerHTML = `
        <div class="threat-detail-shell">
            <div class="threat-detail-head">
                <div class="threat-detail-ip">${point.ip}</div>
                <div class="threat-detail-location">${point.city}, ${point.country}</div>
            </div>
            <div class="threat-detail-grid">
                <div class="detail-row">
                    <span>Attack Type</span>
                    <strong>${point.attack_type}</strong>
                </div>
                <div class="detail-row">
                    <span>Risk Score</span>
                    <strong style="color:${severityColor};">${point.risk_score}%</strong>
                </div>
                <div class="detail-row">
                    <span>Severity</span>
                    <strong style="color:${severityColor};">${point.severity}</strong>
                </div>
                <div class="detail-row">
                    <span>Status</span>
                    <strong style="color:var(--red);">BLOCKED</strong>
                </div>
                <div class="detail-row">
                    <span>Coordinates</span>
                    <strong style="color:var(--blue); font-size:0.84rem;">${point.lat.toFixed(4)}, ${point.lng.toFixed(4)}</strong>
                </div>
            </div>
            <button onclick="resetGlobeView()" class="test-button secondary threat-reset-button" type="button">
                Reset Globe View
            </button>
        </div>
    `;
}

function showEmptyThreatState() {
    const infoDiv = document.getElementById('threat-info');
    if (!infoDiv) return;

    infoDiv.innerHTML = `
        <div class="empty-state">
            <div style="font-size: 1.1rem; margin-bottom: 0.65rem; color: #e6edf6;">No real threats detected</div>
            <p style="margin: 0;">Markers appear here only when real runtime attacks are captured.</p>
        </div>
    `;
}

async function updateGlobe() {
    if (globeUpdateInFlight) {
        pendingGlobeRefresh = true;
        return;
    }

    globeUpdateInFlight = true;

    try {
        const res = await fetch(`${GLOBE_API_BASE}/threat-globe`);
        const data = await res.json();
        globeData = data.slice(0, 200);
        if (!globe) return;

        globe.pointsData(globeData);
        document.getElementById('globe-total-threats').textContent = globeData.length;
        document.getElementById('globe-countries').textContent = new Set(globeData.map((d) => d.country)).size;

        if (globeData.length === 0) {
            showEmptyThreatState();
        }
    } catch (error) {
        console.error('Globe update error:', error);
    } finally {
        globeUpdateInFlight = false;
        if (pendingGlobeRefresh) {
            pendingGlobeRefresh = false;
            setTimeout(() => updateGlobe(), 250);
        }
    }
}

function setupGlobeWebSocket() {
    if (typeof io !== 'undefined') {
        const socket = io(GLOBE_SOCKET_BASE);
        socket.on('new_attack', () => updateGlobe());
        socket.on('ip_blocked', () => updateGlobe());
    }
}

window.updateGlobe = updateGlobe;
window.resetGlobeView = resetGlobeView;
window.closeLocationScene = closeLocationScene;
