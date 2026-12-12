/**
 * RPG Campaign Dashboard - Tactical Combat & Initiative System
 * Features:
 *  - Heroes of Might and Magic V style dynamic initiative queue bar
 *  - Card-based involved combatant tray (select & view rich cards)
 *  - Tactical Loadout Inspector (weapons, attacks, gear, armor, actions, skills)
 *  - Official Alien RPG rules:
 *      * Creature 1-6 Action Table rolls
 *      * Weapon attacks (Base dice + Stress dice)
 *      * Armor absorption rolls (6s block damage)
 *      * Panic rolls (1d6 + Stress)
 *  - Real-time persistence via /api/combat
 */

let combatState = {
    active: false,
    round: 1,
    current_turn_index: 0,
    combatants: [],
    round_logs: {}
};

let selectedCombatantId = null;
let swapModeSourceId = null;

// Official Alien RPG Panic Table (1d6 + Stress)
const PANIC_TABLE = {
    1: { title: "MANTÉN LA CALMA", desc: "Logras controlar los nervios. Ningún efecto adverso.", danger: false },
    2: { title: "MANTÉN LA CALMA", desc: "Logras controlar los nervios. Ningún efecto adverso.", danger: false },
    3: { title: "MANTÉN LA CALMA", desc: "Logras controlar los nervios. Ningún efecto adverso.", danger: false },
    4: { title: "MANTÉN LA CALMA", desc: "Logras controlar los nervios. Ningún efecto adverso.", danger: false },
    5: { title: "MANTÉN LA CALMA", desc: "Logras controlar los nervios. Ningún efecto adverso.", danger: false },
    6: { title: "MANTÉN LA CALMA", desc: "Logras controlar los nervios. Ningún efecto adverso.", danger: false },
    7: { title: "NERVIOSO", desc: "Tu estrés aumenta en +1. Todos los aliados a distancia CORTA aumentan su estrés en +1.", danger: true },
    8: { title: "TEMBLOROSO", desc: "Te tiemblan las manos incontrolablemente. Pierdes tu acción lenta de este asalto.", danger: true },
    9: { title: "SUELTA EL ARMA", desc: "El terror te supera y dejas caer inmediatamente lo que tengas en las manos. Estrés +1.", danger: true },
    10: { title: "CONGELADO", desc: "Te paralizas de pánico absoluto. Pierdes todas tus acciones durante este asalto.", danger: true },
    11: { title: "HUIDA HISTÉRICA", desc: "Pierdes el control y debes gastar todas tus acciones en huir despavorido de la amenaza.", danger: true },
    12: { title: "BERSERK / COLAPSO TOTAL", desc: "Ataque frenético e indiscriminado al blanco más cercano o colapso catatónico en el suelo.", danger: true }
};

const STANDARD_CONDITIONS = [
    { id: 'En Llamas', label: 'En Llamas', danger: true },
    { id: 'En Pánico', label: 'En Pánico', danger: true },
    { id: 'Aturdido', label: 'Aturdido', danger: false },
    { id: 'Crítico', label: 'Crítico', danger: true },
    { id: 'Ácido', label: 'Ácido', danger: true },
    { id: 'Oculto', label: 'Oculto', danger: false }
];

async function fetchCombatState() {
    try {
        const res = await fetch('/api/combat/state');
        if (res.ok) {
            combatState = await res.json();
            
            // Default selected combatant to current active turn combatant if none selected
            const combatants = combatState.combatants || [];
            if (!selectedCombatantId && combatants.length > 0) {
                const activeC = combatants[combatState.current_turn_index] || combatants[0];
                selectedCombatantId = activeC.id;
            } else if (selectedCombatantId && !combatants.some(c => c.id === selectedCombatantId)) {
                selectedCombatantId = combatants.length > 0 ? combatants[0].id : null;
            }

            renderAllCombatUI();
        }
    } catch (e) {
        console.error("Error fetching combat state:", e);
    }
}

function renderAllCombatUI() {
    renderHeaderStatus();
    renderCombatQueue();
    renderCombatantsCardsGrid();
    renderTacticalInspector();
    renderSitrep();
}

function renderHeaderStatus() {
    const statusTag = document.getElementById('combatStatusTag');
    const roundInd = document.getElementById('combatRoundIndicator');
    const toggleBtn = document.getElementById('btnToggleCombat');
    const badgeHeader = document.getElementById('combatBadgeHeader');
    const countDisplay = document.getElementById('hommCombatantsCount');
    const nextBtn = document.getElementById('btnNextTurn');
    const endRoundBtn = document.getElementById('btnEndRound');

    const combatants = combatState.combatants || [];
    const isLastTurn = combatants.length > 0 && combatState.current_turn_index >= combatants.length - 1;

    if (combatState.active) {
        if (statusTag) {
            statusTag.textContent = 'ACTIVO';
            statusTag.style.background = 'var(--accent-red)';
            statusTag.style.color = '#fff';
            statusTag.style.borderColor = 'var(--accent-red)';
        }
        if (toggleBtn) {
            toggleBtn.textContent = '[ FINALIZAR MODO COMBATE ]';
            toggleBtn.style.borderColor = 'var(--accent-red)';
            toggleBtn.style.color = 'var(--accent-red)';
            toggleBtn.title = 'Desactivar modo combate táctico';
        }
        if (badgeHeader) badgeHeader.style.display = 'inline-block';
        if (endRoundBtn) {
            endRoundBtn.style.display = 'inline-block';
        }
    } else {
        if (statusTag) {
            statusTag.textContent = 'EN ESPERA';
            statusTag.style.background = 'rgba(255,255,255,0.08)';
            statusTag.style.color = 'var(--text-secondary)';
            statusTag.style.borderColor = 'var(--border-color)';
        }
        if (toggleBtn) {
            toggleBtn.textContent = '[ ACTIVAR MODO COMBATE ]';
            toggleBtn.style.borderColor = 'var(--accent-green-bright)';
            toggleBtn.style.color = 'var(--accent-green-bright)';
            toggleBtn.title = 'Activar e iniciar seguimiento de combate';
        }
        if (badgeHeader) badgeHeader.style.display = 'none';
        if (endRoundBtn) {
            endRoundBtn.style.display = 'none';
        }
    }

    if (nextBtn) {
        if (combatState.active && isLastTurn) {
            nextBtn.textContent = '[ FINALIZAR ASALTO ▶▶ ]';
            nextBtn.style.borderColor = '#00e5ff';
            nextBtn.style.color = '#00e5ff';
            nextBtn.title = 'Último combatiente del asalto. Clic para finalizar asalto y avanzar (Espacio / N)';
        } else {
            nextBtn.textContent = '[ SIGUIENTE TURNO ▶ ]';
            nextBtn.style.borderColor = 'var(--accent-amber)';
            nextBtn.style.color = 'var(--accent-amber)';
            nextBtn.title = 'Avanzar al siguiente turno (Espacio / N)';
        }
    }

    if (roundInd) {
        roundInd.textContent = `ASALTO #${combatState.round || 1}`;
    }
    if (countDisplay) {
        countDisplay.textContent = `(${combatState.combatants ? combatState.combatants.length : 0} COMBATIENTES)`;
    }
}

/**
 * 1. HOMM V STYLE INITIATIVE QUEUE BAR
 */
