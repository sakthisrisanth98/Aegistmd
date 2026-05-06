// AWS-Style Flat Globe Visualization
let globe;
let globeData = [];

function initGlobe() {
    console.log('Initializing globe...');
    const container = document.getElementById('threat-globe');
    console.log('Container found:', container);
    
    if (!container) {
        console.error('Globe container not found!');
        return;
    }
    
    // Check if required libraries are loaded
    if (typeof THREE === 'undefined') {
        console.error('THREE.js not loaded, retrying in 1 second...');
        setTimeout(initGlobe, 1000);
        return;
    }
    
    if (typeof Globe === 'undefined') {
        console.error('Globe.gl not loaded, retrying in 1 second...');
        setTimeout(initGlobe, 1000);
        return;
    }
    
    try {
        // Clear any existing content
        container.innerHTML = '';
        
        globe = Globe()
            (container)
            .backgroundColor('rgba(0,0,0,0)') // Transparent to show space background
            // Local asset to avoid CDN/CORS issues
            .globeImageUrl('/assets/images/earth-blue-marble.jpg')
            .showAtmosphere(true) // Enable atmosphere for space effect
            .atmosphereColor('#0078ff')
            .atmosphereAltitude(0.2)
            .showGraticules(false)
            .pointsData(globeData)
            .pointAltitude(0.01)
            .pointRadius(0.6)
            .pointColor(() => '#ff4444') // Bright red for visibility against space
            .pointLabel(d => `
                <div style="background: rgba(0,0,0,0.95); color: white; padding: 16px; border-radius: 12px; box-shadow: 0 8px 32px rgba(0,0,0,0.8); min-width: 220px; border: 1px solid #333; backdrop-filter: blur(10px);">
                    <div style="color: #ff4444; font-weight: 700; margin-bottom: 12px; font-size: 16px; display: flex; align-items: center; gap: 8px;">
                        <span style="font-size: 20px;">🚨</span>${d.ip}
                    </div>
                    <div style="color: #e5e7eb; font-size: 13px; line-height: 1.8;">
                        <div style="margin-bottom: 6px;"><strong style="color: #60a5fa;">Location:</strong> ${d.city}, ${d.country}</div>
                        <div style="margin-bottom: 6px;"><strong style="color: #60a5fa;">Attack Type:</strong> ${d.attack_type}</div>
                        <div><strong style="color: #60a5fa;">Risk Score:</strong> <span style="color: #ff4444; font-weight: 700;">${d.risk_score}%</span></div>
                    </div>
                </div>
            `)
            .onPointClick(point => {
                zoomToLocation(point);
                showThreatDetails(point);
            })
            // Set canvas size to fill container properly
            .width(container.clientWidth)
            .height(container.clientHeight);

        // Get the Three.js scene for advanced effects
        const scene = globe.scene();
        
        // Add professional lighting setup
        scene.add(new THREE.AmbientLight(0x404040, 0.4)); // Soft ambient
        
        const mainLight = new THREE.DirectionalLight(0xffffff, 1.2);
        mainLight.position.set(1, 1, 1);
        scene.add(mainLight);
        
        const fillLight = new THREE.DirectionalLight(0x4080ff, 0.3);
        fillLight.position.set(-1, -1, -1);
        scene.add(fillLight);
        
        // Create realistic starfield sphere (skybox)
        const starfieldGeometry = new THREE.SphereGeometry(1000, 64, 64);
        
        // Create procedural starfield texture with tiny realistic stars
        const canvas = document.createElement('canvas');
        canvas.width = 2048;
        canvas.height = 1024;
        const ctx = canvas.getContext('2d');
        
        // Paint pure black space
        ctx.fillStyle = '#000000';
        ctx.fillRect(0, 0, canvas.width, canvas.height);
        
        // Generate 15,000 realistic tiny stars with proper size distribution
        for (let i = 0; i < 15000; i++) {
            const x = Math.random() * canvas.width;
            const y = Math.random() * canvas.height;
            const brightness = Math.random();
            
            // Realistic star size distribution:
            // 80% tiny stars (0.3-0.8px)
            // 15% medium stars (0.8-1.3px) 
            // 5% bright stars (1.2-1.7px)
            let size;
            if (brightness < 0.8) {
                size = Math.random() * 0.5 + 0.3; // 0.3-0.8px tiny stars
            } else if (brightness < 0.95) {
                size = Math.random() * 0.5 + 0.8; // 0.8-1.3px medium stars
            } else {
                size = Math.random() * 0.5 + 1.2; // 1.2-1.7px bright stars
            }
            
            // Use bluish-white colors like real stars
            const alpha = Math.random() * 0.8 + 0.2; // 0.2-1.0 opacity
            ctx.fillStyle = `rgba(200, 220, 255, ${alpha})`;
            
            ctx.beginPath();
            ctx.arc(x, y, size, 0, Math.PI * 2);
            ctx.fill();
        }
        
        // Create texture from canvas
        const starfieldTexture = new THREE.CanvasTexture(canvas);
        starfieldTexture.wrapS = THREE.RepeatWrapping;
        starfieldTexture.wrapT = THREE.RepeatWrapping;
        
        const starfieldMaterial = new THREE.MeshBasicMaterial({
            map: starfieldTexture,
            side: THREE.BackSide, // Render inside of sphere
            transparent: true,
            opacity: 0.8
        });
        
        const starfield = new THREE.Mesh(starfieldGeometry, starfieldMaterial);
        scene.add(starfield);
        
        // Add slow rotation to starfield for subtle movement
        const animateStarfield = () => {
            starfield.rotation.y += 0.0002;
            requestAnimationFrame(animateStarfield);
        };
        animateStarfield();
        
        // Position globe in a centered view with good overview
        globe.pointOfView({ lat: 20, lng: -30, altitude: 2.5 });
        
        // Enable zoom controls with proper limits
        globe.controls().enableZoom = true;
        globe.controls().minDistance = 150;  // Minimum zoom (closer)
        globe.controls().maxDistance = 800;  // Maximum zoom (farther)
        
        // Slow auto-rotate
        globe.controls().autoRotate = true;
        globe.controls().autoRotateSpeed = 0.3;
        
        console.log('Globe initialized successfully');
        
        // Handle window resize to keep globe centered
        window.addEventListener('resize', () => {
            if (globe && container) {
                globe.width(container.clientWidth).height(container.clientHeight);
            }
        });
        
        // Load initial data after globe is ready
        setTimeout(() => updateGlobe(), 1000);
    } catch (error) {
        console.error('Globe initialization error:', error);
    }
}

