const API_BASE = `${window.location.origin}/api`;
let updateInterval;
let trendChart;
let distributionChart;
let currentMode = 'demo';
let currentUser = null;
let activeView = 'overview';
let statusFetchInFlight = false;

const THEME = {
    text: '#e5eefc',
    muted: '#94a3b8',
    grid: 'rgba(148, 163, 184, 0.12)',
    green: '#4ade80',
    amber: '#fbbf24',
    red: '#fb7185',
    cyan: '#38bdf8',
    purple: '#a78bfa'
};

document.addEventListener('DOMContentLoaded', async () => {
    const authenticated = await initAuth();
    if (!authenticated) return;

    initNavigation();
    initGlobe();
    initCharts();
    updateClock();
    setInterval(updateClock, 1000);
    startAutoUpdate();
    setupGlobeWebSocket();
    initModeSystem();
});

async function initAuth() {
    try {
        const res = await fetch(`${API_BASE}/auth/me`, {
            credentials: 'same-origin',
            cache: 'no-store'
        });
        if (!res.ok) {
            window.location.href = '/login.html';
            return false;
        }

        const data = await res.json();
        currentUser = data.user || null;
        updateUserBadge();
        bindLogout();
        return true;
    } catch (error) {
        window.location.href = '/login.html';
        return false;
    }
}

function updateUserBadge() {
    const badge = document.getElementById('user-badge');
    if (!badge) return;

    if (!currentUser) {
        badge.textContent = 'GUEST';
        document.body.dataset.role = 'guest';
        return;
    }

    const roleLabel = currentUser.role === 'admin' ? 'Admin' : 'Viewer';
    badge.textContent = roleLabel;
    badge.title = currentUser.username;
    document.body.dataset.role = currentUser.role;

    const isAdmin = currentUser.role === 'admin';
    document.querySelectorAll('#demo-mode-btn, #real-mode-btn, .primary-button, #generateTestDataButton, #initializeDemoButton, #adaptive-mode, #auto-mutation').forEach((element) => {
        if (!element) return;
        element.disabled = !isAdmin;
        element.style.opacity = isAdmin ? '1' : '0.55';
        element.style.cursor = isAdmin ? 'pointer' : 'not-allowed';
    });
}

function isAdminUser() {
    return !!currentUser && currentUser.role === 'admin';
}

function bindLogout() {
    const logoutButton = document.getElementById('logout-button');
    if (!logoutButton) return;

    logoutButton.addEventListener('click', async () => {
        try {
            await fetch(`${API_BASE}/auth/logout`, {
                method: 'POST',
                credentials: 'same-origin'
            });
        } finally {
            window.location.href = '/login.html';
        }
    });
}

async function initModeSystem() {
    await loadGlobalMode();
    updateModeDisplay();
}

async function loadGlobalMode() {
    try {
        const res = await fetch(`${API_BASE}/mode/current`);
        const data = await res.json();
        if (data.current_mode) {
            currentMode = data.current_mode;
        }

        document.querySelectorAll('.mode-button').forEach((btn) => btn.classList.remove('active'));
        const currentBtn = document.getElementById(`${currentMode}-mode-btn`);
        if (currentBtn) currentBtn.classList.add('active');
    } catch (error) {
        console.warn('Failed to load mode from server, using default demo:', error);
        currentMode = 'demo';
    }
}

async function initializeDemoMode() {
    if (!isAdminUser()) return;
    try {
        const res = await fetch(`${API_BASE}/demo/initialize`, { method: 'POST' });
        const data = await res.json();
        if (data.success) {
            const totals = data.totals || {};
            alert(
                `Demo batch added: +${data.attacks_added} attacks, +${data.blocked_ips_added} blocked IP, +${data.honeypot_hits_added} honeypot hits, +${data.mutations_added} mutation\n\n` +
                `Totals: ${totals.attacks || 0} attacks, ${totals.blocked_ips || 0} blocked IPs, ${totals.honeypot_hits || 0} honeypot hits, ${totals.mutations || 0} mutations`
            );
            fetchStatus();
            updateGlobe();
        }
    } catch (error) {
        console.error('Demo init error:', error);
    }
}