function renderCombatQueue() {
    const track = document.getElementById('hommQueueTrack');
    if (!track) return;

    track.innerHTML = '';
    const combatants = combatState.combatants || [];

    if (combatants.length === 0) {
        track.innerHTML = `
            <div style="padding: 16px; color: var(--text-secondary); font-family: var(--font-mono); font-size: 0.82rem; width: 100%; text-align: center;">
                [ SIN COMBATIENTES EN LA COLA ] &mdash; Despliega combatientes abajo para comenzar.
            </div>
        `;
        return;
    }

    // Current Round
    combatants.forEach((c, idx) => {
        const isCurrent = (idx === combatState.current_turn_index);
        const cardEl = createHommQueueCard(c, idx, isCurrent, false);
        track.appendChild(cardEl);

        if (idx < combatants.length - 1) {
            const conn = document.createElement('div');
            conn.className = 'homm-connector';
            conn.innerHTML = '&rarr;';
            track.appendChild(conn);
        }
    });

    // Round Divider
    const divider = document.createElement('div');
    divider.className = 'homm-round-divider interactive';
    divider.setAttribute('role', 'button');
    divider.setAttribute('tabindex', '0');
    divider.title = `Clic para finalizar el Asalto #${combatState.round || 1} y pasar al Asalto #${(combatState.round || 1) + 1}`;
    divider.onclick = () => openEndRoundModal();
    divider.innerHTML = `
        <div style="opacity: 0.7; font-size: 0.65rem;">FIN DE ASALTO</div>
        <div style="margin: 3px 0; color: #fff;">ASALTO #${(combatState.round || 1) + 1}</div>
        <div style="font-size: 0.65rem; color: #00e5ff; font-weight: bold;">[ FINALIZAR ❯❯ ]</div>
    `;
    track.appendChild(divider);

    // Next Round Anticipation
    combatants.forEach((c, idx) => {
        const previewCard = createHommQueueCard(c, idx, false, true);
        track.appendChild(previewCard);
        if (idx < combatants.length - 1) {
            const conn = document.createElement('div');
            conn.className = 'homm-connector';
            conn.innerHTML = '&rarr;';
            track.appendChild(conn);
        }
    });
}

function createHommQueueCard(c, idx, isCurrent, isPreview) {
    const card = document.createElement('div');
    card.className = `homm-unit-card ${isCurrent ? 'active' : ''}`;
    if (isPreview) {
        card.style.opacity = '0.55';
        card.title = `Previsión Asalto ${combatState.round + 1}: ${c.name} (#${c.card})`;
    } else {
        card.title = `${c.name} (Iniciativa #${c.card}) - Clic para inspeccionar o intercambiar`;
    }

    if (swapModeSourceId === c.id) {
        card.style.borderColor = 'var(--accent-warning)';
        card.style.boxShadow = '0 0 12px var(--accent-warning)';
    }

    let portraitHtml = '';
    if (c.portrait && c.portrait.trim().length > 0) {
        portraitHtml = `<img src="${c.portrait}" class="homm-portrait-img" alt="${c.name}">`;
    } else {
        let initial = c.name ? c.name.charAt(0).toUpperCase() : '?';
        portraitHtml = `
            <div style="width:100%; height:100%; display:flex; align-items:center; justify-content:center; background:#111; color:var(--text-secondary); font-size:1.3rem; font-weight:bold;">
                ${initial}
            </div>
        `;
    }

    let hpColor = 'var(--accent-green-bright)';
    if (c.hp <= 0) hpColor = 'var(--accent-red)';
    else if (c.hp <= Math.ceil(c.max_hp / 2)) hpColor = 'var(--accent-warning)';

    card.innerHTML = `
        <div class="homm-card-badge">#${c.card || idx + 1}</div>
        <div class="homm-portrait-container">
            ${portraitHtml}
        </div>
        <div class="homm-unit-name">${c.name}</div>
        <div class="homm-unit-vitals">
            <span style="color:${hpColor}; font-weight:bold;">${c.hp}/${c.max_hp}</span>
            ${c.is_synthetic ? '<span style="color:#66b3ff;">SYNTH</span>' : `<span style="color:var(--accent-warning);">ST:${c.stress || 0}</span>`}
        </div>
        ${isCurrent ? '<div class="homm-active-tag">TURNO ACTUAL</div>' : ''}
    `;

    if (!isPreview) {
        card.onclick = () => {
            selectCombatant(c.id);
            if (swapModeSourceId) {
                if (swapModeSourceId !== c.id) {
                    swapInitiativeCards(swapModeSourceId, c.id);
                }
                swapModeSourceId = null;
                renderCombatQueue();
            }
        };
    }

    return card;
}

/**
 * 2. CARDS GRID DE LOS IMPLICADOS
 */
