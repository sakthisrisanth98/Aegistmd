// Dashboard Logic with Real Mode Support
let currentMode = 'demo';
let updateInterval;

// Initialize dashboard
document.addEventListener('DOMContentLoaded', function() {
    loadCurrentMode();
    updateDashboard();
    setInterval(updateDashboard, 5000);
    
    // Listen for mode changes
    window.addEventListener('message', (event) => {
        if (event.data.type === 'MODE_CHANGED') {
            currentMode = event.data.mode;
            updateModeDisplay();
            updateDashboard();
        }
    });
});

async function loadCurrentMode() {
    try {
        const response = await fetch('/api/mode/current');
        const data = await response.json();
        currentMode = data.current_mode || 'demo';
        updateModeDisplay();
    } catch (error) {
        console.error('Failed to load current mode:', error);
    }
}

function updateModeDisplay() {
    const modeIndicator = document.getElementById('modeIndicator');
    const modeText = document.querySelector('.mode-text');
    
    if (modeIndicator) {
        if (currentMode === 'real') {
            modeIndicator.innerHTML = '<span class="mode-icon">🛡️</span><span class="mode-text">REAL MODE</span>';
            modeIndicator.className = 'mode-indicator real-mode';
        } else {
            modeIndicator.innerHTML = '<span class="mode-icon">🎭</span><span class="mode-text">DEMO MODE</span>';
            modeIndicator.className = 'mode-indicator demo-mode';
        }
    }
}

async function updateDashboard() {
    try {
        // Update system metrics
        updateMetrics();
        
        // Update attack table based on current mode
        await updateAttackTable();
        
        // Update charts
        await updateCharts();
        
    } catch (error) {
        console.error('Dashboard update error:', error);
    }
}

function updateMetrics() {
    const cpuUsage = Math.floor(Math.random() * 30) + 40;
    const memoryUsage = Math.floor(Math.random() * 20) + 55;
    const networkUsage = Math.floor(Math.random() * 40) + 60;
    
    const cpuEl = document.getElementById('cpu-usage');
    const memoryEl = document.getElementById('memory-usage');
    const networkEl = document.getElementById('network-usage');
    
    if (cpuEl) cpuEl.textContent = cpuUsage + '%';
    if (memoryEl) memoryEl.textContent = memoryUsage + '%';
    if (networkEl) networkEl.textContent = networkUsage + '%';
}

async function updateAttackTable() {
    try {
        let attackData = [];
        
        if (currentMode === 'real') {
            // For real mode, get real attacks and honeypot data
            const [attacksRes, honeypotRes, blockedRes] = await Promise.all([
                fetch('/api/attacks'),
                fetch('/api/honeypot/sessions'),
                fetch('/api/blocked-ips')
            ]);
            
            if (attacksRes.ok) {
                const attacks = await attacksRes.json();
                attackData = attacks.filter(attack => attack.mode === 'real' || attack.source === 'real');
            }
            
            // Add honeypot interactions as attacks
            if (honeypotRes.ok) {
                const honeypot = await honeypotRes.json();
                honeypot.forEach(session => {
                    attackData.push({
                        timestamp: session.last_seen,
                        source_ip: session.source_ip,
                        attack_type: `honeypot_${session.session_type}`,
                        status: 'detected'
                    });
                });
            }
            
        } else {
            // Demo mode - get demo attacks
            const response = await fetch('/api/attacks');
            if (response.ok) {
                const attacks = await response.json();
                attackData = attacks.filter(attack => !attack.mode || attack.mode === 'demo');
            }
        }
        
        // Update attack table
        const tbody = document.getElementById('attacks-table');
        if (tbody) {
            if (attackData.length === 0) {
                tbody.innerHTML = `<tr><td colspan=\"4\" style=\"text-align: center; padding: 2rem; color: #64748b;\">
                    ${currentMode === 'real' ? 'No real attacks detected yet' : 'No demo attacks available'}
                </td></tr>`;
            } else {
                tbody.innerHTML = '';
                attackData.slice(-10).forEach(attack => {
                    const row = tbody.insertRow();
                    row.innerHTML = `
                        <td>${new Date(attack.timestamp).toLocaleTimeString()}</td>
                        <td>${attack.source_ip}</td>
                        <td>${attack.attack_type.replace('_', ' ').toUpperCase()}</td>
                        <td><span class=\"status ${attack.status}\">${attack.status.toUpperCase()}</span></td>
                    `;
                });
            }
        }
        
    } catch (error) {
        console.error('Attack table update error:', error);
    }
}

async function updateCharts() {
    try {
        // Update attack trend chart
        const trendResponse = await fetch('/api/attack-trend');
        if (trendResponse.ok) {
            const trendData = await trendResponse.json();
            // Update chart if it exists
            if (window.trendChart) {
                window.trendChart.data.labels = trendData.labels;
                window.trendChart.data.datasets[0].data = trendData.data;
                window.trendChart.update();
            }
        }
        
        // Update attack types chart
        const typesResponse = await fetch('/api/attack-types');
        if (typesResponse.ok) {
            const typesData = await typesResponse.json();
            // Update chart if it exists
            if (window.distributionChart) {
                window.distributionChart.data.labels = typesData.labels;
                window.distributionChart.data.datasets[0].data = typesData.data;
                window.distributionChart.update();
            }
        }
        
    } catch (error) {
        console.error('Charts update error:', error);
    }
}

// Initialize demo mode if needed
async function initializeDemo() {
    try {
        const response = await fetch('/api/demo/initialize', { method: 'POST' });
        const data = await response.json();
        if (data.success) {
            alert(`Demo initialized: ${data.attacks} attacks, ${data.blocked_ips} blocked IPs`);
            updateDashboard();
        }
    } catch (error) {
        console.error('Demo initialization error:', error);
    }
}

// Generate test attacks for real mode testing
async function generateTestAttacks() {
    try {
        const response = await fetch('/api/test/generate-attacks', { method: 'POST' });
        const data = await response.json();
        if (data.success) {
            alert(`Generated ${data.count} test attacks`);
            updateDashboard();
        }
    } catch (error) {
        console.error('Test attack generation error:', error);
    }
}

// Export functions for global access
window.initializeDemo = initializeDemo;
window.generateTestAttacks = generateTestAttacks;