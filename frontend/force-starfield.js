// Force Realistic Starfield Background
function forceRealisticStarfield() {
    console.log('🌌 Applying realistic starfield background...');
    
    const container = document.querySelector('.globe-container');
    if (!container) {
        console.error('Globe container not found');
        return;
    }
    
    // Clear any existing background
    container.style.background = '#000000';
    container.style.backgroundImage = 'none';
    
    // Create starfield overlay
    let starfieldOverlay = document.getElementById('starfield-overlay');
    if (!starfieldOverlay) {
        starfieldOverlay = document.createElement('div');
        starfieldOverlay.id = 'starfield-overlay';
        container.appendChild(starfieldOverlay);
    }
    
    // Apply realistic starfield styles
    starfieldOverlay.style.cssText = `
        position: absolute !important;
        top: 0 !important;
        left: 0 !important;
        width: 100% !important;
        height: 100% !important;
        z-index: 1 !important;
        pointer-events: none !important;
        background: #000000 !important;
        background-image: 
            radial-gradient(0.5px 0.5px at 15px 25px, rgba(200, 220, 255, 0.6), transparent),
            radial-gradient(0.5px 0.5px at 85px 45px, rgba(180, 200, 255, 0.4), transparent),
            radial-gradient(0.5px 0.5px at 145px 85px, rgba(220, 230, 255, 0.7), transparent),
            radial-gradient(0.5px 0.5px at 205px 125px, rgba(190, 210, 255, 0.4), transparent),
            radial-gradient(0.5px 0.5px at 265px 165px, rgba(210, 225, 255, 0.5), transparent),
            radial-gradient(0.5px 0.5px at 325px 205px, rgba(185, 205, 255, 0.4), transparent),
            radial-gradient(0.5px 0.5px at 385px 245px, rgba(195, 215, 255, 0.5), transparent),
            radial-gradient(0.5px 0.5px at 445px 285px, rgba(175, 195, 255, 0.4), transparent),
            radial-gradient(0.5px 0.5px at 505px 325px, rgba(205, 220, 255, 0.5), transparent),
            radial-gradient(0.5px 0.5px at 565px 365px, rgba(188, 208, 255, 0.4), transparent),
            radial-gradient(0.5px 0.5px at 625px 405px, rgba(198, 218, 255, 0.5), transparent),
            radial-gradient(0.5px 0.5px at 685px 445px, rgba(182, 202, 255, 0.4), transparent),
            radial-gradient(0.5px 0.5px at 35px 165px, rgba(190, 210, 255, 0.4), transparent),
            radial-gradient(0.5px 0.5px at 115px 285px, rgba(200, 220, 255, 0.5), transparent),
            radial-gradient(0.5px 0.5px at 195px 405px, rgba(180, 200, 255, 0.4), transparent),
            radial-gradient(0.5px 0.5px at 275px 525px, rgba(210, 230, 255, 0.5), transparent),
            radial-gradient(1px 1px at 55px 75px, rgba(220, 235, 255, 0.8), transparent),
            radial-gradient(1px 1px at 175px 155px, rgba(200, 220, 255, 0.9), transparent),
            radial-gradient(1px 1px at 295px 235px, rgba(210, 230, 255, 0.8), transparent),
            radial-gradient(1px 1px at 415px 315px, rgba(190, 210, 255, 0.9), transparent),
            radial-gradient(1px 1px at 535px 395px, rgba(205, 225, 255, 0.8), transparent),
            radial-gradient(2px 2px at 125px 95px, rgba(255, 255, 255, 1.0), transparent),
            radial-gradient(4px 4px at 125px 95px, rgba(255, 255, 255, 0.3), transparent),
            radial-gradient(2px 2px at 365px 275px, rgba(240, 245, 255, 0.9), transparent),
            radial-gradient(4px 4px at 365px 275px, rgba(240, 245, 255, 0.2), transparent),
            radial-gradient(2px 2px at 605px 455px, rgba(255, 255, 255, 1.0), transparent),
            radial-gradient(4px 4px at 605px 455px, rgba(255, 255, 255, 0.3), transparent) !important;
        background-size: 
            800px 600px, 800px 600px, 800px 600px, 800px 600px, 800px 600px, 800px 600px,
            800px 600px, 800px 600px, 800px 600px, 800px 600px, 800px 600px, 800px 600px,
            800px 600px, 800px 600px, 800px 600px, 800px 600px,
            800px 600px, 800px 600px, 800px 600px, 800px 600px, 800px 600px,
            800px 600px, 800px 600px, 800px 600px, 800px 600px, 800px 600px, 800px 600px !important;
        background-position: 
            0 0, 0 0, 0 0, 0 0, 0 0, 0 0, 0 0, 0 0, 0 0, 0 0, 0 0, 0 0,
            0 0, 0 0, 0 0, 0 0, 0 0, 0 0, 0 0, 0 0, 0 0, 0 0, 0 0, 0 0, 0 0, 0 0 !important;
        background-repeat: repeat !important;
        animation: subtleTwinkle 6s ease-in-out infinite alternate !important;
    `;
    
    // Ensure globe appears above starfield
    const globe = container.querySelector('.threat-globe, canvas');
    if (globe) {
        globe.style.position = 'relative';
        globe.style.zIndex = '10';
    }
    
    console.log('✅ Realistic starfield applied successfully');
}

// Apply starfield when page loads and when globe initializes
document.addEventListener('DOMContentLoaded', () => {
    setTimeout(forceRealisticStarfield, 1000);
});

// Make function globally available
window.forceRealisticStarfield = forceRealisticStarfield;