function renderCombatantsCardsGrid() {
    const grid = document.getElementById('combatantsCardsGrid');
    if (!grid) return;

    grid.innerHTML = '';
    const combatants = combatState.combatants || [];

    if (combatants.length === 0) {
        grid.innerHTML = `
            <div style="grid-column: 1 / -1; padding: 30px; background: rgba(0,0,0,0.4); border: 1px dashed var(--border-color); border-radius: 4px; text-align: center; color: var(--text-secondary); font-family: var(--font-mono);">
                <p style="font-size: 1rem; margin-bottom: 8px;">No hay combatientes implicados en este momento.</p>
                <button type="button" class="action-btn" onclick="toggleDeployDrawer()" style="border-color: var(--accent-green-bright); color: var(--accent-green-bright); font-size: 0.8rem; padding: 6px 14px;">
                    + DESPLEGAR COMBATIENTES DESDE EL ROSTER O AMENAZAS
                </button>
            </div>
        `;
        return;
    }

    combatants.forEach((c, idx) => {
        const isCurrentTurn = (idx === combatState.current_turn_index);
        const isSelected = (c.id === selectedCombatantId);

        const card = document.createElement('div');
        card.className = `combat-character-card ${isSelected ? 'selected' : ''} ${isCurrentTurn ? 'active-turn' : ''}`;
        card.onclick = () => selectCombatant(c.id);

        let portraitHtml = '';
        if (c.portrait && c.portrait.trim().length > 0) {
            portraitHtml = `<img src="${c.portrait}" class="combat-card-portrait-img" alt="${c.name}">`;
        } else {
            let initial = c.name ? c.name.charAt(0).toUpperCase() : '?';
            portraitHtml = `
                <div style="width:100%; height:100%; display:flex; align-items:center; justify-content:center; background:#111; color:var(--text-secondary); font-size:2rem; font-weight:bold;">
                    ${initial}
                </div>
            `;
        }

        let hpColor = 'var(--accent-green-bright)';
        if (c.hp <= 0) hpColor = 'var(--accent-red)';
        else if (c.hp <= Math.ceil(c.max_hp / 2)) hpColor = 'var(--accent-warning)';

        // Conditions tags
        let condBadges = '';
        if (c.conditions && c.conditions.length > 0) {
            condBadges = c.conditions.map(cond => {
                let isDanger = ['Llamas', 'Pánico', 'Crítico', 'Ácido'].some(d => cond.includes(d));
                let color = isDanger ? 'var(--accent-red)' : 'var(--text-secondary)';
                return `<span style="font-size:0.6rem; padding:1px 4px; border:1px solid ${color}; color:${color}; border-radius:2px; font-family:var(--font-mono);">${cond.toUpperCase()}</span>`;
            }).join(' ');
        }

        card.innerHTML = `
            <div class="combat-card-top-bar">
                <span class="badge" style="background:var(--accent-warning); color:#000; font-weight:900; font-size:0.75rem; padding:1px 6px; cursor:pointer;" onclick="event.stopPropagation(); promptChangeCard('${c.id}', ${c.card})" title="Cambiar carta de iniciativa">#${c.card}</span>
                <span style="font-size:0.65rem; color:var(--text-secondary); font-family:var(--font-mono); text-transform:uppercase;">${c.faction || 'NEUTRAL'}</span>
                <button type="button" class="action-btn text-danger" onclick="event.stopPropagation(); removeCombatant('${c.id}')" style="padding:0 5px; font-size:0.75rem; border:none; background:transparent;" title="Eliminar del combate">&times;</button>
            </div>

            <div class="combat-card-portrait-box">
                ${portraitHtml}
                ${isCurrentTurn ? '<div style="position:absolute; bottom:0; left:0; right:0; background:var(--accent-green-bright); color:#000; font-size:0.6rem; font-weight:900; text-align:center; padding:1px 0; letter-spacing:1px;">TURNO ACTIVO</div>' : ''}
                ${isSelected && !isCurrentTurn ? '<div style="position:absolute; bottom:0; left:0; right:0; background:var(--accent-warning); color:#000; font-size:0.6rem; font-weight:900; text-align:center; padding:1px 0; letter-spacing:1px;">INSPECCIONANDO</div>' : ''}
            </div>

            <div class="combat-card-name" title="${c.name}">${c.name}</div>
            <div class="combat-card-role" title="${c.role || ''}">${c.role || (c.is_synthetic ? 'Androide' : 'Personal')}</div>

            <!-- HP adjustment on card -->
            <div class="combat-card-hp-bar">
                <span style="font-size:0.7rem; font-weight:bold;">HP:</span>
                <div style="display:flex; align-items:center; gap:5px;">
                    <button type="button" class="action-btn" onclick="event.stopPropagation(); modHpForUnit('${c.id}', -1)" style="padding:0 5px; font-size:0.75rem;">-</button>
                    <span style="color:${hpColor}; font-weight:bold; font-size:0.8rem;">${c.hp}/${c.max_hp}</span>
                    <button type="button" class="action-btn" onclick="event.stopPropagation(); modHpForUnit('${c.id}', 1)" style="padding:0 5px; font-size:0.75rem;">+</button>
                </div>
            </div>

            <!-- Vitals and pips -->
            <div class="combat-card-pips">
                ${c.is_synthetic ? '<span style="color:#66b3ff; font-weight:bold;">SYNTH</span>' : `<span style="color:var(--accent-warning); font-weight:bold;">ST:${c.stress || 0}</span>`}
                ${c.armor ? `<span style="color:#aaa; font-weight:bold;">ARM:${c.armor}</span>` : ''}
                ${condBadges ? `<span style="margin-left:auto;">${condBadges}</span>` : ''}
            </div>

            <div style="display:flex; justify-content:space-between; margin-top:6px; font-size:0.65rem; border-top:1px dashed rgba(255,255,255,0.1); padding-top:4px; font-family:var(--font-mono);">
                <span style="color:${c.fast_action ? '#666' : 'var(--accent-green-bright)'};">${c.fast_action ? 'RÁPIDA (GASTADA)' : 'RÁPIDA (LISTA)'}</span>
                <span style="color:${c.slow_action ? '#666' : 'var(--accent-green-bright)'};">${c.slow_action ? 'LENTA (GASTADA)' : 'LENTA (LISTA)'}</span>
            </div>
        `;

        grid.appendChild(card);
    });
}

function selectCombatant(id) {
    selectedCombatantId = id;
    renderCombatantsCardsGrid();
    renderTacticalInspector();
    
    // Scroll to inspector smoothly if on mobile
    const insp = document.getElementById('tacticalInspectorContainer');
    if (insp && window.innerWidth < 800) {
        insp.scrollIntoView({ behavior: 'smooth' });
    }
}

/**
 * 3. BANDEJA TÁCTICA DEL COMBATIENTE SELECCIONADO
 */
function renderTacticalInspector() {
    const emptyBox = document.getElementById('tacticalInspectorEmpty');
    const contentBox = document.getElementById('tacticalInspectorContent');
    const combatants = combatState.combatants || [];

    if (!combatants || combatants.length === 0) {
        if (emptyBox) emptyBox.style.display = 'block';
        if (contentBox) contentBox.style.display = 'none';
        return;
    }

    const c = combatants.find(item => item.id === selectedCombatantId) || combatants[combatState.current_turn_index] || combatants[0];
    if (!c) {
        if (emptyBox) emptyBox.style.display = 'block';
        if (contentBox) contentBox.style.display = 'none';
        return;
    }

    selectedCombatantId = c.id;
    if (emptyBox) emptyBox.style.display = 'none';
    if (contentBox) contentBox.style.display = 'block';

    const isCurrentTurn = (combatants[combatState.current_turn_index] && combatants[combatState.current_turn_index].id === c.id);

    // Header info
    document.getElementById('inspName').textContent = c.name;
    document.getElementById('inspRole').textContent = `ROL: ${c.role || (c.is_synthetic ? 'Androide' : 'Personal')}`;
    document.getElementById('inspFaction').textContent = `FACCIÓN: ${c.faction || 'NEUTRAL'}`;
    document.getElementById('inspCardBadge').textContent = `INICIATIVA #${c.card}`;

    const turnBadge = document.getElementById('inspTurnBadge');
    if (turnBadge) turnBadge.style.display = isCurrentTurn ? 'inline-block' : 'none';

    // Portrait
    const imgEl = document.getElementById('inspImg');
    if (c.portrait && c.portrait.trim().length > 0) {
        imgEl.src = c.portrait;
    } else {
        imgEl.src = "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='100' height='100' viewBox='0 0 100 100'%3E%3Crect fill='%23111' width='100' height='100'/%3E%3Ctext fill='%23666' font-family='monospace' font-size='30' x='50%25' y='55%25' text-anchor='middle' dominant-baseline='middle'%3E?%3C/text%3E%3C/svg%3E";
    }

    // Actions
    const btnFast = document.getElementById('inspBtnFast');
    const lblFast = document.getElementById('inspLblFast');
    if (c.fast_action) {
        btnFast.className = 'action-tile-btn spent';
        lblFast.textContent = 'GASTADA';
    } else {
        btnFast.className = 'action-tile-btn ready';
        lblFast.textContent = 'DISPONIBLE';
    }

    const btnSlow = document.getElementById('inspBtnSlow');
    const lblSlow = document.getElementById('inspLblSlow');
    if (c.slow_action) {
        btnSlow.className = 'action-tile-btn spent';
        lblSlow.textContent = 'GASTADA';
    } else {
        btnSlow.className = 'action-tile-btn ready';
        lblSlow.textContent = 'DISPONIBLE';
    }

    // HP & Stress
    const hpText = document.getElementById('inspHpText');
    hpText.textContent = `${c.hp} / ${c.max_hp}`;
    if (c.hp <= 0) hpText.className = 'text-danger';
    else if (c.hp <= Math.ceil(c.max_hp / 2)) hpText.className = 'text-warning';
    else hpText.className = 'text-success';

    const stressGroup = document.getElementById('inspStressGroup');
    if (c.is_synthetic) {
        if (stressGroup) stressGroup.innerHTML = '<span style="color:#66b3ff; font-size:0.8rem; font-weight:bold;">[ ANDROIDE SINTÉTICO: INMUNE A ESTRÉS ]</span>';
    } else {
        if (stressGroup) {
            stressGroup.innerHTML = `
                <span style="font-size: 0.8rem; font-weight: bold;">ESTRÉS:</span>
                <div style="display: flex; align-items: center; gap: 6px;">
                    <button type="button" class="action-btn" onclick="modSelectedStress(-1)" style="padding: 2px 10px; font-weight: bold; font-size: 0.85rem;">-</button>
                    <span id="inspStressText" style="font-size: 1.05rem; font-weight: bold;" class="text-warning">${c.stress || 0}</span>
                    <button type="button" class="action-btn" onclick="modSelectedStress(1)" style="padding: 2px 10px; font-weight: bold; font-size: 0.85rem;">+</button>
                    <button type="button" class="action-btn" onclick="rollSelectedPanic()" style="border-color: var(--accent-red); color: var(--accent-red); padding: 3px 10px; font-size: 0.75rem; font-weight: bold;">[ TIRAR PÁNICO ]</button>
                </div>
            `;
        }
    }

    // Conditions
    const condList = document.getElementById('inspConditionsList');
    condList.innerHTML = '';
    const activeConds = c.conditions || [];

    STANDARD_CONDITIONS.forEach(cond => {
        const isActive = activeConds.includes(cond.id);
        const pill = document.createElement('button');
        pill.type = 'button';
        pill.className = `condition-pill ${cond.danger ? 'danger' : ''} ${isActive ? 'active' : ''}`;
        pill.textContent = cond.label;
        pill.onclick = () => toggleConditionForSelected(cond.id);
        condList.appendChild(pill);
    });

    // 1) ARMAS Y ATAQUES
    renderWeaponsAndAttacks(c);

    // 2) EQUIPO Y ARMADURA
    renderGearAndArmor(c);

    // 3) HABILIDADES DE COMBATE
    renderSkillsAndStats(c);

    // Notes
    document.getElementById('inspUnitNotes').value = c.notes || '';
}

