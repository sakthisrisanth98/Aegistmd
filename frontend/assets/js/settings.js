/**
 * Settings Page JavaScript
 * Handles mode switching and configuration
 */

class SettingsManager {
    constructor() {
        this.currentSettings = {};
        this.init();
    }

    async init() {
        await this.loadCurrentSettings();
        this.setupEventListeners();
        this.updateUI();
    }

    async loadCurrentSettings() {
        try {
            // Load current mode from mode controller
            const modeResponse = await fetch('/api/mode/current');
            const modeData = await modeResponse.json();
            
            // Load other settings
            const settingsResponse = await fetch('/api/settings');
            let settingsData = {};
            if (settingsResponse.ok) {
                settingsData = await settingsResponse.json();
            }
            
            // Merge mode and other settings
            this.currentSettings = {
                ...this.getDefaultSettings(),
                ...settingsData,
                current_mode: modeData.current_mode || 'demo'
            };
            
            console.log('Loaded settings:', this.currentSettings);
        } catch (error) {
            console.error('Error loading settings:', error);
            this.currentSettings = this.getDefaultSettings();
        }
    }

    getDefaultSettings() {
        return {
            current_mode: 'demo',
            demo_enabled: true,
            real_mode_enabled: true,
            live_updates_enabled: true,
            deception_enabled: true,
            firewall_enabled: true,
            mtd_enabled: true
        };
    }

    setupEventListeners() {
        // Mode selection
        document.getElementById('demoMode').addEventListener('change', () => {
            if (document.getElementById('demoMode').checked) {
                this.selectMode('demo');
            }
        });

        document.getElementById('realMode').addEventListener('change', () => {
            if (document.getElementById('realMode').checked) {
                this.selectMode('real');
            }
        });

        // Save settings button
        document.getElementById('saveSettings').addEventListener('click', () => {
            this.saveSettings();
        });

        // Reset demo button
        document.getElementById('resetDemo').addEventListener('click', () => {
            this.resetDemoData();
        });

        // Export logs button
        document.getElementById('exportLogs').addEventListener('click', () => {
            this.exportLogs();
        });

        // Feature toggles
        const toggles = ['deceptionEnabled', 'firewallEnabled', 'mtdEnabled', 'liveUpdatesEnabled'];
        toggles.forEach(toggleId => {
            document.getElementById(toggleId).addEventListener('change', () => {
                this.updateFeatureSettings();
            });
        });
    }

    selectMode(mode) {
        this.currentSettings.current_mode = mode;
        this.updateModeDisplay();
        this.showStatusMessage(`Selected ${mode.toUpperCase()} mode`, 'info');
    }

    updateUI() {
        this.updateModeDisplay();
        this.updateModeSelection();
        this.updateFeatureToggles();
    }

    updateModeDisplay() {
        const modeIndicator = document.getElementById('modeIndicator');
        const modeBadge = document.getElementById('modeBadge');
        const modeDescription = document.getElementById('modeDescription');

        if (this.currentSettings.current_mode === 'demo') {
            if (modeBadge) {
                modeBadge.textContent = 'DEMO MODE ACTIVE';
                modeBadge.className = 'mode-badge demo-mode';
            }
            if (modeDescription) {
                modeDescription.textContent = 'Safe simulation environment for presentations and testing';
            }
            if (modeIndicator) {
                modeIndicator.className = 'mode-indicator demo-active';
            }
        } else {
            if (modeBadge) {
                modeBadge.textContent = 'REAL MODE ACTIVE';
                modeBadge.className = 'mode-badge real-mode';
            }
            if (modeDescription) {
                modeDescription.textContent = 'Live attack detection and response system';
            }
            if (modeIndicator) {
                modeIndicator.className = 'mode-indicator real-active';
            }
        }
    }

    updateModeSelection() {
        if (this.currentSettings.current_mode === 'demo') {
            document.getElementById('demoMode').checked = true;
            document.getElementById('demoModeOption').classList.add('selected');
            document.getElementById('realModeOption').classList.remove('selected');
        } else {
            document.getElementById('realMode').checked = true;
            document.getElementById('realModeOption').classList.add('selected');
            document.getElementById('demoModeOption').classList.remove('selected');
        }
    }

