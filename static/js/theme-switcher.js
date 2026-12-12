/**
 * RPG Campaign Dashboard - Theme Switcher Controller
 * Manages switching between:
 *  - 'default': Retro CRT Green (Weyland-Yutani Terminal)
 *  - 'cyber-glass': Tactical Holographic Cyan Sci-Fi HUD
 *  - 'alien-glass': Alien Saga Green Phosphor Glass & Authentic Typography
 */
(function() {
    window.setAppTheme = function(themeName) {
        const btnClassic = document.getElementById('btn-theme-classic');
        const btnCyber = document.getElementById('btn-theme-cyber');
        const btnAlien = document.getElementById('btn-theme-alien');

        document.body.classList.remove('theme-cyber-glass', 'theme-alien-glass');
        if (btnClassic) btnClassic.classList.remove('active');
        if (btnCyber) btnCyber.classList.remove('active');
        if (btnAlien) btnAlien.classList.remove('active');

        if (themeName === 'cyber-glass') {
            document.body.classList.add('theme-cyber-glass');
            try { localStorage.setItem('rpg_dashboard_theme', 'cyber-glass'); } catch(e) {}
            if (btnCyber) btnCyber.classList.add('active');
        } else if (themeName === 'alien-glass') {
            document.body.classList.add('theme-alien-glass');
            try { localStorage.setItem('rpg_dashboard_theme', 'alien-glass'); } catch(e) {}
            if (btnAlien) btnAlien.classList.add('active');
        } else {
            try { localStorage.setItem('rpg_dashboard_theme', 'default'); } catch(e) {}
            if (btnClassic) btnClassic.classList.add('active');
        }

        if (window.SFX && typeof window.SFX.playClick === 'function') {
            window.SFX.playClick();
        }
    };

    // Initialize button state when DOM is loaded
    document.addEventListener('DOMContentLoaded', function() {
        const currentTheme = localStorage.getItem('rpg_dashboard_theme');
        const btnClassic = document.getElementById('btn-theme-classic');
        const btnCyber = document.getElementById('btn-theme-cyber');
        const btnAlien = document.getElementById('btn-theme-alien');

        document.body.classList.remove('theme-cyber-glass', 'theme-alien-glass');
        if (btnClassic) btnClassic.classList.remove('active');
        if (btnCyber) btnCyber.classList.remove('active');
        if (btnAlien) btnAlien.classList.remove('active');

        if (currentTheme === 'cyber-glass') {
            document.body.classList.add('theme-cyber-glass');
            if (btnCyber) btnCyber.classList.add('active');
        } else if (currentTheme === 'alien-glass') {
            document.body.classList.add('theme-alien-glass');
            if (btnAlien) btnAlien.classList.add('active');
        } else {
            if (btnClassic) btnClassic.classList.add('active');
        }
    });
})();