/**
 * Render Weapons & Creature Attacks
 */
function renderWeaponsAndAttacks(c) {
    const container = document.getElementById('inspWeaponsList');
    if (!container) return;
    container.innerHTML = '';

    // A) If creature has action_table (Official Alien RPG Monster Table)
    if (c.action_table && c.action_table.length > 0) {
        const tableBox = document.createElement('div');
        tableBox.innerHTML = `
            <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px;">
                <span class="text-danger" style="font-weight:bold; font-size:0.75rem;">TABLA DE ATAQUES DE CRIATURA (1D6):</span>
                <button type="button" class="action-btn text-danger" onclick="rollCreatureAction()" style="border-color:var(--accent-red); font-size:0.72rem; padding:3px 8px; font-weight:bold;">
                    [ TIRAR ATAQUE (1D6) ]
                </button>
            </div>
            <div id="creatureActionsContainer" style="border:1px solid rgba(255,51,51,0.3); background:#000; border-radius:3px; max-height:220px; overflow-y:auto;">
                ${c.action_table.map(item => `
                    <div class="creature-action-item" id="cAction_${item.result}">
                        <strong style="color:var(--accent-red); font-size:0.8rem;">[D6: ${item.result}]</strong>
                        <span style="color:var(--text-primary);">${item.action}</span>
                    </div>
                `).join('')}
            </div>
        `;
        container.appendChild(tableBox);
        return;
    }

    // B) Human / NPC Weapons from inventory or defaults
    const invText = typeof c.inventory === 'string' ? c.inventory : (Array.isArray(c.inventory) ? c.inventory.join('\n') : '');
    const weaponsFound = detectWeaponsFromInventory(invText, c);

    if (weaponsFound.length === 0) {
        container.innerHTML = `
            <div style="padding:15px; color:var(--text-secondary); font-size:0.75rem; text-align:center;">
                No tiene armas letales registradas.<br>
                <div style="margin-top:10px;">
                    <button type="button" class="action-btn" onclick="rollUnarmedAttack()" style="font-size:0.72rem; padding:4px 8px;">
                        [ ATAQUE CC DESARMADO (Daño 1) ]
                    </button>
                </div>
            </div>
        `;
        return;
    }

    weaponsFound.forEach(w => {
        const itemCard = document.createElement('div');
        itemCard.className = 'weapon-item-card';
        itemCard.innerHTML = `
            <div>
                <div class="weapon-name">${w.name}</div>
                <div class="weapon-stats">Daño: <strong style="color:var(--accent-red);">${w.damage}</strong> | Alcance: ${w.range} | ${w.type}</div>
            </div>
            <button type="button" class="action-btn" onclick="rollWeaponAttack('${w.name}', ${w.damage}, '${w.skillType}')" style="font-size:0.72rem; padding:4px 8px; border-color:var(--accent-green-bright); color:var(--accent-green-bright);">
                [ ATACAR ]
            </button>
        `;
        container.appendChild(itemCard);
    });
}

function detectWeaponsFromInventory(invText, c) {
    const list = [];
    const lower = invText.toLowerCase();

    if (lower.includes('rifle') || lower.includes('m41a') || lower.includes('asalto')) {
        list.push({ name: "Rifle de Pulso M41A", damage: 2, range: "Medio / Largo", type: "Arma de fuego", skillType: "ranged" });
    }
    if (lower.includes('pistola') || lower.includes('m4a3') || lower.includes('servicio')) {
        list.push({ name: "Pistola Automática", damage: 1, range: "Corto", type: "Arma de fuego", skillType: "ranged" });
    }
    if (lower.includes('escopeta')) {
        list.push({ name: "Escopeta Táctica", damage: 3, range: "Corto", type: "Dispersión", skillType: "ranged" });
    }
    if (lower.includes('lanzallamas')) {
        list.push({ name: "Lanzallamas Incinerador", damage: 2, range: "Corto", type: "Ígneo (Área)", skillType: "ranged" });
    }
    if (lower.includes('cuchillo') || lower.includes('machete')) {
        list.push({ name: "Cuchillo de Combate", damage: 2, range: "Cuerpo a cuerpo", type: "Filo", skillType: "close" });
    }
    if (lower.includes('granada')) {
        list.push({ name: "Granada de Fragmentación", damage: 4, range: "Corto (Área)", type: "Explosivo", skillType: "ranged" });
    }
    if (lower.includes('hidráulica') || lower.includes('garras') || lower.includes('cola')) {
        list.push({ name: "Ataque Natural / Hidráulico", damage: 3, range: "Cuerpo a cuerpo", type: "Impacto", skillType: "close" });
    }

    // Fallback if none parsed but has inventory items
    if (list.length === 0 && invText.trim().length > 0) {
        const firstLine = invText.split('\n')[0].trim();
        list.push({ name: firstLine, damage: 1, range: "Corto", type: "Equipo / Arma", skillType: "ranged" });
    }

    return list;
}

