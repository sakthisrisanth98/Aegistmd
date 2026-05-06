/**
 * API Utility Module
 * Centralized API communication for AegisMTD frontend
 */

class APIClient {
    constructor(baseURL = '') {
        this.baseURL = baseURL;
        this.defaultHeaders = {
            'Content-Type': 'application/json'
        };
    }

    async request(endpoint, options = {}) {
        const url = `${this.baseURL}${endpoint}`;
        const config = {
            headers: { ...this.defaultHeaders, ...options.headers },
            ...options
        };

        try {
            const response = await fetch(url, config);
            
            if (!response.ok) {
                throw new Error(`HTTP ${response.status}: ${response.statusText}`);
            }

            const contentType = response.headers.get('content-type');
            if (contentType && contentType.includes('application/json')) {
                return await response.json();
            }
            
            return await response.text();
        } catch (error) {
            console.error(`API request failed: ${endpoint}`, error);
            throw error;
        }
    }

    // GET requests
    async get(endpoint) {
        return this.request(endpoint, { method: 'GET' });
    }

    // POST requests
    async post(endpoint, data = null) {
        const options = { method: 'POST' };
        if (data) {
            options.body = JSON.stringify(data);
        }
        return this.request(endpoint, options);
    }

    // PUT requests
    async put(endpoint, data) {
        return this.request(endpoint, {
            method: 'PUT',
            body: JSON.stringify(data)
        });
    }

    // DELETE requests
    async delete(endpoint) {
        return this.request(endpoint, { method: 'DELETE' });
    }

    // Platform Status
    async getStatus() {
        return this.get('/api/status');
    }

    // Mode Management
    async getCurrentMode() {
        return this.get('/api/mode/current');
    }

    async switchMode(mode) {
        return this.post('/api/mode', { mode });
    }

    async getSettings() {
        return this.get('/api/settings');
    }

    async updateSettings(settings) {
        return this.post('/api/settings', settings);
    }

    // Dashboard Data
    async getDashboardSummary() {
        try {
            return await this.get('/api/dashboard/summary');
        } catch (err) {
            console.warn('Warning: /api/dashboard/summary failed, falling back to /api/summary', err);
            return this.get('/api/summary');
        }
    }

    async getThreatGlobe() {
        return this.get('/api/threat-globe');
    }

    async getRecentActivity() {
        return this.get('/api/recent-activity');
    }

    async getAttackTrend() {
        return this.get('/api/attack-trend');
    }

    async getAttackTypes() {
        return this.get('/api/attack-types');
    }

    async getTopAttackers() {
        return this.get('/api/dashboard/top-attackers');
    }

    async getContainerStatus() {
        return this.get('/api/containers');
    }

    async getContainerStats() {
        return this.get('/api/container-stats');
    }

    // Attack Management
    async getAttacks(params = {}) {
        const queryString = new URLSearchParams(params).toString();
        return this.get(`/api/attacks${queryString ? '?' + queryString : ''}`);
    }

    async getAttack(id) {
        return this.get(`/api/attacks/${id}`);
    }

    // Firewall Management
    async getBlockedIPs() {
        return this.get('/api/firewall/blocked');
    }

    async blockIP(ip, reason, duration = null) {
        return this.post('/api/firewall/block', { ip, reason, duration });
    }

    async unblockIP(ip) {
        return this.post('/api/firewall/unblock', { ip });
    }

    async getFirewallRules() {
        return this.get('/api/firewall-rules');
    }

    // Incident Management
    async getIncidents() {
        return this.get('/api/incidents');
    }

    async getIncident(id) {
        return this.get(`/api/incidents/${id}`);
    }

    async createIncident(incident) {
        return this.post('/api/incidents', incident);
    }

    async updateIncident(id, updates) {
        return this.put(`/api/incidents/${id}`, updates);
    }

    // Demo Mode
    async initializeDemo() {
        return this.post('/api/demo/initialize');
    }

    async resetDemo() {
        return this.post('/api/demo/reset');
    }

    async generateTestAttacks() {
        return this.post('/api/test/generate-attacks');
    }

    // Reports
    async generateReport(type = 'summary') {
        return this.post('/api/report/generate', { type });
    }

    async exportLogs() {
        return this.get('/api/logs/export');
    }

    // Threat Intelligence
    async getThreatIntel() {
        try {
            return await this.get('/api/threat-intel');
        } catch (err) {
            console.warn('Threat intel endpoint unavailable, falling back to dashboard/top-attackers', err);
            const fallback = await this.get('/api/dashboard/top-attackers');
            return {
                top_threats: fallback.top_threats || [],
                total_threats: fallback.total_threats || 0
            };
        }
    }

    // Honeypot Data
    async getHoneypotSessions() {
        try {
            return await this.get('/api/dashboard/honeypot-sessions');
        } catch (err) {
            console.warn('Honeypot sessions endpoint failed, trying alternative');
            try {
                return await this.get('/api/honeypot/sessions');
            } catch (err2) {
                console.warn('Both honeypot endpoints failed, returning empty array');
                return [];
            }
        }
    }

    // Mutations
    async getMutations() {
        return this.get('/api/dashboard/mutations');
    }

    // System Health
    async getHealthCheck() {
        return this.get('/api/health');
    }
}

// Create global API client instance
const api = new APIClient();

// Export for use in other modules
if (typeof module !== 'undefined' && module.exports) {
    module.exports = { APIClient, api };
} else {
    window.api = api;
    window.APIClient = APIClient;
}