async function switchMode(mode) {
    if (!isAdminUser()) return;
    try {
        const res = await fetch(`${API_BASE}/mode/`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ mode })
        });
        const data = await res.json();

        if (!data.success) {
            console.warn('Mode switch failed:', data);
            return;
        }

        currentMode = data.new_mode;
        document.querySelectorAll('.mode-button').forEach((btn) => btn.classList.remove('active'));
        const activeBtn = document.getElementById(`${currentMode}-mode-btn`);
        if (activeBtn) activeBtn.classList.add('active');

        updateModeDisplay();
        fetchStatus();
    } catch (error) {
        console.error('Mode switch request failed:', error);
    }
}

function updateModeDisplay() {
    const overviewStatusEl = document.getElementById('adaptive-status');
    const settingsStatusEl = document.querySelector('#mode-status .status-indicator');
    const infoEl = document.querySelector('#mode-status .mode-info');
    const modeBanner = document.getElementById('modeBanner');
    const modeText = document.getElementById('modeText');
    const modeDescription = document.getElementById('modeDescription');
    const initializeDemoButton = document.getElementById('initializeDemoButton');
    const generateTestDataButton = document.getElementById('generateTestDataButton');
    const settingsModeGuard = document.getElementById('settings-mode-guard');
    const settingsModeCopy = document.getElementById('settings-mode-copy');

    if (currentMode === 'demo') {
        document.body.dataset.mode = 'demo';
        if (overviewStatusEl) {
            overviewStatusEl.className = 'status-indicator demo';
            overviewStatusEl.textContent = 'DEMO MODE ACTIVE';
        }
        if (settingsStatusEl) {
            settingsStatusEl.className = 'status-indicator demo';
            settingsStatusEl.textContent = 'DEMO MODE ACTIVE';
        }
        if (infoEl) infoEl.textContent = 'Safe simulation mode with no real network changes';
        if (modeBanner && modeText && modeDescription) {
            modeBanner.style.display = 'block';
            modeText.textContent = 'DEMO MODE ACTIVE';
            modeDescription.textContent = 'Simulated traffic for presentation and testing';
        }
        if (initializeDemoButton) initializeDemoButton.style.display = 'inline-flex';
        if (generateTestDataButton) generateTestDataButton.style.display = 'inline-flex';
        if (settingsModeGuard) settingsModeGuard.textContent = 'Demo Isolated';
        if (settingsModeCopy) settingsModeCopy.textContent = 'Demo mode uses simulated traffic, simulated globe markers, and presentation-safe defense actions.';
    } else {
        document.body.dataset.mode = 'real';
        if (overviewStatusEl) {
            overviewStatusEl.className = 'status-indicator real';
            overviewStatusEl.textContent = 'REAL DEFENSE MODE ACTIVE';
        }
        if (settingsStatusEl) {
            settingsStatusEl.className = 'status-indicator real';
            settingsStatusEl.textContent = 'REAL DEFENSE MODE ACTIVE';
        }
        if (infoEl) infoEl.textContent = 'Shows only real runtime threats, responses, and system state';
        if (modeBanner && modeText && modeDescription) {
            modeBanner.style.display = 'block';
            modeText.textContent = 'REAL DEFENSE MODE ACTIVE';
            modeDescription.textContent = 'Live defense view with no simulated threat data';
        }
        if (initializeDemoButton) initializeDemoButton.style.display = 'none';
        if (generateTestDataButton) generateTestDataButton.style.display = 'none';
        if (settingsModeGuard) settingsModeGuard.textContent = 'Real Isolated';
        if (settingsModeCopy) settingsModeCopy.textContent = 'Real defense mode shows only live runtime threats, responses, and current system state.';
    }
}

function updateClock() {
    const currentTime = document.getElementById('current-time');
    if (currentTime) {
        currentTime.textContent = new Date().toLocaleTimeString();
    }
}

function initNavigation() {
    document.querySelectorAll('.nav-link').forEach((link) => {
        link.addEventListener('click', (e) => {
            e.preventDefault();
            switchView(link.dataset.view);
        });
    });
}

function switchView(view) {
    activeView = view;
    document.querySelectorAll('.nav-link').forEach((link) => link.classList.remove('active'));
    document.querySelector(`[data-view="${view}"]`)?.classList.add('active');

    document.querySelectorAll('.content-section').forEach((section) => {
        section.style.display = 'none';
    });

    const targetSection = document.getElementById(`${view}-section`);
    if (targetSection) targetSection.style.display = 'block';

    if (view === 'overview') fetchStatus();
    else if (view === 'containers') loadContainers();
    else if (view === 'network') loadNetwork();
    else if (view === 'threat') loadThreatIntel();
    else if (view === 'reports') loadReports();
    else if (view === 'settings') loadSettings();
}