/**
 * Render Gear & Armor
 */
function renderGearAndArmor(c) {
    const armorEl = document.getElementById('inspArmorVal');
    const gearList = document.getElementById('inspGearList');

    const armorVal = c.armor || 0;
    if (armorEl) armorEl.textContent = `VALOR: ${armorVal}`;

    if (gearList) {
        gearList.innerHTML = '';
        const inv = c.inventory;
        let items = [];
        if (Array.isArray(inv)) {
            items = inv;
        } else if (typeof inv === 'string' && inv.trim().length > 0) {
            items = inv.split('\n').map(s => s.trim()).filter(s => s.length > 0);
        }

        if (items.length === 0) {
            gearList.innerHTML = '<span style="color:var(--text-secondary); font-size:0.75rem;">Sin equipo adicional.</span>';
        } else {
            items.forEach(it => {
                const pill = document.createElement('span');
                pill.className = 'gear-pill';
                pill.textContent = it;
                gearList.appendChild(pill);
            });
        }
    }
}

/**
 * Render Skills & Combat Attributes
 */
function renderSkillsAndStats(c) {
    const container = document.getElementById('inspSkillsList');
    if (!container) return;
    container.innerHTML = '';

    const skills = c.skills || {};
    const attrs = c.attributes || {};

    const combatSkills = [
        { id: 'ranged_combat', name: 'Combate a Distancia', attr: 'agility', attrName: 'Agilidad' },
        { id: 'close_combat', name: 'Combate CC', attr: 'strength', attrName: 'Fuerza' },
        { id: 'mobility', name: 'Movilidad', attr: 'agility', attrName: 'Agilidad' },
        { id: 'observation', name: 'Observación', attr: 'knowledge', attrName: 'Ingenio' },
        { id: 'stamina', name: 'Resistencia', attr: 'strength', attrName: 'Fuerza' },
        { id: 'medical_aid', name: 'Primeros Auxilios', attr: 'empathy', attrName: 'Empatía' }
    ];

    combatSkills.forEach(sk => {
        const skillVal = parseInt(skills[sk.id] || 0);
        const attrVal = parseInt(attrs[sk.attr] || 2);
        const pool = skillVal + attrVal;

        const row = document.createElement('div');
        row.className = 'skill-roll-row';
        row.innerHTML = `
            <div>
                <strong style="color:var(--text-primary);">${sk.name}:</strong> 
                <span class="text-secondary" style="font-size:0.7rem;">(+${skillVal} / ${sk.attrName} ${attrVal})</span>
            </div>
            <button type="button" class="action-btn" onclick="rollSkillCheck('${sk.name}', ${pool}, ${c.stress || 0})" style="font-size:0.7rem; padding:2px 7px;">
                [ TIRAR ${pool}D6 ]
            </button>
        `;
        container.appendChild(row);
    });
}

/**
 * DICE ROLLS FOR ALIEN RPG (Year Zero Engine)
 */
function rollWeaponAttack(weaponName, damage, skillType) {
    if (window.SFX) SFX.playDiceRoll();

    const combatants = combatState.combatants || [];
    const c = combatants.find(item => item.id === selectedCombatantId);
    if (!c) return;

    const skills = c.skills || {};
    const attrs = c.attributes || {};
    
    let baseDice = 2;
    if (skillType === 'ranged') {
        baseDice = (attrs.agility || 2) + (skills.ranged_combat || 1);
    } else {
        baseDice = (attrs.strength || 2) + (skills.close_combat || 1);
    }

    const stressDice = c.is_synthetic ? 0 : (c.stress || 0);
    const rollsBase = [];
    let successes = 0;

    for (let i = 0; i < baseDice; i++) {
        const r = Math.floor(Math.random() * 6) + 1;
        rollsBase.push(r);
        if (r === 6) successes++;
    }

    const rollsStress = [];
    let panicTriggered = false;

    for (let i = 0; i < stressDice; i++) {
        const r = Math.floor(Math.random() * 6) + 1;
        rollsStress.push(r);
        if (r === 6) successes++;
        if (r === 1) panicTriggered = true;
    }

    let msg = `🎯 ATAQUE CON ${weaponName.toUpperCase()}\n`;
    msg += `Combatiente: ${c.name}\n`;
    msg += `Dados Base (${baseDice}D6): [ ${rollsBase.join(', ')} ]\n`;
    if (stressDice > 0) {
        msg += `Dados de Estrés (${stressDice}D6): [ ${rollsStress.join(', ')} ]\n`;
    }
    msg += `------------------------------------\n`;
    msg += `ÉXITOS TOTALES (6s): ${successes}\n`;

    if (successes > 0) {
        const totalDamage = damage + (successes - 1);
        msg += `✅ ¡IMPACTO CONFIRMADO! Causa ${totalDamage} puntos de daño.\n`;
    } else {
        msg += `❌ FALLO: El disparo o golpe no alcanza al blanco.\n`;
    }

    if (panicTriggered) {
        if (window.SFX) SFX.playPanicAlarm();
        msg += `\n⚠️ ¡UN DADO DE ESTRÉS SACÓ UN 1! Se activa CHEQUEO DE PÁNICO inmediato.`;
        alert(msg);
        rollSelectedPanic();
    } else {
        if (successes > 0 && window.SFX) {
            setTimeout(() => SFX.playSuccess(), 150);
        }
        alert(msg);
    }
}

function rollSkillCheck(skillName, pool, stress) {
    if (window.SFX) SFX.playDiceRoll();

    const rollsBase = [];
    let successes = 0;

    for (let i = 0; i < pool; i++) {
        const r = Math.floor(Math.random() * 6) + 1;
        rollsBase.push(r);
        if (r === 6) successes++;
    }

    const rollsStress = [];
    let panicTriggered = false;

    for (let i = 0; i < stress; i++) {
        const r = Math.floor(Math.random() * 6) + 1;
        rollsStress.push(r);
        if (r === 6) successes++;
        if (r === 1) panicTriggered = true;
    }

    let msg = `📊 TIRADA DE ${skillName.toUpperCase()}\n`;
    msg += `Dados Base (${pool}D6): [ ${rollsBase.join(', ')} ]\n`;
    if (stress > 0) {
        msg += `Dados de Estrés (${stress}D6): [ ${rollsStress.join(', ')} ]\n`;
    }
    msg += `ÉXITOS (6s): ${successes} ${successes > 0 ? '✅ ÉXITO' : '❌ FALLO'}\n`;

    if (panicTriggered) {
        if (window.SFX) SFX.playPanicAlarm();
        msg += `⚠️ ¡SACASTE UN 1 EN DADOS DE ESTRÉS! Requiere tirada de Pánico.`;
        alert(msg);
        rollSelectedPanic();
    } else {
        if (successes > 0 && window.SFX) {
            setTimeout(() => SFX.playSuccess(), 150);
        }
        alert(msg);
    }
}

