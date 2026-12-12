/**
 * RPG Campaign Dashboard - Layout Switcher Controller
 * Manages switching between:
 *  - 'classic-grid': Vertical Sidebar Menu + Cards Grid (Original layout)
 *  - 'master-detail': Top Horizontal Navigation + Split Master-Detail Studio View
 */
(function() {
    window.setAppLayout = function(layoutName) {
        const isMasterDetail = (layoutName === 'master-detail');
        const btnGrid = document.getElementById('btn-layout-grid');
        const btnSplit = document.getElementById('btn-layout-split');
        const topBtnGrid = document.getElementById('top-btn-layout-grid');
        const topBtnSplit = document.getElementById('top-btn-layout-split');

        if (isMasterDetail) {
            document.documentElement.classList.add('layout-master-detail');
            document.body.classList.add('layout-master-detail');
            try { localStorage.setItem('rpg_dashboard_layout', 'master-detail'); } catch(e) {}
            
            if (btnSplit) btnSplit.classList.add('active');
            if (btnGrid) btnGrid.classList.remove('active');
            if (topBtnSplit) topBtnSplit.classList.add('active');
            if (topBtnGrid) topBtnGrid.classList.remove('active');
        } else {
            document.documentElement.classList.remove('layout-master-detail');
            document.body.classList.remove('layout-master-detail');
            try { localStorage.setItem('rpg_dashboard_layout', 'classic-grid'); } catch(e) {}
            
            if (btnGrid) btnGrid.classList.add('active');
            if (btnSplit) btnSplit.classList.remove('active');
            if (topBtnGrid) topBtnGrid.classList.add('active');
            if (topBtnSplit) topBtnSplit.classList.remove('active');
        }

        // Notify active split views if needed
        window.dispatchEvent(new CustomEvent('appLayoutChanged', { detail: { layout: layoutName } }));
    };

    // Initialize button state when DOM is loaded
    document.addEventListener('DOMContentLoaded', function() {
        const currentLayout = localStorage.getItem('rpg_dashboard_layout');
        const isMasterDetail = (currentLayout === 'master-detail');
        
        const btnGrid = document.getElementById('btn-layout-grid');
        const btnSplit = document.getElementById('btn-layout-split');
        const topBtnGrid = document.getElementById('top-btn-layout-grid');
        const topBtnSplit = document.getElementById('top-btn-layout-split');

        if (isMasterDetail) {
            document.documentElement.classList.add('layout-master-detail');
            document.body.classList.add('layout-master-detail');
            if (btnSplit) btnSplit.classList.add('active');
            if (btnGrid) btnGrid.classList.remove('active');
            if (topBtnSplit) topBtnSplit.classList.add('active');
            if (topBtnGrid) topBtnGrid.classList.remove('active');
        } else {
            document.documentElement.classList.remove('layout-master-detail');
            document.body.classList.remove('layout-master-detail');
            if (btnGrid) btnGrid.classList.add('active');
            if (btnSplit) btnSplit.classList.remove('active');
            if (topBtnGrid) topBtnGrid.classList.add('active');
            if (topBtnSplit) topBtnSplit.classList.remove('active');
        }
    });
})();
