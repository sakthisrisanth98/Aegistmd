// LEGACY FILE - NOT THE ACTIVE FRONTEND ENTRY.
// Use frontend/enterprise.js with frontend/enterprise.html.
// Enhanced AegisMTD Frontend - Dual Mode Support
const API_BASE = 'http://localhost:5000/api';
let updateInterval;
let threatMap;
let trendChart, distributionChart;
let platformMode = 'dual';

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    initNavigation();
    initGlobe();
    initCharts();
    updateClock();
    setInterval(updateClock, 1000);
    startAutoUpdate();
    setupModeToggle();
});

async function setupModeToggle() {
    // Add mode toggle buttons to the dashboard
    const heroSection = document.querySelector('.hero-section');
    if (heroSection) {
        const modeToggle = document.createElement('div');
        modeToggle.className = 'mode-toggle-section';
        modeToggle.innerHTML = `
            <div class="mode-toggle-container">
                <h3>Platform Mode</h3>
                <div class="mode-buttons">
                    <button id="demo-mode-btn" class="mode-btn active" onclick="toggleMode('demo')">
                        📊 Demo Mode
                    </button>
                    <button id="real-mode-btn" class="mode-btn" onclick="toggleMode('real')">
                        🛡️ Real Defense
                    </button>
                </div>
                <div class="mode-status">
                    <div id="demo-status" class="status-indicator">📊 Demo: 4,823+ attacks</div>
                    <div id="real-status" class="status-indicator">🛡️ Real: Monitoring active</div>
                </div>
            </div>
        `;
        heroSection.appendChild(modeToggle);
    }

    // Request backend mode on startup
    await loadPlatformMode();
}

async function loadPlatformMode() {
    try {
        const response = await fetch(`${API_BASE}/mode/current`);
        const data = await response.json();
        if (data.current_mode) {
            platformMode = data.current_mode;
            if (platformMode === 'demo') {
                document.getElementById('demo-mode-btn').classList.add('active');
                document.getElementById('real-mode-btn').classList.remove('active');
            } else {
                document.getElementById('real-mode-btn').classList.add('active');
                document.getElementById('demo-mode-btn').classList.remove('active');
            }
            updateDashboardForMode(platformMode);
        }
    } catch (error) {
        console.warn('Could not load mode from backend, defaulting to demo', error);
    }
}

async function toggleMode(mode) {
    try {
        const response = await fetch(`${API_BASE}/mode/`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ mode })
        });
        const result = await response.json();

        if (result.success) {
            platformMode = mode;
            console.log(`Platform mode switched to ${mode}`);
        } else {
            console.warn('Platform mode switch failed:', result);
            return;
        }
    } catch (error) {
        console.error('Failed to switch mode:', error);
        return;
    }

    // Update UI
    if (mode === 'demo') {
        document.getElementById('demo-mode-btn').classList.add('active');
        document.getElementById('real-mode-btn').classList.remove('active');
    } else {
        document.getElementById('real-mode-btn').classList.add('active');
        document.getElementById('demo-mode-btn').classList.remove('active');
    }

    updateDashboardForMode(mode);
}

function updateDashboardForMode(mode) {
    if (mode === 'demo') {
        // Show demo data
        fetchDemoData();
    } else if (mode === 'real') {
        // Show real data
        fetchRealData();
    }
}

async function fetchDemoData() {
    try {
        const res = await fetch(`${API_BASE}/demo-data`);
        const data = await res.json();
        updateGlobeWithData(data.attacks, 'demo');
        updateActivityWithData(data.attacks, 'demo');
    } catch (error) {
        console.error('Demo data error:', error);
    }
}

async function fetchRealData() {
    try {
        const res = await fetch(`${API_BASE}/real-data`);
        const data = await res.json();
        updateGlobeWithData(data.attacks, 'real');
        updateActivityWithData(data.attacks, 'real');
    } catch (error) {
        console.error('Real data error:', error);
    }
}

function updateGlobeWithData(attacks, type) {
    // Update globe with specific data type
    const globeData = attacks.map(attack => ({
        lat: Math.random() * 180 - 90, // You'll get real coordinates from GeoIP
        lng: Math.random() * 360 - 180,
        ip: attack.ip,
        country: 'Unknown', // From GeoIP
        city: 'Unknown',
        attack_type: attack.type,
        severity: attack.severity,
        source: type,
        color: type === 'real' ? '#ff4444' : '#4444ff'
    }));
    
    if (globe) {
        globe.pointsData(globeData);
    }
}

