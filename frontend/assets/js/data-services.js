/**
 * DATA SERVICES WITH HARD MODE ISOLATION
 * NO CROSS-CONTAMINATION ALLOWED
 */

class RealDataService {
    constructor() {
        this.name = 'REAL_DATA_SERVICE';
    }

    async getStatus() {
        const response = await fetch('/api/status');
        const data = await response.json();
        
        // ONLY return real mode data
        if (data.mode !== 'real') {
            return this.getEmptyStatus();
        }
        
        return {
            risk_score: data.risk_score || 0,
            active_threats: data.active_threats || 0,
            threat_level: data.threat_level || 'LOW',
            blocked_ips: data.blocked_ips || 0,
            mutations: data.mutations || 0,
            honeypot_hits: data.honeypot_hits || 0,
            active_containers: data.active_containers || 0,
            mode: 'real'
        };
    }

    async getAttacks() {
        const response = await fetch('/api/attacks');
        const data = await response.json();
        
        // Filter ONLY real attacks
        return data.filter(attack => 
            attack.mode === 'real' || 
            attack.source === 'real' ||
            attack.attack_type === 'honeypot_interaction'
        );
    }

    async getBlockedIPs() {
        const response = await fetch('/api/blocked-ips');
        const data = await response.json();
        
        // Return only real blocked IPs (no demo IPs)
        return data.filter(ip => !this.isDemoIP(ip.ip));
    }

    async getAttackTrend() {
        const attacks = await this.getAttacks();
        
        if (attacks.length === 0) {
            // Return EMPTY trend data
            return {
                labels: this.getLast24Hours(),
                data: new Array(24).fill(0) // All zeros
            };
        }
        
        // Calculate real trend from real attacks
        return this.calculateRealTrend(attacks);
    }

    async getAttackTypes() {
        const attacks = await this.getAttacks();
        
        if (attacks.length === 0) {
            return { labels: [], data: [] };
        }
        
        const types = {};
        attacks.forEach(attack => {
            types[attack.attack_type] = (types[attack.attack_type] || 0) + 1;
        });
        
        return {
            labels: Object.keys(types),
            data: Object.values(types)
        };
    }

    async getThreatGlobe() {
        const attacks = await this.getAttacks();
        
        if (attacks.length === 0) {
            return []; // Empty globe
        }
        
        // Return only real threat markers
        return attacks.map(attack => ({
            lat: attack.latitude || 0,
            lng: attack.longitude || 0,
            ip: attack.source_ip,
            country: attack.geo_country || 'Unknown',
            attack_type: attack.attack_type,
            severity: attack.severity,
            timestamp: attack.created_at
        }));
    }

    async getRecentActivity() {
        const attacks = await this.getAttacks();
        
        if (attacks.length === 0) {
            return [];
        }
        
        return attacks.slice(-20).map(attack => ({
            type: 'attack',
            message: `${attack.attack_type.replace('_', ' ').toUpperCase()} from ${attack.source_ip}`,
            severity: attack.severity,
            timestamp: attack.created_at
        }));
    }

    getEmptyStatus() {
        return {
            risk_score: 0,
            active_threats: 0,
            threat_level: 'LOW',
            blocked_ips: 0,
            mutations: 0,
            honeypot_hits: 0,
            active_containers: 4, // Real containers still running
            mode: 'real'
        };
    }

    isDemoIP(ip) {
        const demoIPs = [
            '45.142.212.61', '185.220.101.32', '103.253.145.28',
            '91.219.237.244', '194.67.93.18', '177.54.144.66',
            '23.129.64.218' // Remove this fake IP
        ];
        return demoIPs.includes(ip);
    }

    getLast24Hours() {
        const hours = [];
        for (let i = 23; i >= 0; i--) {
            const date = new Date();
            date.setHours(date.getHours() - i);
            hours.push(date.getHours().toString().padStart(2, '0') + ':00');
        }
        return hours;
    }

    calculateRealTrend(attacks) {
        const hours = this.getLast24Hours();
        const data = new Array(24).fill(0);
        
        attacks.forEach(attack => {
            const attackTime = new Date(attack.created_at);
            const hour = attackTime.getHours();
            const index = hours.findIndex(h => h.startsWith(hour.toString().padStart(2, '0')));
            if (index !== -1) {
                data[index]++;
            }
        });
        
        return { labels: hours, data };
    }
}

class DemoDataService {
    constructor() {
        this.name = 'DEMO_DATA_SERVICE';
    }

    async getStatus() {
        const response = await fetch('/api/status');
        const data = await response.json();
        
        // Return demo data as-is
        return data;
    }

    async getAttacks() {
        const response = await fetch('/api/attacks');
        const data = await response.json();
        
        // Return all demo attacks
        return data.filter(attack => 
            !attack.mode || 
            attack.mode === 'demo' || 
            attack.source === 'demo'
        );
    }

    async getBlockedIPs() {
        const response = await fetch('/api/blocked-ips');
        return await response.json();
    }

    async getAttackTrend() {
        const response = await fetch('/api/attack-trend');
        return await response.json();
    }

    async getAttackTypes() {
        const response = await fetch('/api/attack-types');
        return await response.json();
    }

    async getThreatGlobe() {
        const response = await fetch('/api/threat-globe');
        return await response.json();
    }

    async getRecentActivity() {
        const response = await fetch('/api/recent-activity');
        return await response.json();
    }
}

/**
 * DATA SERVICE FACTORY
 * Returns the correct service based on current mode
 */
class DataServiceFactory {
    static getService() {
        if (!window.modeController) {
            console.error('Mode controller not initialized!');
            return new DemoDataService();
        }

        const mode = window.modeController.getCurrentMode();
        
        if (mode === 'real') {
            console.log('🛡️ Using REAL DATA SERVICE');
            return new RealDataService();
        } else {
            console.log('🎭 Using DEMO DATA SERVICE');
            return new DemoDataService();
        }
    }
}

// Export for global use
window.DataServiceFactory = DataServiceFactory;