function rollSelectedArmor() {
    if (window.SFX) SFX.playArmor();

    const combatants = combatState.combatants || [];
    const c = combatants.find(item => item.id === selectedCombatantId);
    if (!c) return;

    const armorVal = parseInt(c.armor || 0);
    if (armorVal <= 0) {
        alert(`${c.name} no tiene armadura para absorber daño.`);
        return;
    }

    const rolls = [];
    let absorbed = 0;

    for (let i = 0; i < armorVal; i++) {
        const r = Math.floor(Math.random() * 6) + 1;
        rolls.push(r);
        if (r === 6) absorbed++;
    }

    alert(`🛡️ TIRADA DE ARMADURA (${c.name})\nArmadura (${armorVal}D6): [ ${rolls.join(', ')} ]\n\nABSORCIÓN DE DAÑO (6s): ${absorbed} punto(s) de daño anulados.`);
}

function rollCreatureAction() {
    if (window.SFX) SFX.playCreature();

    const combatants = combatState.combatants || [];
    const c = combatants.find(item => item.id === selectedCombatantId);
    if (!c || !c.action_table || c.action_table.length === 0) return;

    const d6 = Math.floor(Math.random() * 6) + 1;
    const actionObj = c.action_table.find(a => a.result === d6) || c.action_table[0];

    // Highlight row
    document.querySelectorAll('.creature-action-item').forEach(el => el.classList.remove('highlighted'));
    const matchedEl = document.getElementById(`cAction_${d6}`);
    if (matchedEl) {
        matchedEl.classList.add('highlighted');
        matchedEl.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    }

    alert(`👽 ATAQUE DE CRIATURA [ ${c.name.toUpperCase()} ]\n\nTIRADA D6: ${d6}\n\nACCIÓN:\n${actionObj.action}`);
}

function rollUnarmedAttack() {
    rollWeaponAttack("Golpe Desarmado", 1, "close");
}

/**
 * ACTIONS & VITAL CONTROLS FOR SELECTED
 */
async function modSelectedHp(delta) {
    const combatants = combatState.combatants || [];
    const c = combatants.find(item => item.id === selectedCombatantId);
    if (!c) return;

    const newHp = Math.max(0, Math.min(c.max_hp + 5, c.hp + delta));
    await updateCombatantData(c.id, { hp: newHp });
}

async function modHpForUnit(id, delta) {
    const combatants = combatState.combatants || [];
    const c = combatants.find(item => item.id === id);
    if (!c) return;

    const newHp = Math.max(0, Math.min(c.max_hp + 5, c.hp + delta));
    await updateCombatantData(c.id, { hp: newHp });
}

async function modSelectedStress(delta) {
    const combatants = combatState.combatants || [];
    const c = combatants.find(item => item.id === selectedCombatantId);
    if (!c || c.is_synthetic) return;

    const newStress = Math.max(0, Math.min(10, (c.stress || 0) + delta));
    await updateCombatantData(c.id, { stress: newStress });
}

async function toggleSelectedFastAction() {
    const combatants = combatState.combatants || [];
    const c = combatants.find(item => item.id === selectedCombatantId);
    if (!c) return;

    await updateCombatantData(c.id, { fast_action: !c.fast_action });
}

async function toggleSelectedSlowAction() {
    const combatants = combatState.combatants || [];
    const c = combatants.find(item => item.id === selectedCombatantId);
    if (!c) return;

    await updateCombatantData(c.id, { slow_action: !c.slow_action });
}

async function toggleConditionForSelected(condId) {
    const combatants = combatState.combatants || [];
    const c = combatants.find(item => item.id === selectedCombatantId);
    if (!c) return;

    let conds = [...(c.conditions || [])];
    if (conds.includes(condId)) {
        conds = conds.filter(x => x !== condId);
    } else {
        conds.push(condId);
    }

    await updateCombatantData(c.id, { conditions: conds });
}

async function saveSelectedNotes(notesVal) {
    const combatants = combatState.combatants || [];
    const c = combatants.find(item => item.id === selectedCombatantId);
    if (!c) return;

    await updateCombatantData(c.id, { notes: notesVal });
}

async function updateCombatantData(id, dataPayload) {
    try {
        const res = await fetch('/api/combat/update_combatant', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ id, ...dataPayload })
        });
        if (res.ok) {
            combatState = await res.json();
            renderAllCombatUI();
        }
    } catch (e) {
        console.error(e);
    }
}

/**
 * OFFICIAL ALIEN RPG PANIC ROLL
 */
function rollSelectedPanic() {
    const combatants = combatState.combatants || [];
    const c = combatants.find(item => item.id === selectedCombatantId);
    if (!c) return;
    if (c.is_synthetic) {
        alert("Los androides sintéticos son inmunes al estrés y al pánico.");
        return;
    }

    const stress = c.stress || 0;
    const d6 = Math.floor(Math.random() * 6) + 1;
    const total = d6 + stress;
    const clampedScore = Math.min(12, Math.max(1, total));
    const panicEntry = PANIC_TABLE[clampedScore] || PANIC_TABLE[12];

    if (window.SFX) {
        SFX.playDiceRoll();
        if (panicEntry.danger) {
            setTimeout(() => SFX.playPanicAlarm(), 180);
        }
    }

    const modal = document.getElementById('panicModal');
    const details = document.getElementById('panicRollDetails');
    const resultBox = document.getElementById('panicResultBox');

    if (details) {
        details.innerHTML = `
            <strong>COMBATIENTE:</strong> ${c.name.toUpperCase()}<br>
            <strong>TIRADA:</strong> 1D6 (${d6}) + ESTRÉS (${stress}) = <strong style="font-size:1.2rem; color:var(--accent-red);">${total}</strong>
        `;
    }

    if (resultBox) {
        resultBox.innerHTML = `
            <h4 style="margin:0 0 8px 0; color:${panicEntry.danger ? 'var(--accent-red)' : 'var(--accent-green-bright)'}; font-size:1rem;">
                [ RESULTADO: ${panicEntry.title} ]
            </h4>
            <p style="margin:0; font-size:0.85rem; line-height:1.4;">${panicEntry.desc}</p>
        `;
    }

    if (modal) modal.style.display = 'flex';

    if (panicEntry.danger && (!c.conditions || !c.conditions.includes('En Pánico'))) {
        toggleConditionForSelected('En Pánico');
    }
}

function closePanicModal() {
    const modal = document.getElementById('panicModal');
    if (modal) modal.style.display = 'none';
}

/**
 * DEPLOY DRAWER: TABS FOR ROSTER VS CREATURES & INSTANT ACTIONS
 */
let currentDeployTab = 'roster';