function zoomToLocation(point) {
    if (!globe) return;
    
    console.log(`Zooming to: ${point.city}, ${point.country}`);
    
    // Stop auto-rotation when user interacts
    globe.controls().autoRotate = false;
    
    // Smooth zoom to the clicked location
    globe.pointOfView(
        {
            lat: point.lat,
            lng: point.lng,
            altitude: 1.5  // Zoom in closer (lower = closer)
        },
        1500  // Animation duration in ms
    );
    
    // Highlight the clicked point
    highlightPoint(point);
    
    // Resume auto-rotation after 10 seconds
    setTimeout(() => {
        if (globe) {
            globe.controls().autoRotate = true;
        }
    }, 10000);
}

function highlightPoint(point) {
    // Temporarily increase the size of the clicked point
    const originalData = [...globeData];
    
    // Find and highlight the clicked point
    const highlightedData = globeData.map(d => {
        if (d.ip === point.ip && d.lat === point.lat && d.lng === point.lng) {
            return { ...d, highlighted: true };
        }
        return d;
    });
    
    // Update globe with highlighted point
    globe
        .pointRadius(d => d.highlighted ? 0.8 : 0.4)
        .pointColor(d => d.highlighted ? '#dc2626' : '#ff4444')
        .pointsData(highlightedData);
    
    // Reset after 3 seconds
    setTimeout(() => {
        globe
            .pointRadius(0.6)
            .pointColor('#ff4444')
            .pointsData(originalData);
    }, 3000);
}

function resetGlobeView() {
    if (!globe) return;
    
    console.log('Resetting globe view...');
    
    // Return to default view
    globe.pointOfView(
        {
            lat: 20,
            lng: -30,
            altitude: 2.2
        },
        1500
    );
    
    // Resume auto-rotation
    globe.controls().autoRotate = true;
}

