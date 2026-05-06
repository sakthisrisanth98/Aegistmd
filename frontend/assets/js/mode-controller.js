/**
 * HARD MODE ISOLATION CONTROLLER
 * Single source of truth for mode state
 * NO DEMO DATA LEAKAGE ALLOWED
 */

class ModeController {
    constructor() {
        this.currentMode = 'demo'; // Default
        this.modeListeners = [];
        this.init();
    }

    async init() {
        await this.loadModeFromServer();
        this.setupModeWatcher();
    }

    async loadModeFromServer() {
        try {
            const response = await fetch('/api/mode/current');
            const data = await response.json();
            this.currentMode = data.current_mode || 'demo';
            console.log(`🔒 MODE LOCKED: ${this.currentMode.toUpperCase()}`);
            this.notifyListeners();
        } catch (error) {
            console.error('Failed to load mode:', error);
            this.currentMode = 'demo';
        }
    }

    getCurrentMode() {
        return this.currentMode;
    }

    isRealMode() {
        return this.currentMode === 'real';
    }

    isDemoMode() {
        return this.currentMode === 'demo';
    }

    async switchMode(newMode) {
        if (newMode === this.currentMode) return true;

        try {
            const response = await fetch('/api/settings', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ current_mode: newMode })
            });

            if (response.ok) {
                const oldMode = this.currentMode;
                this.currentMode = newMode;
                console.log(`🔄 MODE SWITCHED: ${oldMode} → ${newMode}`);
                this.notifyListeners();
                return true;
            }
            return false;
        } catch (error) {
            console.error('Mode switch failed:', error);
            return false;
        }
    }

    addListener(callback) {
        this.modeListeners.push(callback);
    }

    notifyListeners() {
        this.modeListeners.forEach(callback => {
            try {
                callback(this.currentMode);
            } catch (error) {
                console.error('Mode listener error:', error);
            }
        });
    }

    setupModeWatcher() {
        // Poll server every 10 seconds to ensure sync
        setInterval(async () => {
            try {
                const response = await fetch('/api/mode/current');
                const data = await response.json();
                if (data.current_mode !== this.currentMode) {
                    console.log(`🔄 MODE SYNC: ${this.currentMode} → ${data.current_mode}`);
                    this.currentMode = data.current_mode;
                    this.notifyListeners();
                }
            } catch (error) {
                // Silent fail for polling
            }
        }, 10000);
    }

    /**
     * CRITICAL: Data validation gate
     * Returns null if wrong mode data is requested
     */
    validateData(data, expectedMode) {
        if (this.currentMode !== expectedMode) {
            console.warn(`🚫 DATA BLOCKED: Requested ${expectedMode} data in ${this.currentMode} mode`);
            return null;
        }
        return data;
    }
}

// Global mode controller instance
window.modeController = new ModeController();