function switchDeployTab(tabType) {
    currentDeployTab = tabType;
    const btnRoster = document.getElementById('deployTabRoster');
    const btnCreature = document.getElementById('deployTabCreature');
    const titleEl = document.getElementById('deploySectionTitle');

    if (tabType === 'roster') {
        if (btnRoster) {
            btnRoster.className = 'action-btn deploy-tab-btn active';
            btnRoster.style.borderColor = 'var(--accent-green-bright)';
            btnRoster.style.color = 'var(--accent-green-bright)';
            btnRoster.style.background = 'rgba(85,255,85,0.15)';
        }
        if (btnCreature) {
            btnCreature.className = 'action-btn deploy-tab-btn';
            btnCreature.style.borderColor = 'var(--border-color)';
            btnCreature.style.color = 'var(--text-secondary)';
            btnCreature.style.background = 'transparent';
        }
        if (titleEl) {
            titleEl.textContent = 'LISTADO DE TRIPULACIÓN Y PNJ (Haz clic para añadir tarjeta al combate):';
        }
    } else {
        if (btnCreature) {
            btnCreature.className = 'action-btn deploy-tab-btn active';
            btnCreature.style.borderColor = '#a46bb3';
            btnCreature.style.color = '#fff';
            btnCreature.style.background = 'rgba(164,107,179,0.25)';
        }
        if (btnRoster) {
            btnRoster.className = 'action-btn deploy-tab-btn';
            btnRoster.style.borderColor = 'var(--border-color)';
            btnRoster.style.color = 'var(--text-secondary)';
            btnRoster.style.background = 'transparent';
        }
        if (titleEl) {
            titleEl.textContent = 'SECCIÓN DE CRIATURAS Y AMENAZAS (Haz clic para añadir tarjeta al combate):';
        }
    }

    filterDeployCharacters();
}

function toggleDeployDrawer() {
    const drawer = document.getElementById('deployDrawer');
    const btn = document.getElementById('btnDeployToggle');
    if (!drawer) return;

    if (drawer.style.display === 'none' || drawer.style.display === '') {
        drawer.style.display = 'block';
        if (btn) btn.textContent = '[ ▲ OCULTAR SELECTOR ]';
        switchDeployTab(currentDeployTab);
    } else {
        drawer.style.display = 'none';
        if (btn) btn.textContent = '[ + DESPLEGAR COMBATIENTES ▾ ]';
    }
}

function filterDeployCharacters() {
    const searchInput = document.getElementById('deploySearchInput');
    const factionSelect = document.getElementById('deployFactionFilter');

    const query = (searchInput ? searchInput.value : '').toLowerCase().trim();
    const faction = (factionSelect ? factionSelect.value : 'ALL').toUpperCase();

    document.querySelectorAll('.deploy-unit-card').forEach(card => {
        const isCreatureCard = (card.getAttribute('data-is-creature') === 'true');
        const name = (card.getAttribute('data-name') || '').toLowerCase();
        const role = (card.getAttribute('data-role') || '').toLowerCase();
        const cardFaction = (card.getAttribute('data-faction') || '').toUpperCase();

        // 1. Tab filter: ROSTER vs CREATURE
        let tabMatch = (currentDeployTab === 'creature') ? isCreatureCard : !isCreatureCard;

        // 2. Faction filter
        let factionMatch = (faction === 'ALL') || cardFaction.includes(faction);

        // 3. Search query
        let textMatch = !query || name.includes(query) || role.includes(query) || cardFaction.toLowerCase().includes(query);

        if (tabMatch && factionMatch && textMatch) {
            card.style.display = 'flex';
        } else {
            card.style.display = 'none';
        }
    });
}

async function addCombatantFromCharId(charId) {
    try {
        const res = await fetch('/api/combat/add_combatant', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ char_id: charId })
        });
        if (res.ok) {
            combatState = await res.json();
            const combatants = combatState.combatants || [];
            if (combatants.length > 0) {
                // Select newly added combatant
                const newlyAdded = combatants.find(c => String(c.char_id) === String(charId)) || combatants[combatants.length - 1];
                selectedCombatantId = newlyAdded.id;
            }
            renderAllCombatUI();
        }
    } catch (e) {
        console.error("Error adding combatant:", e);
    }
}

async function removeCombatant(id) {
    try {
        const res = await fetch('/api/combat/remove_combatant', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ id })
        });
        if (res.ok) {
            combatState = await res.json();
            if (selectedCombatantId === id) {
                const combatants = combatState.combatants || [];
                selectedCombatantId = combatants.length > 0 ? combatants[0].id : null;
            }
            renderAllCombatUI();
        }
    } catch (e) {
        console.error("Error removing combatant:", e);
    }
}

async function promptChangeCard(id, currentCard) {
    const newCard = prompt(`Nueva carta de iniciativa (1 a 10) para este combatiente:`, currentCard);
    if (!newCard || isNaN(parseInt(newCard))) return;

    await updateCombatantData(id, { card: parseInt(newCard) });
}

async function swapInitiativeCards(id1, id2) {
    try {
        const res = await fetch('/api/combat/swap_initiative', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ id1, id2 })
        });
        if (res.ok) {
            combatState = await res.json();
            renderAllCombatUI();
        }
    } catch (e) {
        console.error(e);
    }
}

/**
 * ROUND AND TURN CONTROLS
 */
async function toggleCombatActive() {
    try {
        const res = await fetch('/api/combat/toggle', { method: 'POST' });
        if (res.ok) {
            combatState = await res.json();
            const combatants = combatState.combatants || [];
            if (combatants.length > 0) {
                selectedCombatantId = combatants[combatState.current_turn_index].id;
            }
            renderAllCombatUI();
        }
    } catch (e) {
        console.error(e);
    }
}

async function combatNextTurn() {
    await saveCurrentRoundLogSilently();
    if (window.SFX) SFX.playMotionTracker();

    const combatants = combatState.combatants || [];
    const isLastTurn = combatants.length > 0 && combatState.current_turn_index >= combatants.length - 1;

    if (isLastTurn) {
        openEndRoundModal();
        return;
    }

    try {
        const res = await fetch('/api/combat/next', { method: 'POST' });
        if (res.ok) {
            combatState = await res.json();
            const updatedCombatants = combatState.combatants || [];
            if (updatedCombatants.length > 0) {
                const activeC = updatedCombatants[combatState.current_turn_index];
                if (activeC) selectedCombatantId = activeC.id;
            }
            renderAllCombatUI();
        }
    } catch (e) {
        console.error(e);
    }
}

/**
 * MODAL FINALIZAR ASALTO (ROUND)
 */
function openEndRoundModal() {
    const modal = document.getElementById('endRoundModal');
    if (!modal) return;
    
    const currRnd = combatState.round || 1;
    const nextRnd = currRnd + 1;
    
    const currEl = document.getElementById('modalCurrentRoundNum');
    const nextEl = document.getElementById('modalNextRoundNum');
    const descEl = document.getElementById('modalRoundStatusDesc');
    const noteEl = document.getElementById('modalRoundNote');
    
    if (currEl) currEl.textContent = `#${currRnd}`;
    if (nextEl) nextEl.textContent = `Asalto #${nextRnd}`;
    if (noteEl) noteEl.value = '';
    
    const combatants = combatState.combatants || [];
    const remaining = combatants.length - 1 - (combatState.current_turn_index || 0);
    
    if (descEl) {
        if (combatants.length === 0) {
            descEl.innerHTML = `¿Deseas concluir el asalto actual y avanzar al <strong style="color: var(--accent-amber);">Asalto #${nextRnd}</strong>?`;
        } else if (remaining > 0) {
            descEl.innerHTML = `Aún quedan <strong>${remaining} combatiente(s)</strong> con turnos pendientes en este asalto.<br>¿Deseas concluir inmediatamente el Asalto #${currRnd} y avanzar al <strong style="color: var(--accent-amber);">Asalto #${nextRnd}</strong>?`;
        } else {
            descEl.innerHTML = `Todos los combatientes han completado su turno en este asalto.<br>¿Deseas concluir el Asalto #${currRnd} y comenzar el <strong style="color: var(--accent-amber);">Asalto #${nextRnd}</strong>?`;
        }
    }
    
    modal.style.display = 'flex';
    if (window.SFX) SFX.playTab();

    const defaultBtn = document.getElementById('btnConfirmEndRoundKeep');
    if (defaultBtn) defaultBtn.focus();
}