function updateActivityWithData(attacks, type) {
    const list = document.getElementById('activity-list');
    if (!attacks || attacks.length === 0) {
        list.innerHTML = `<p class="empty-state">No ${type} activity</p>`;
        return;
    }
    
    const prefix = type === 'real' ? '🔴 REAL' : '📊 DEMO';
    list.innerHTML = attacks.slice(0, 10).map(attack => `
        <div class="activity-item ${type}-attack">
            <span>${prefix} ${attack.type} from ${attack.ip}</span>
            <span style="color: #64748b; font-size: 0.875rem;">${new Date(attack.time).toLocaleTimeString()}</span>
        </div>
    `).join('');
}

function updateClock() {
    document.getElementById('current-time').textContent = new Date().toLocaleTimeString();
}

// Navigation
function initNavigation() {
    document.querySelectorAll('.nav-link').forEach(link => {
        link.addEventListener('click', (e) => {
            e.preventDefault();
            const view = link.dataset.view;
            switchView(view);
        });
    });
}

function switchView(view) {
    document.querySelectorAll('.nav-link').forEach(l => l.classList.remove('active'));
    document.querySelector(`[data-view="${view}"]`).classList.add('active');
    
    document.querySelectorAll('.content-section').forEach(s => s.style.display = 'none');
    document.getElementById(`${view}-section`).style.display = 'block';
    
    if (view === 'overview') fetchStatus();
    else if (view === 'containers') loadContainers();
    else if (view === 'network') loadNetwork();
    else if (view === 'threat') loadThreatIntel();
    else if (view === 'settings') loadSettings();
}