    updateFeatureToggles() {
        document.getElementById('deceptionEnabled').checked = this.currentSettings.deception_enabled;
        document.getElementById('firewallEnabled').checked = this.currentSettings.firewall_enabled;
        document.getElementById('mtdEnabled').checked = this.currentSettings.mtd_enabled;
        document.getElementById('liveUpdatesEnabled').checked = this.currentSettings.live_updates_enabled;
    }

    updateFeatureSettings() {
        this.currentSettings.deception_enabled = document.getElementById('deceptionEnabled').checked;
        this.currentSettings.firewall_enabled = document.getElementById('firewallEnabled').checked;
        this.currentSettings.mtd_enabled = document.getElementById('mtdEnabled').checked;
        this.currentSettings.live_updates_enabled = document.getElementById('liveUpdatesEnabled').checked;
    }

    async saveSettings() {
        try {
            // Show immediate UI feedback
            this.updateModeDisplay();
            this.showStatusMessage('Switching mode...', 'info');

            // Fast mode switch - use settings endpoint directly
            const newMode = this.currentSettings.current_mode;
            
            const response = await fetch('/api/settings', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    current_mode: newMode,
                    deception_enabled: this.currentSettings.deception_enabled,
                    firewall_enabled: this.currentSettings.firewall_enabled,
                    mtd_enabled: this.currentSettings.mtd_enabled,
                    live_updates_enabled: this.currentSettings.live_updates_enabled
                })
            });

            if (!response.ok) {
                throw new Error('Failed to save settings');
            }
            
            const result = await response.json();
            console.log('Settings saved:', result);
            
            // Show success immediately
            this.showStatusMessage(`Switched to ${newMode.toUpperCase()} mode successfully!`, 'success');
            
            // Update dashboard if it exists
            if (window.parent && window.parent.fetchStatus) {
                setTimeout(() => window.parent.fetchStatus(), 500);
            }
            
            // Trigger dashboard refresh via postMessage
            window.postMessage({ type: 'MODE_CHANGED', mode: newMode }, '*');
        } catch (error) {
            console.error('Error saving settings:', error);
            this.showStatusMessage('Failed to save settings: ' + error.message, 'error');
        }
    }

    async resetDemoData() {
        if (!confirm('Are you sure you want to reset all demo data? This will clear all simulated attacks and start fresh.')) {
            return;
        }

        try {
            this.showStatusMessage('Resetting demo data...', 'info');

            const response = await fetch('/api/demo/reset', {
                method: 'POST'
            });

            if (response.ok) {
                this.showStatusMessage('Demo data reset successfully!', 'success');
            } else {
                throw new Error('Failed to reset demo data');
            }
        } catch (error) {
            console.error('Error resetting demo data:', error);
            this.showStatusMessage('Failed to reset demo data', 'error');
        }
    }

    async exportLogs() {
        try {
            this.showStatusMessage('Exporting logs...', 'info');

            const response = await fetch('/api/logs/export');
            
            if (response.ok) {
                const blob = await response.blob();
                const url = window.URL.createObjectURL(blob);
                const a = document.createElement('a');
                a.href = url;
                a.download = `aegis_logs_${new Date().toISOString().split('T')[0]}.json`;
                document.body.appendChild(a);
                a.click();
                document.body.removeChild(a);
                window.URL.revokeObjectURL(url);
                
                this.showStatusMessage('Logs exported successfully!', 'success');
            } else {
                throw new Error('Failed to export logs');
            }
        } catch (error) {
            console.error('Error exporting logs:', error);
            this.showStatusMessage('Failed to export logs', 'error');
        }
    }

    showStatusMessage(message, type) {
        const statusElement = document.getElementById('statusMessage');
        statusElement.textContent = message;
        statusElement.className = `status-message ${type}`;
        statusElement.style.display = 'block';

        // Auto-hide after 5 seconds
        setTimeout(() => {
            statusElement.style.display = 'none';
        }, 5000);
    }
}

// Initialize settings manager when page loads
document.addEventListener('DOMContentLoaded', () => {
    new SettingsManager();
});