function showThreatDetails(point) {
    const infoDiv = document.getElementById('threat-info');
    
    // Determine severity color
    const severityColors = {
        'CRITICAL': '#991b1b',
        'HIGH': '#dc2626',
        'MEDIUM': '#d97706',
        'LOW': '#16a34a'
    };
    const severityColor = severityColors[point.severity] || '#64748b';
    
    infoDiv.innerHTML = `
        <div style="padding: 1.5rem; animation: fadeIn 0.3s ease-in;">
            <div style="margin-bottom: 16px; padding-bottom: 16px; border-bottom: 2px solid #e2e8f0;">
                <div style="font-size: 20px; font-weight: 700; color: #1e293b; margin-bottom: 8px; display: flex; align-items: center; gap: 8px;">
                    <span style="font-size: 24px;">🚨</span>
                    ${point.ip}
                </div>
                <div style="font-size: 14px; color: #64748b; display: flex; align-items: center; gap: 6px;">
                    <span>🌍</span>
                    ${point.city}, ${point.country}
                </div>
            </div>
            <div style="display: grid; gap: 14px; font-size: 14px;">
                <div style="display: flex; justify-content: space-between; align-items: center; padding: 10px; background: #f8fafc; border-radius: 6px;">
                    <span style="color: #64748b; font-weight: 500;">🔥 Attack Type</span>
                    <span style="font-weight: 600; color: #1e293b;">${point.attack_type}</span>
                </div>
                <div style="display: flex; justify-content: space-between; align-items: center; padding: 10px; background: #f8fafc; border-radius: 6px;">
                    <span style="color: #64748b; font-weight: 500;">⚠️ Risk Score</span>
                    <span style="font-weight: 700; color: ${severityColor}; font-size: 16px;">${point.risk_score}%</span>
                </div>
                <div style="display: flex; justify-content: space-between; align-items: center; padding: 10px; background: #f8fafc; border-radius: 6px;">
                    <span style="color: #64748b; font-weight: 500;">🚦 Severity</span>
                    <span style="font-weight: 700; color: ${severityColor}; padding: 4px 12px; background: ${severityColor}22; border-radius: 4px;">${point.severity}</span>
                </div>
                <div style="display: flex; justify-content: space-between; align-items: center; padding: 10px; background: #f8fafc; border-radius: 6px;">
                    <span style="color: #64748b; font-weight: 500;">🚫 Status</span>
                    <span style="font-weight: 700; color: #dc2626; padding: 4px 12px; background: #fee2e2; border-radius: 4px;">BLOCKED</span>
                </div>
                <div style="display: flex; justify-content: space-between; align-items: center; padding: 10px; background: #f8fafc; border-radius: 6px;">
                    <span style="color: #64748b; font-weight: 500;">📅 Coordinates</span>
                    <span style="font-weight: 500; color: #64748b; font-size: 12px;">${point.lat.toFixed(4)}, ${point.lng.toFixed(4)}</span>
                </div>
            </div>
            <div style="margin-top: 16px; padding-top: 16px; border-top: 1px solid #e2e8f0;">
                <button onclick="resetGlobeView()" style="width: 100%; padding: 10px; background: #2563eb; color: white; border: none; border-radius: 6px; font-weight: 600; cursor: pointer; transition: all 0.2s;" onmouseover="this.style.background='#1d4ed8'" onmouseout="this.style.background='#2563eb'">
                    🔄 Reset Globe View
                </button>
            </div>
        </div>
    `;
}

async function updateGlobe() {
    console.log('Updating globe...');
    try {
        const res = await fetch(`${window.location.origin}/api/threat-globe`);
        const data = await res.json();
        console.log('Globe data received:', data.length, 'markers');
        console.log('Data:', data);
        globeData = data.slice(0, 200);
        if (globe) {
            globe.pointsData(globeData);
            console.log('Globe updated with', globeData.length, 'markers');
            
            // Update stats
            const totalThreatsEl = document.getElementById('globe-total-threats');
            const countriesEl = document.getElementById('globe-countries');
            
            if (totalThreatsEl) totalThreatsEl.textContent = globeData.length;
            if (countriesEl) {
                const countries = new Set(globeData.map(d => d.country)).size;
                countriesEl.textContent = countries;
            }
        } else {
            console.error('Globe object not initialized');
        }
    } catch (error) {
        console.error('Globe update error:', error);
    }
}

function generateTestData() {
    console.log('Generating test data...');
    fetch(`${window.location.origin}/api/test/generate-attacks`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        }
    })
    .then(response => response.json())
    .then(data => {
        console.log('Test data generated:', data);
        setTimeout(() => updateGlobe(), 1000);
    })
    .catch(error => {
        console.error('Error generating test data:', error);
    });
}

function initializeDemoMode() {
    console.log('Initializing demo mode...');
    fetch(`${window.location.origin}/api/demo/initialize`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        }
    })
    .then(response => response.json())
    .then(data => {
        console.log('Demo mode initialized:', data);
        setTimeout(() => updateGlobe(), 1000);
    })
    .catch(error => {
        console.error('Error initializing demo mode:', error);
    });
}

function setupGlobeWebSocket() {
    if (typeof io !== 'undefined') {
        const socket = io(window.location.origin);
        socket.on('new_attack', () => updateGlobe());
        socket.on('ip_blocked', () => updateGlobe());
    }
}

// Initialize globe when page loads
document.addEventListener('DOMContentLoaded', function() {
    console.log('DOM loaded, initializing globe...');
    setTimeout(initGlobe, 1000);
    
    // Set up periodic updates
    setInterval(updateGlobe, 5000); // Update every 5 seconds
});

// Legacy support for old initialization
window.initGlobe = initGlobe;
window.updateGlobe = updateGlobe;
window.generateTestData = generateTestData;
window.initializeDemoMode = initializeDemoMode;
window.resetGlobeView = resetGlobeView;