function initCharts() {
    if (typeof Chart === 'undefined') {
        console.warn('Chart.js not available; dashboard charts will stay hidden until the library loads.');
        return;
    }

    const trendCtx = document.getElementById('trendChart')?.getContext('2d');
    if (trendCtx) {
        trendChart = new Chart(trendCtx, {
            type: 'line',
            data: {
                labels: [],
                datasets: [{
                    label: 'Attacks',
                    data: [],
                    borderColor: THEME.cyan,
                    backgroundColor: 'rgba(56, 189, 248, 0.12)',
                    pointBackgroundColor: THEME.cyan,
                    pointBorderColor: THEME.cyan,
                    borderWidth: 3,
                    fill: true,
                    tension: 0.35
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { display: false }
                },
                scales: {
                    x: {
                        ticks: { color: THEME.muted },
                        grid: { color: THEME.grid }
                    },
                    y: {
                        ticks: { color: THEME.muted },
                        grid: { color: THEME.grid },
                        beginAtZero: true
                    }
                }
            }
        });

        ensureChartEmptyState('trendChart', 'No live attacks detected yet', 'The trend line will appear when the active mode records attack events.');
    }

    const distCtx = document.getElementById('distributionChart')?.getContext('2d');
    if (distCtx) {
        distributionChart = new Chart(distCtx, {
            type: 'doughnut',
            data: {
                labels: [],
                datasets: [{
                    data: [],
                    backgroundColor: [THEME.cyan, THEME.red, THEME.amber, THEME.green],
                    borderWidth: 0
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'top',
                        labels: {
                            color: THEME.text,
                            padding: 18,
                            boxWidth: 18
                        }
                    }
                }
            }
        });

        ensureChartEmptyState('distributionChart', 'No attack distribution yet', 'Attack categories will appear after the active mode records classified threats.');
    }
}

function ensureChartEmptyState(canvasId, title, description) {
    const canvas = document.getElementById(canvasId);
    const container = canvas?.parentElement;
    if (!container || container.querySelector('.chart-empty-state')) return;

    const overlay = document.createElement('div');
    overlay.className = 'chart-empty-state';
    overlay.innerHTML = `
        <div class="empty-state">
            <div class="empty-state-title">${title}</div>
            <p>${description}</p>
        </div>
    `;
    container.appendChild(overlay);
}

function setChartEmptyState(canvasId, isEmpty) {
    const canvas = document.getElementById(canvasId);
    const container = canvas?.parentElement;
    if (!container) return;
    container.classList.toggle('is-empty', !!isEmpty);
}

function buildEmptyState(title, description) {
    return `
        <div class="empty-state">
            <div class="empty-state-title">${title}</div>
            <p>${description}</p>
        </div>
    `;
}

async function fetchStatus() {
    if (statusFetchInFlight) return;
    statusFetchInFlight = true;

    try {
        const res = await fetch(`${API_BASE}/status`);
        const data = await res.json();

        if (data.mode && data.mode !== currentMode) {
            currentMode = data.mode;
            updateModeDisplay();
        }

        updateDashboard(data);
        if (activeView === 'overview') {
            updateCharts();
            updateGlobe();
        }

        if (activeView === 'overview') {
            const activityRes = await fetch(`${API_BASE}/recent-activity`);
            const activityData = activityRes.ok ? await activityRes.json() : [];
            updateActivity(activityData);
        }
    } catch (error) {
        console.error('Status error:', error);
        updateActivity([]);
    } finally {
        statusFetchInFlight = false;
    }
}

function updateDashboard(data) {
    document.getElementById('risk-value').textContent = `${Math.round(data.risk_score || 0)}%`;
    document.getElementById('active-threats').textContent = data.active_threats || 0;
    document.getElementById('threat-badge').textContent = data.threat_level || 'LOW';
    document.getElementById('threat-badge').className = `threat-badge ${(data.threat_level || 'LOW').toLowerCase()}`;
    document.getElementById('blocked-count').textContent = data.blocked_ips || 0;
    document.getElementById('mutation-count').textContent = data.mutations || 0;
    document.getElementById('container-count').textContent = data.active_containers || 0;
    document.getElementById('honeypot-count').textContent = data.honeypot_hits || 0;

    const mutationHelper = document.getElementById('mutation-helper');
    if (mutationHelper) {
        mutationHelper.textContent = (data.mutations || 0) > 0
            ? 'Adaptive changes active'
            : 'No active changes';
    }

    updateRiskGauge(data.risk_score || 0);
}

function updateRiskGauge(score) {
    const canvas = document.getElementById('riskGauge');
    if (!canvas) return;

    const ctx = canvas.getContext('2d');
    const centerX = 60;
    const centerY = 60;
    const radius = 50;

    ctx.clearRect(0, 0, 120, 120);
    ctx.beginPath();
    ctx.arc(centerX, centerY, radius, 0, 2 * Math.PI);
    ctx.strokeStyle = '#233243';
    ctx.lineWidth = 10;
    ctx.stroke();

    const angle = (score / 100) * 2 * Math.PI - Math.PI / 2;
    ctx.beginPath();
    ctx.arc(centerX, centerY, radius, -Math.PI / 2, angle);
    ctx.strokeStyle = score < 20 ? THEME.green : score < 50 ? THEME.amber : THEME.red;
    ctx.lineWidth = 10;
    ctx.stroke();
}

async function updateCharts() {
    try {
        const trendRes = await fetch(`${API_BASE}/attack-trend`);
        const trendData = await trendRes.json();
        const trendValues = trendData.data || [];
        if (trendChart) {
            trendChart.data.labels = trendData.labels || [];
            trendChart.data.datasets[0].data = trendValues;
            trendChart.update();
        }
        setChartEmptyState('trendChart', trendValues.length === 0 || trendValues.every((value) => Number(value) === 0));

        const typesRes = await fetch(`${API_BASE}/attack-types`);
        const typesData = await typesRes.json();
        const distributionValues = typesData.data || [];
        if (distributionChart) {
            distributionChart.data.labels = typesData.labels || [];
            distributionChart.data.datasets[0].data = distributionValues;
            distributionChart.update();
        }
        setChartEmptyState('distributionChart', distributionValues.length === 0 || distributionValues.every((value) => Number(value) === 0));
    } catch (error) {
        console.error('Chart error:', error);
        setChartEmptyState('trendChart', true);
        setChartEmptyState('distributionChart', true);
    }
}

function updateActivity(logs) {
    const list = document.getElementById('activity-list');
    if (!list) return;

    if (!logs || logs.length === 0) {
        list.innerHTML = buildEmptyState('Monitoring active', 'No recent activity has been recorded in the current mode yet.');
        return;
    }

    const activityItems = logs.slice(0, 15).map((log) => {
        const timeAgo = getTimeAgo(log.timestamp);
        const severityColor = {
            CRITICAL: THEME.red,
            HIGH: THEME.red,
            MEDIUM: THEME.amber,
            LOW: THEME.green,
            INFO: THEME.cyan
        }[log.severity] || THEME.muted;

        const typeLabel = {
            attack: 'ATTACK',
            honeypot: 'HONEYPOT',
            mutation: 'MUTATION',
            block: 'BLOCK'
        }[log.type] || 'EVENT';

        return `
            <div class="activity-item" style="padding: 1rem; border-bottom: 1px solid rgba(143, 164, 188, 0.12); display: flex; align-items: center; gap: 1rem;">
                <div style="font-size: 0.72rem; flex-shrink: 0; min-width: 84px; text-align: center; padding: 0.4rem 0.55rem; border-radius: 999px; border: 1px solid rgba(143, 164, 188, 0.18); color: #8fa4bc; font-family: 'IBM Plex Mono', monospace; letter-spacing: 0.08em;">${typeLabel}</div>
                <div style="flex: 1; min-width: 0;">
                    <div style="font-weight: 500; color: #e6edf6; margin-bottom: 0.25rem;">${log.message}</div>
                    <div style="display: flex; align-items: center; gap: 1rem; font-size: 0.875rem;">
                        <span style="color: ${severityColor}; font-weight: 600; padding: 2px 8px; background: ${severityColor}22; border-radius: 4px;">${log.severity}</span>
                        <span style="color: #8fa4bc;">${timeAgo}</span>
                    </div>
                </div>
            </div>
        `;
    }).join('');

    list.innerHTML = activityItems;
}

function getTimeAgo(timestamp) {
    try {
        const now = new Date();
        const time = new Date(timestamp);
        const diffMs = now - time;
        const diffMins = Math.floor(diffMs / 60000);
        const diffHours = Math.floor(diffMins / 60);
        const diffDays = Math.floor(diffHours / 24);

        if (diffMins < 1) return 'Just now';
        if (diffMins < 60) return `${diffMins}m ago`;
        if (diffHours < 24) return `${diffHours}h ago`;
        if (diffDays < 7) return `${diffDays}d ago`;
        return time.toLocaleDateString();
    } catch (e) {
        return 'Unknown';
    }
}

async function loadContainers() {
    const res = await fetch(`${API_BASE}/containers`);
    const containers = await res.json();
    const statsRes = await fetch(`${API_BASE}/container-stats`);
    const stats = await statsRes.json();
    const grid = document.getElementById('containers-grid');
    const runningCountEl = document.getElementById('containers-running-count');
    const coreCountEl = document.getElementById('containers-core-count');
    const honeypotCountEl = document.getElementById('containers-honeypot-count');
    if (!grid) return;

    if (!containers || containers.length === 0) {
        if (runningCountEl) runningCountEl.textContent = '0';
        if (coreCountEl) coreCountEl.textContent = '0';
        if (honeypotCountEl) honeypotCountEl.textContent = '0';
        grid.innerHTML = buildEmptyState('No containers running', 'Container health and runtime metrics appear here when services are available.');
        return;
    }

    const coreContainers = containers.filter((container) => !String(container.type || '').toLowerCase().includes('honeypot'));
    const honeypotContainers = containers.filter((container) => String(container.type || '').toLowerCase().includes('honeypot'));
    if (runningCountEl) runningCountEl.textContent = String(containers.length);
    if (coreCountEl) coreCountEl.textContent = String(coreContainers.length);
    if (honeypotCountEl) honeypotCountEl.textContent = String(honeypotContainers.length);

    grid.innerHTML = containers.map((c) => {
        const stat = stats.find((s) => s.Name && s.Name.includes(c.name)) || {};
        const cpuValue = parsePercent(stat.CPUPerc);
        const memValue = parsePercent(stat.MemPerc);
        const isHoneypot = String(c.type || '').toLowerCase().includes('honeypot');
        return `
            <div class="container-card">
                <div class="container-card-head">
                    <div class="container-meta">
                        <h4>${c.name}</h4>
                        <span class="status-pill ${String(c.status).toLowerCase().includes('up') || String(c.status).toLowerCase().includes('running') ? 'up' : 'down'}">${c.status}</span>
                    </div>
                    <p class="container-card-subtitle">${isHoneypot ? 'Deception-layer service capturing hostile interaction.' : 'Core platform service supporting the dashboard and runtime stack.'}</p>
                </div>
                <div class="container-meta">
                    <span class="type-pill">${c.type || 'service'}</span>
                    <span class="list-pill">Port ${c.port || 'N/A'}</span>
                </div>
                <div class="metric-stack">
                    <div class="metric-row">
                        <div class="metric-head"><span>CPU</span><span>${stat.CPUPerc || 'N/A'}</span></div>
                        <div class="metric-bar"><span style="width:${cpuValue}%"></span></div>
                    </div>
                    <div class="metric-row">
                        <div class="metric-head"><span>Memory</span><span>${stat.MemPerc || 'N/A'}</span></div>
                        <div class="metric-bar"><span style="width:${memValue}%"></span></div>
                    </div>
                    <div class="metric-row">
                        <div class="metric-head"><span>Network</span><span>${stat.NetIO || 'N/A'}</span></div>
                    </div>
                </div>
                <p class="container-id">Container ID: ${c.id}</p>
            </div>
        `;
    }).join('');
}

function parsePercent(value) {
    if (!value) return 0;
    const parsed = parseFloat(String(value).replace('%', ''));
    if (Number.isNaN(parsed)) return 0;
    return Math.min(100, Math.max(0, parsed));
}

async function loadNetwork() {
    const res = await fetch(`${API_BASE}/blocked-ips`);
    const ips = await res.json();
    const blockedCountEl = document.getElementById('network-blocked-count');
    const list = document.getElementById('blocked-ips-list');
    if (!list) return;
    if (blockedCountEl) blockedCountEl.textContent = String((ips || []).length);

    if (!ips || ips.length === 0) {
        list.innerHTML = buildEmptyState('No blocked IPs', 'No malicious traffic has crossed the active block threshold yet.');
    } else {
        list.innerHTML = ips.map((item) => `
            <div class="network-row">
                <div class="timeline-row">
                    <div class="timeline-main">
                        <div class="timeline-title">
                            <span class="timeline-label">BLOCK</span>
                            <span class="timeline-ip">${item.ip}</span>
                            <span class="timeline-type">- active response</span>
                        </div>
                        <small class="timeline-time" style="padding-left:0; margin-top:0.45rem;">${item.reason}</small>
                    </div>
                    <span class="timeline-status">${new Date(item.blocked_at || item.time).toLocaleString()}</span>
                </div>
            </div>
        `).join('');
    }

    const rulesRes = await fetch(`${API_BASE}/firewall-rules`);
    const rules = await rulesRes.json();
    const rulesCountEl = document.getElementById('network-rules-count');
    const rulesDiv = document.getElementById('firewall-rules');
    if (!rulesDiv) return;
    if (rulesCountEl) rulesCountEl.textContent = String((rules || []).length);

    if (!rules || rules.length === 0) {
        rulesDiv.innerHTML = buildEmptyState('No firewall rules', 'System is currently secure and no active defense rules are required.');
    } else {
        rulesDiv.innerHTML = rules.map((rule) => `
            <div class="network-row">
                <div class="timeline-row">
                    <div class="timeline-main">
                        <div class="timeline-title">
                            <span class="timeline-label">${rule.action}</span>
                            <span class="timeline-ip">${rule.ip}</span>
                            <span class="timeline-type">- ${rule.reason}</span>
                        </div>
                        <small class="timeline-time" style="padding-left:0; margin-top:0.45rem;">Active firewall response</small>
                    </div>
                    <span class="timeline-status">${new Date(rule.timestamp).toLocaleString()}</span>
                </div>
            </div>
        `).join('');
    }
}

async function loadThreatIntel() {
    const res = await fetch(`${API_BASE}/threat-intel`);
    const intel = await res.json();
    const actorCountEl = document.getElementById('threat-actor-count');
    const dominantSourceEl = document.getElementById('threat-dominant-source');
    const timelineCountEl = document.getElementById('threat-timeline-count');

    const topList = document.getElementById('top-attackers');
    if (topList) {
        if (intel.top_threats && intel.top_threats.length > 0) {
            const maxCount = Math.max(...intel.top_threats.map((t) => t.count || 0), 1);
            if (actorCountEl) actorCountEl.textContent = String(intel.top_threats.length);
            if (dominantSourceEl) dominantSourceEl.textContent = formatThreatIp(intel.top_threats[0].ip);
            topList.innerHTML = intel.top_threats.map((t, i) => `
                <div class="threat-list-item">
                    <div class="attacker-row">
                        <div class="attacker-head">
                            <div class="attacker-main">
                                <span class="attacker-rank">#${i + 1}</span>
                                <div class="attacker-ip-block">
                                    <span class="attacker-ip">${formatThreatIp(t.ip)}</span>
                                    <span class="attacker-meta">Observed hostile source</span>
                                </div>
                            </div>
                            <span class="attacker-count">${t.count}</span>
                        </div>
                        <div class="attacker-bar">
                            <span style="width:${Math.max(10, Math.round((t.count / maxCount) * 100))}%"></span>
                        </div>
                    </div>
                </div>
            `).join('');
        } else {
            if (actorCountEl) actorCountEl.textContent = '0';
            if (dominantSourceEl) dominantSourceEl.textContent = 'None';
            topList.innerHTML = buildEmptyState('No top attackers yet', 'Attacker ranking will appear when the active mode records repeated hostile activity.');
        }
    }

    const timelineRes = await fetch(`${API_BASE}/attack-timeline`);
    const timeline = await timelineRes.json();
    if (timelineCountEl) timelineCountEl.textContent = String((timeline || []).length);
    const timelineDiv = document.getElementById('attack-timeline-list');
    if (!timelineDiv) return;

    if (!timeline || timeline.length === 0) {
        timelineDiv.innerHTML = buildEmptyState('No timeline events yet', 'Threat events will appear here as they are detected in the current mode.');
    } else {
        timelineDiv.innerHTML = timeline.slice(0, 20).map((event) => {
            const label = event.attack_type.includes('Brute') ? 'BRUTE' :
                event.attack_type.includes('Port') ? 'SCAN' :
                event.attack_type.includes('Honeypot') ? 'HNY' : 'ALERT';
            return `
                <div class="threat-list-item timeline-item">
                <div class="timeline-row">
                    <div class="timeline-main">
                        <div class="timeline-title">
                            <span class="timeline-label">${label}</span>
                            <span class="timeline-ip">${formatThreatIp(event.ip)}</span>
                                <span class="timeline-type">- ${event.attack_type}</span>
                            </div>
                        </div>
                        <span class="timeline-status">${event.status.toUpperCase()}</span>
                    </div>
                    <small class="timeline-time">${new Date(event.timestamp).toLocaleString()}</small>
                </div>
            `;
        }).join('');
    }
}

function formatThreatIp(ip) {
    if (!ip) return 'Unknown';
    if (ip === '127.0.0.1' || ip === '::1' || ip === 'localhost') return 'LOCAL / TEST';
    return ip;
}

async function loadSettings() {
    const res = await fetch(`${API_BASE}/config`);
    const config = await res.json();
    const accessRole = document.getElementById('settings-access-role');
    const accessCopy = document.getElementById('settings-access-copy');

    document.getElementById('adaptive-mode').checked = config.adaptive_mode;
    document.getElementById('auto-mutation').checked = config.auto_mutation;
    document.getElementById('adaptive-mode').onchange = () => toggleSetting('adaptive_mode');
    document.getElementById('auto-mutation').onchange = () => toggleSetting('auto_mutation');
    if (accessRole) accessRole.textContent = isAdminUser() ? 'Admin' : 'Viewer';
    if (accessCopy) {
        accessCopy.textContent = isAdminUser()
            ? 'Full control over settings, report actions, and mode switching is enabled.'
            : 'Read-only monitoring access is active. Sensitive settings and mode changes are restricted.';
    }
    updateModeDisplay();
}

async function loadReports() {
    const status = document.getElementById('report-status');
    const reportsList = document.getElementById('reports-list');
    const reportsCurrentMode = document.getElementById('reports-current-mode');
    const reportsModeCopy = document.getElementById('reports-mode-copy');
    const reportsTotalCount = document.getElementById('reports-total-count');
    const reportsAccessLevel = document.getElementById('reports-access-level');
    const reportsAccessCopy = document.getElementById('reports-access-copy');
    const reportsListMeta = document.getElementById('reports-list-meta');
    const generateReportButton = document.getElementById('generate-report-button');
    if (!status || !reportsList) return;

    status.textContent = '';
    status.style.background = 'transparent';
    status.style.color = THEME.muted;

    if (reportsCurrentMode) reportsCurrentMode.textContent = String(currentMode || 'demo').toUpperCase();
    if (reportsModeCopy) {
        reportsModeCopy.textContent = currentMode === 'real'
            ? 'Real defense exports include only live runtime records.'
            : 'Demo exports include simulated incident and defense activity.';
    }
    if (reportsAccessLevel) reportsAccessLevel.textContent = isAdminUser() ? 'Admin' : 'Viewer';
    if (reportsAccessCopy) {
        reportsAccessCopy.textContent = isAdminUser()
            ? 'Full report generation, download, and deletion access.'
            : 'Download-only access. Report creation and deletion are restricted.';
    }
    if (generateReportButton) {
        generateReportButton.disabled = !isAdminUser();
        generateReportButton.title = isAdminUser() ? '' : 'Viewer accounts cannot generate reports';
    }

    try {
        const res = await fetch(`${API_BASE}/reports`, {
            credentials: 'same-origin',
            cache: 'no-store'
        });
        const data = await res.json();
        const reports = data.reports || [];
        if (reportsTotalCount) reportsTotalCount.textContent = String(reports.length);
        if (reportsListMeta) {
            reportsListMeta.textContent = reports.length === 0
                ? 'No stored exports'
                : `${reports.length} report${reports.length === 1 ? '' : 's'} available`;
        }

        if (reports.length === 0) {
            reportsList.innerHTML = buildEmptyState('No incident reports yet', 'Generate a report to export current incident data for the active mode.');
            return;
        }

        reportsList.innerHTML = reports.map((report) => `
            <div class="report-row">
                <div class="report-row-head">
                    <div class="report-row-main">
                        <div class="report-row-title">${report.filename}</div>
                        <div class="report-row-meta">
                        <span class="mode-pill ${report.mode === 'demo' ? 'demo' : 'real'}">${String(report.mode || 'unknown').toUpperCase()}</span>
                            <span>${new Date(report.created_at).toLocaleString()}</span>
                            <span>${Math.max(1, Math.round((report.size_bytes || 0) / 1024))} KB</span>
                        </div>
                    </div>
                    <div class="report-row-actions">
                        <a href="${report.download_url}" download class="test-button download-button" style="text-decoration: none;">Download</a>
                    ${isAdminUser() ? `<button class="test-button secondary delete-button" type="button" onclick="deleteReport('${report.filename}')">Delete</button>` : ''}
                    </div>
                </div>
                <div class="report-row-note">
                    ${report.mode === 'real'
                        ? 'Real mode report containing live runtime incidents, responses, and current defense state.'
                        : 'Demo mode report containing simulated attack activity and presentation-safe defense data.'}
                </div>
            </div>
        `).join('');
    } catch (error) {
        console.error('Reports load error:', error);
        if (reportsTotalCount) reportsTotalCount.textContent = '0';
        if (reportsListMeta) reportsListMeta.textContent = 'Unable to load';
        reportsList.innerHTML = buildEmptyState('Unable to load reports', 'Please refresh the dashboard and try again.');
    }
}

function toggleSetting(key) {
    if (!isAdminUser()) return;
    fetch(`${API_BASE}/config/toggle/${key}`, { method: 'POST' })
        .then((res) => res.json())
        .then((data) => console.log(`${key} = ${data.value}`));
}

async function generateReport() {
    if (!isAdminUser()) return;
    const status = document.getElementById('report-status');
    if (!status) return;

    status.textContent = 'Generating report...';
    status.style.background = 'rgba(243, 182, 63, 0.12)';
    status.style.color = THEME.amber;

    try {
        const res = await fetch(`${API_BASE}/report/generate`, {
            method: 'POST',
            credentials: 'same-origin'
        });
        const data = await res.json();

        if (data.success) {
            status.innerHTML = `Report generated successfully. <a href="${data.download_url}" download style="color: #3fb6ff;">Download ${data.filename}</a>`;
            status.style.background = 'rgba(51, 209, 122, 0.12)';
            status.style.color = THEME.green;
            await loadReports();
            return;
        }

        status.textContent = data.error || 'Report generation failed';
        status.style.background = 'rgba(255, 93, 115, 0.12)';
        status.style.color = THEME.red;
    } catch (error) {
        console.error('Report generation error:', error);
        status.textContent = 'Report generation failed';
        status.style.background = 'rgba(255, 93, 115, 0.12)';
        status.style.color = THEME.red;
    }
}

async function deleteReport(filename) {
    if (!isAdminUser()) return;

    const status = document.getElementById('report-status');
    if (!filename) return;
    if (!window.confirm(`Delete report ${filename}?`)) return;

    try {
        const res = await fetch(`${API_BASE}/report/delete`, {
            method: 'POST',
            credentials: 'same-origin',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ filename })
        });
        const data = await res.json();

        if (data.success) {
            if (status) {
                status.textContent = `Deleted report: ${filename}`;
                status.style.background = 'rgba(51, 209, 122, 0.12)';
                status.style.color = THEME.green;
            }
            await loadReports();
            return;
        }

        if (status) {
            status.textContent = data.error || 'Report delete failed';
            status.style.background = 'rgba(255, 93, 115, 0.12)';
            status.style.color = THEME.red;
        }
    } catch (error) {
        console.error('Report delete error:', error);
        if (status) {
            status.textContent = 'Report delete failed';
            status.style.background = 'rgba(255, 93, 115, 0.12)';
            status.style.color = THEME.red;
        }
    }
}

async function generateTestData() {
    if (!isAdminUser()) return;
    try {
        const res = await fetch(`${API_BASE}/test/generate-attacks`, { method: 'POST' });
        const data = await res.json();
        if (data.success) {
            alert(`Generated ${data.count} test attacks`);
            fetchStatus();
            updateGlobe();
        }
    } catch (error) {
        console.error('Test data error:', error);
    }
}

function startAutoUpdate() {
    fetchStatus();
    updateInterval = setInterval(() => {
        if (document.hidden) return;

        if (activeView === 'overview') {
            fetchStatus();
        } else if (activeView === 'containers') {
            loadContainers();
        } else if (activeView === 'network') {
            loadNetwork();
        } else if (activeView === 'threat') {
            loadThreatIntel();
        }
    }, 15000);
}