function initCharts() {
    const trendCtx = document.getElementById('trendChart').getContext('2d');
    trendChart = new Chart(trendCtx, {
        type: 'line',
        data: {
            labels: [],
            datasets: [
                {
                    label: 'Demo Attacks',
                    data: [],
                    borderColor: '#4444ff',
                    backgroundColor: 'rgba(68, 68, 255, 0.1)',
                    tension: 0.4
                },
                {
                    label: 'Real Attacks',
                    data: [],
                    borderColor: '#ff4444',
                    backgroundColor: 'rgba(255, 68, 68, 0.1)',
                    tension: 0.4
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: { 
                legend: { display: true },
                title: {
                    display: true,
                    text: 'Attack Trends: Demo vs Real'
                }
            }
        }
    });

    const distCtx = document.getElementById('distributionChart').getContext('2d');
    distributionChart = new Chart(distCtx, {
        type: 'doughnut',
        data: {
            labels: [],
            datasets: [{
                data: [],
                backgroundColor: ['#2563eb', '#dc2626', '#f59e0b', '#16a34a', '#8b5cf6', '#f97316']
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                title: {
                    display: true,
                    text: 'Attack Type Distribution'
                }
            }
        }
    });
}

// Fetch Status
async function fetchStatus() {
    try {
        const res = await fetch(`${API_BASE}/status`);
        const data = await res.json();
        updateDashboard(data);
        updateCharts(data);
        updateGlobe();
        
        // Update activity separately
        const activityRes = await fetch(`${API_BASE}/recent-activity`);
        const activityData = await activityRes.json();
        updateActivity(activityData);
        
        // Update mode status
        updateModeStatus(data);
    } catch (error) {
        console.error('Error:', error);
    }
}

function updateModeStatus(data) {
    const demoStatus = document.getElementById('demo-status');
    const realStatus = document.getElementById('real-status');
    
    if (demoStatus) {
        demoStatus.textContent = `📊 Demo: ${data.active_threats - (data.real_attacks_count || 0)} attacks`;
    }
    
    if (realStatus) {
        realStatus.textContent = `🛡️ Real: ${data.real_attacks_count || 0} attacks detected`;
    }
}

function updateDashboard(data) {
    document.getElementById('risk-value').textContent = Math.round(data.risk_score || 0) + '%';
    document.getElementById('active-threats').textContent = data.active_threats || 0;
    document.getElementById('threat-badge').textContent = data.threat_level || 'LOW';
    document.getElementById('threat-badge').className = `threat-badge ${(data.threat_level || 'LOW').toLowerCase()}`;
    
    document.getElementById('blocked-count').textContent = data.blocked_ips || 0;
    document.getElementById('mutation-count').textContent = data.mutations || 0;
    document.getElementById('container-count').textContent = data.active_containers || 0;
    document.getElementById('honeypot-count').textContent = data.honeypot_hits || 0;
    
    updateRiskGauge(data.risk_score || 0);
}

function updateRiskGauge(score) {
    const canvas = document.getElementById('riskGauge');
    const ctx = canvas.getContext('2d');
    const centerX = 60;
    const centerY = 60;
    const radius = 50;
    
    ctx.clearRect(0, 0, 120, 120);
    
    // Background
    ctx.beginPath();
    ctx.arc(centerX, centerY, radius, 0, 2 * Math.PI);
    ctx.strokeStyle = '#e2e8f0';
    ctx.lineWidth = 10;
    ctx.stroke();
    
    // Progress
    const angle = (score / 100) * 2 * Math.PI - Math.PI / 2;
    ctx.beginPath();
    ctx.arc(centerX, centerY, radius, -Math.PI / 2, angle);
    ctx.strokeStyle = score < 20 ? '#16a34a' : score < 50 ? '#f59e0b' : score < 80 ? '#dc2626' : '#991b1b';
    ctx.lineWidth = 10;
    ctx.stroke();
}

async function updateCharts(data) {
    try {
        // Fetch enhanced attack trend data
        const trendRes = await fetch(`${API_BASE}/attack-trend`);
        const trendData = await trendRes.json();
        
        trendChart.data.labels = trendData.labels;
        trendChart.data.datasets[0].data = trendData.demo_data || trendData.data;
        trendChart.data.datasets[1].data = trendData.real_data || [];
        trendChart.update();
        
        // Fetch attack types data
        const typesRes = await fetch(`${API_BASE}/attack-types`);
        const typesData = await typesRes.json();
        distributionChart.data.labels = typesData.labels;
        distributionChart.data.datasets[0].data = typesData.data;
        distributionChart.update();
    } catch (error) {
        console.error('Chart error:', error);
    }
}

function updateActivity(logs) {
    const list = document.getElementById('activity-list');
    if (!logs || logs.length === 0) {
        list.innerHTML = '<p class="empty-state">No recent activity</p>';
        return;
    }
    
    list.innerHTML = logs.slice(0, 10).map(log => {
        const sourceClass = log.source === 'real' ? 'real-attack' : 'demo-attack';
        return `
            <div class="activity-item ${sourceClass}">
                <span>${log.message}</span>
                <span style="color: #64748b; font-size: 0.875rem;">${new Date(log.timestamp).toLocaleTimeString()}</span>
            </div>
        `;
    }).join('');
}

// Globe functions (enhanced for dual mode)
async function updateGlobe() {
    try {
        const res = await fetch(`${API_BASE}/threat-globe`);
        const data = await res.json();
        
        if (globe) {
            // Color code: Blue for demo, Red for real
            globe.pointsData(data);
            globe.pointColor(d => d.color || (d.source === 'real' ? '#ff4444' : '#4444ff'));
            
            // Update stats
            const demoCount = data.filter(d => d.source === 'demo').length;
            const realCount = data.filter(d => d.source === 'real').length;
            
            document.getElementById('globe-total-threats').textContent = data.length;
            const countries = new Set(data.map(d => d.country)).size;
            document.getElementById('globe-countries').textContent = countries;
        }
    } catch (error) {
        console.error('Globe update error:', error);
    }
}

// Add CSS for mode styling
const modeStyles = `
<style>
.mode-toggle-section {
    background: white;
    padding: 1.5rem;
    border-radius: 12px;
    box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
    margin-bottom: 2rem;
}

.mode-toggle-container h3 {
    margin-bottom: 1rem;
    color: #1e293b;
}

.mode-buttons {
    display: flex;
    gap: 1rem;
    margin-bottom: 1rem;
}

.mode-btn {
    padding: 0.75rem 1.5rem;
    border: 2px solid #e2e8f0;
    border-radius: 8px;
    background: white;
    cursor: pointer;
    transition: all 0.3s;
}

.mode-btn.active {
    border-color: #2563eb;
    background: #eff6ff;
    color: #2563eb;
}

.mode-status {
    display: flex;
    gap: 2rem;
}

.status-indicator {
    padding: 0.5rem 1rem;
    border-radius: 6px;
    font-size: 0.875rem;
    font-weight: 500;
}

.real-attack {
    border-left: 4px solid #ff4444;
    background: #fef2f2;
}

.demo-attack {
    border-left: 4px solid #4444ff;
    background: #f0f9ff;
}
</style>
`;

document.head.insertAdjacentHTML('beforeend', modeStyles);

// Start auto-update
function startAutoUpdate() {
    fetchStatus();
    updateInterval = setInterval(() => {
        fetchStatus();
        updateGlobe();
    }, 10000); // Update every 10 seconds
}

// Initialize everything
startAutoUpdate();