function closeEndRoundModal() {
    const modal = document.getElementById('endRoundModal');
    if (modal) modal.style.display = 'none';
}

async function confirmEndRound(reshuffle = false) {
    closeEndRoundModal();
    await saveCurrentRoundLogSilently();
    
    const noteEl = document.getElementById('modalRoundNote');
    const additionalNote = noteEl ? noteEl.value : '';

    if (window.SFX) {
        if (reshuffle) SFX.playShuffle();
        else SFX.playMotionTracker();
    }

    try {
        const res = await fetch('/api/combat/end_round', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                reshuffle: reshuffle,
                log_text: additionalNote
            })
        });

        if (res.ok) {
            combatState = await res.json();
            const combatants = combatState.combatants || [];
            if (combatants.length > 0) {
                selectedCombatantId = combatants[0].id;
            }
            renderAllCombatUI();
        }
    } catch (e) {
        console.error("Error finalizing combat round:", e);
    }
}

async function combatPrevTurn() {
    if (window.SFX) SFX.playMotionTracker();

    try {
        const res = await fetch('/api/combat/prev', { method: 'POST' });
        if (res.ok) {
            combatState = await res.json();
            const combatants = combatState.combatants || [];
            if (combatants.length > 0) {
                const activeC = combatants[combatState.current_turn_index];
                if (activeC) selectedCombatantId = activeC.id;
            }
            renderAllCombatUI();
        }
    } catch (e) {
        console.error(e);
    }
}

async function combatRollInitiative() {
    if (window.SFX) SFX.playShuffle();

    try {
        const res = await fetch('/api/combat/roll_initiative', { method: 'POST' });
        if (res.ok) {
            combatState = await res.json();
            const combatants = combatState.combatants || [];
            if (combatants.length > 0) {
                selectedCombatantId = combatants[0].id;
            }
            renderAllCombatUI();
        }
    } catch (e) {
        console.error("Error rolling initiative:", e);
    }
}

async function combatResetBoard() {
    try {
        const res = await fetch('/api/combat/reset', { method: 'POST' });
        if (res.ok) {
            combatState = await res.json();
            selectedCombatantId = null;
            renderAllCombatUI();
        }
    } catch (e) {
        console.error("Error resetting board:", e);
    }
}

/**
 * SITREP / ROUND LOG OPERATIONS
 */
function renderSitrep() {
    const titleEl = document.getElementById('currentRoundSitrepTitle');
    const textEl = document.getElementById('currentRoundLogText');
    const prevContainer = document.getElementById('previousRoundsLogContainer');

    const currentRnd = combatState.round || 1;
    if (titleEl) titleEl.textContent = `ANOTACIONES DEL ASALTO #${currentRnd}:`;
    if (textEl) {
        textEl.value = (combatState.round_logs && combatState.round_logs[String(currentRnd)]) || '';
    }

    if (prevContainer) {
        prevContainer.innerHTML = '';
        const logs = combatState.round_logs || {};
        const roundKeys = Object.keys(logs).map(k => parseInt(k)).filter(k => k < currentRnd).sort((a, b) => b - a);

        if (roundKeys.length === 0) {
            prevContainer.innerHTML = `<div style="padding: 10px; color: var(--text-secondary); font-size: 0.72rem; text-align: center;">No hay registros de asaltos previos.</div>`;
        } else {
            roundKeys.forEach(rnd => {
                const item = document.createElement('div');
                item.className = 'sitrep-log-item';
                item.innerHTML = `
                    <div style="color: var(--accent-warning); font-weight: bold; margin-bottom: 2px;">ASALTO #${rnd}</div>
                    <div style="color: var(--text-secondary); white-space: pre-wrap;">${logs[String(rnd)]}</div>
                `;
                prevContainer.appendChild(item);
            });
        }
    }
}

async function saveCurrentRoundLog() {
    const textEl = document.getElementById('currentRoundLogText');
    if (!textEl) return;
    const text = textEl.value;

    try {
        const res = await fetch('/api/combat/log_round', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ round: combatState.round, text })
        });
        if (res.ok) {
            combatState = await res.json();
            renderSitrep();
            alert("Anotación de asalto guardada.");
        }
    } catch (e) {
        console.error(e);
    }
}

async function saveCurrentRoundLogSilently() {
    const textEl = document.getElementById('currentRoundLogText');
    if (!textEl) return;
    const text = textEl.value;
    try {
        await fetch('/api/combat/log_round', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ round: combatState.round, text })
        });
    } catch (e) {
        console.error(e);
    }
}

async function summarizeCombatSitrep() {
    const textEl = document.getElementById('currentRoundLogText');
    const logs = combatState.round_logs || {};
    let fullLog = '';

    Object.keys(logs).sort((a,b) => parseInt(a)-parseInt(b)).forEach(rnd => {
        fullLog += `ASALTO ${rnd}:\n${logs[rnd]}\n\n`;
    });
    if (textEl && textEl.value.trim().length > 0) {
        fullLog += `ASALTO ACTUAL (${combatState.round}):\n${textEl.value}\n`;
    }

    if (!fullLog.trim()) {
        alert("Escribe alguna anotación en los asaltos antes de solicitar el informe de MU/TH/UR.");
        return;
    }

    const summaryBox = document.getElementById('combatAiSummaryBox');
    const summaryText = document.getElementById('combatAiSummaryText');
    if (summaryBox) summaryBox.style.display = 'block';
    if (summaryText) summaryText.textContent = "PROCESANDO TELEMETRÍA Y LOGS DE COMBATE...";

    try {
        const res = await fetch('/api/muthur/summarize', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ log: fullLog })
        });
        const data = await res.json();
        if (data.summary) {
            summaryText.textContent = data.summary;
        } else {
            summaryText.textContent = data.error || "No se pudo generar el informe.";
        }
    } catch (e) {
        if (summaryText) summaryText.textContent = "ERROR AL COMUNICAR CON MU/TH/UR: " + e;
    }
}

// Global Keyboard shortcut: Spacebar or 'N' for next turn, Modal handlers
document.addEventListener('keydown', function(e) {
    const modal = document.getElementById('endRoundModal');
    if (modal && modal.style.display === 'flex') {
        if (e.key === 'Escape') {
            e.preventDefault();
            closeEndRoundModal();
            return;
        }
        if (e.key === 'Enter' && e.target.tagName !== 'TEXTAREA') {
            e.preventDefault();
            confirmEndRound(false);
            return;
        }
    }

    if (['INPUT', 'TEXTAREA', 'SELECT'].includes(document.activeElement.tagName)) return;
    if (combatState.active) {
        if (e.key === ' ' || e.key.toLowerCase() === 'n') {
            e.preventDefault();
            combatNextTurn();
        }
    }
});

document.addEventListener('DOMContentLoaded', function() {
    fetchCombatState();
    switchDeployTab('roster');
});
