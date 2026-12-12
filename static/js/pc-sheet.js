/**
 * RPG Campaign Dashboard - Alien RPG Player Character (PC) Sheet Engine
 * Real-time survival trackers, Year Zero dice roller, inventory & weapon cards
 */

(function(window) {
    'use strict';

    // Canonical Alien RPG Critical Injuries Table (11 - 66)
    const CRITICAL_INJURIES_DB = [
        { roll: "11", injury: "Sin efecto", lethal: false, time_limit: "-", effect: "Solo un susto. Te levantas de inmediato.", healing_time: "-" },
        { roll: "12", injury: "Aturdido", lethal: false, time_limit: "-", effect: "Pierdes tu siguiente acción lenta.", healing_time: "-" },
        { roll: "13", injury: "Viento cortado", lethal: false, time_limit: "-", effect: "Te falta el aire. Pierdes 1 acción por 1 asalto.", healing_time: "-" },
        { roll: "14", injury: "Caída derribada", lethal: false, time_limit: "-", effect: "Caes al suelo. Debes gastar acción rápida para levantarte.", healing_time: "-" },
        { roll: "15", injury: "Desarmado", lethal: false, time_limit: "-", effect: "Sueltas lo que llevas en la mano.", healing_time: "-" },
        { roll: "16", injury: "Nariz rota", lethal: false, time_limit: "-", effect: "+1 a tiradas de Manipulación en tu contra.", healing_time: "1D6 días" },
        { roll: "21", injury: "Dientes rotos", lethal: false, time_limit: "-", effect: "+1 a tiradas de Manipulación en tu contra.", healing_time: "1D6 días" },
        { roll: "22", injury: "Esguince de tobillo", lethal: false, time_limit: "-", effect: "Velocidad reducida a la mitad. -2 a Movilidad.", healing_time: "2D6 días" },
        { roll: "23", injury: "Dedos rotos", lethal: false, time_limit: "-", effect: "-2 a Combate a distancia y Combate cuerpo a cuerpo con esa mano.", healing_time: "2D6 días" },
        { roll: "24", injury: "Ojo morado", lethal: false, time_limit: "-", effect: "-2 a Observación y Combate a distancia.", healing_time: "1D6 días" },
        { roll: "25", injury: "Laceración profunda", lethal: false, time_limit: "-", effect: "-1 a todas las tiradas de Agilidad.", healing_time: "2D6 días" },
        { roll: "26", injury: "Quemadura superficial", lethal: false, time_limit: "-", effect: "+1 al daño por estrés en cada situación de peligro.", healing_time: "1D6 días" },
        { roll: "31", injury: "Quemadura grave", lethal: false, time_limit: "-", effect: "-2 a todas las habilidades basadas en Agilidad y Fuerza.", healing_time: "2D6 días" },
        { roll: "32", injury: "Conmoción cerebral", lethal: false, time_limit: "-", effect: "-2 a todas las habilidades basadas en Ingenio.", healing_time: "1D6 días" },
        { roll: "33", injury: "Tímpano roto", lethal: false, time_limit: "-", effect: "-2 a Observación y tiradas de audición.", healing_time: "3D6 días" },
        { roll: "34", injury: "Costillas rotas", lethal: false, time_limit: "-", effect: "-2 a Movilidad y Resistencia.", healing_time: "2D6 días" },
        { roll: "35", injury: "Hombro dislocado", lethal: false, time_limit: "-", effect: "Brazo inutilizado hasta recolocarlo (Primeros auxilios).", healing_time: "1D6 días" },
        { roll: "36", injury: "Pie aplastado", lethal: false, time_limit: "-", effect: "No puedes correr. -2 a Movilidad.", healing_time: "3D6 días" },
        { roll: "41", injury: "Brazo fracturado", lethal: false, time_limit: "-", effect: "Brazo completamente inutilizado.", healing_time: "3D6 días" },
        { roll: "42", injury: "Pierna fracturada", lethal: false, time_limit: "-", effect: "Solo puedes arrastrarte.", healing_time: "4D6 días" },
        { roll: "43", injury: "Lesión facial severa", lethal: false, time_limit: "-", effect: "-2 a Manipulación y Mando permanentemente.", healing_time: "3D6 días" },
        { roll: "44", injury: "Ojo cegado", lethal: false, time_limit: "-", effect: "-2 permanente a Combate a Distancia y Observación.", healing_time: "Permanente" },
        { roll: "45", injury: "Oído sordo", lethal: false, time_limit: "-", effect: "-2 permanente a Observación.", healing_time: "Permanente" },
        { roll: "46", injury: "Mano amputada", lethal: false, time_limit: "-", effect: "Pierdes la mano. No puedes usar armas a dos manos.", healing_time: "Permanente" },
        { roll: "51", injury: "Pie amputado", lethal: false, time_limit: "-", effect: "Pierdes el pie. Requiere prótesis o muleta.", healing_time: "Permanente" },
        { roll: "52", injury: "Arteria cortada", lethal: true, time_limit: "1D6 asaltos", effect: "Hemorragia masiva. Mueres al expirar el límite si no recibes ayuda médica.", healing_time: "2D6 días" },
        { roll: "53", injury: "Hemorragia interna", lethal: true, time_limit: "1 día", effect: "Dolor insoportable y debilidad. Muerte al expirar el plazo sin cirugía.", healing_time: "2D6 días" },
        { roll: "54", injury: "Pulmón perforado", lethal: true, time_limit: "1D6 asaltos", effect: "Asfixia con sangre. -2 a todo hasta recibir ayuda médica.", healing_time: "3D6 días" },
        { roll: "55", injury: "Columna fracturada", lethal: false, time_limit: "-", effect: "Parálisis de cintura para abajo.", healing_time: "Permanente" },
        { roll: "56", injury: "Cuello fracturado", lethal: true, time_limit: "1D6 días", effect: "Parálisis total. Cualquier movimiento brusco causa la muerte.", healing_time: "Permanente" },
        { roll: "61", injury: "Órgano vital desgarrado", lethal: true, time_limit: "1D6 asaltos", effect: "Muerte inminente sin intervención quirúrgica inmediata.", healing_time: "4D6 días" },
        { roll: "62", injury: "Cráneo fracturado", lethal: true, time_limit: "1 día", effect: "Coma. Muerte si no se reduce la presión intracraneal.", healing_time: "3D6 días" },
        { roll: "63", injury: "Garganta aplastada", lethal: true, time_limit: "1D6 asaltos", effect: "Asfixia total inmediata.", healing_time: "2D6 días" },
        { roll: "64", injury: "Decapitación", lethal: true, time_limit: "Inmediato", effect: "Muerte instantánea. Tu personaje es destruido.", healing_time: "Muerte" },
        { roll: "65", injury: "Tórax atravesado", lethal: true, time_limit: "Inmediato", effect: "Muerte instantánea por daño letal masivo.", healing_time: "Muerte" },
        { roll: "66", injury: "Muerte cerebral / Desmembrado", lethal: true, time_limit: "Inmediato", effect: "Muerte biológica irreversible instantánea.", healing_time: "Muerte" }
    ];

    // Canonical Alien RPG Panic Table (Roll 1D6 + Current Stress)
    const PANIC_TABLE = {
        1: { title: "MANTENER EL CONTROL", desc: "Consigues mantener los nervios a raya. No sufres ningún efecto adverso y la situación sigue bajo control.", danger: false },
        2: { title: "MANTENER EL CONTROL", desc: "Consigues mantener los nervios a raya. No sufres ningún efecto adverso y la situación sigue bajo control.", danger: false },
        3: { title: "MANTENER EL CONTROL", desc: "Consigues mantener los nervios a raya. No sufres ningún efecto adverso y la situación sigue bajo control.", danger: false },
        4: { title: "MANTENER EL CONTROL", desc: "Consigues mantener los nervios a raya. No sufres ningún efecto adverso y la situación sigue bajo control.", danger: false },
        5: { title: "MANTENER EL CONTROL", desc: "Consigues mantener los nervios a raya. No sufres ningún efecto adverso y la situación sigue bajo control.", danger: false },
        6: { title: "MANTENER EL CONTROL", desc: "Consigues mantener los nervios a raya. No sufres ningún efecto adverso y la situación sigue bajo control.", danger: false },
        7: { title: "TIC NERVIOSO", desc: "Te tiembla el pulso o los párpados. Tu nivel de estrés y el de todos los aliados cercanos aumenta en +1.", danger: false, add_stress: true },
        8: { title: "TEMBLOR INCONTROLABLE", desc: "Te tiemblan las manos incontrolablemente. Pierdes tu acción lenta de este asalto (o de tu siguiente turno).", danger: true },
        9: { title: "SOLTAR OBJETO", desc: "Del sobresalto dejas caer al suelo inmediatamente lo que tengas en las manos. Tu nivel de estrés aumenta en +1.", danger: true, add_stress: true },
        10: { title: "PARALIZADO DE TERROR", desc: "Te paralizas por completo durante 1 asalto. Pierdes todas tus acciones.", danger: true },
        11: { title: "BUSCAR COBERTURA", desc: "Huyes despavorido hacia la cobertura más cercana. Debes gastar tus acciones en esconderte. Tu nivel de estrés aumenta en +1.", danger: true, add_stress: true },
        12: { title: "GRITO DE PÁNICO", desc: "Gritas descontrolado presa del terror más absoluto. Tu nivel de estrés y el de todos los aliados que puedan oírte aumenta en +1.", danger: true, add_stress: true },
        13: { title: "HUIDA DESESPERADA", desc: "Huyes a máxima velocidad en dirección opuesta a la fuente del peligro durante 1 asalto completo.", danger: true },
        14: { title: "FRENESÍ PSICÓTICO", desc: "Pierdes la cabeza y atacas con furia ciega sin control a la amenaza o ser vivo más cercano.", danger: true },
        15: { title: "CATATONIA TOTAL", desc: "Te desplomas en el suelo en posición fetal, totalmente en shock e indefenso hasta ser calmado por un aliado con Mando.", danger: true }
    };

    let activeWeaponIndex = 0;

    /**
     * Helper to update character fields via AJAX
     */
    window.updatePcField = async function(field, value) {
        if (!window.currentCharId) return;
        try {
            const res = await fetch(`/api/character/${window.currentCharId}/update_pc_sheet`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ [field]: value })
            });
            if (res.ok) {
                const data = await res.json();
                if (data.character) {
                    window.characterData = data.character;
                }
            }
        } catch (e) {
            console.error("Error updating PC field:", e);
        }
    };

    /**
     * Vitals Trackers: Stress, Health, Radiation, Story Points, XP
     */
    window.setStressLevel = function(val) {
        val = Math.max(0, Math.min(10, parseInt(val) || 0));
        if (window.SFX) {
            if (val >= 8) SFX.playAlarm();
            else SFX.playClick();
        }
        const disp = document.getElementById('stressValueDisplay');
        if (disp) disp.textContent = val;

        const container = document.getElementById('stressPipsContainer');
        if (container) {
            const btns = container.querySelectorAll('.alien-pip-btn');
            btns.forEach((btn, idx) => {
                const num = idx + 1;
                if (num <= val) btn.classList.add('active-stress');
                else btn.classList.remove('active-stress');
            });
        }
        if (window.characterData) window.characterData.stress = val;
        updatePcField('stress', val);
    };

    window.setRadiationLevel = function(val) {
        val = Math.max(0, Math.min(10, parseInt(val) || 0));
        if (window.SFX) SFX.playClick();
        const disp = document.getElementById('radValueDisplay');
        if (disp) disp.textContent = val;

        const container = document.querySelector('.alien-panel:has(#radValueDisplay) .alien-tracker-row');
        if (container) {
            const btns = container.querySelectorAll('.alien-pip-btn');
            btns.forEach((btn, idx) => {
                const num = idx + 1;
                if (num <= val) btn.classList.add('active-rad');
                else btn.classList.remove('active-rad');
            });
        }
        if (window.characterData) window.characterData.radiation = val;
        updatePcField('radiation', val);
    };

    window.setStoryPoints = function(val) {
        val = Math.max(0, Math.min(3, parseInt(val) || 0));
        if (window.SFX) SFX.playTab();
        const disp = document.getElementById('storyPointsDisplay');
        if (disp) disp.textContent = val;

        const container = document.querySelector('.alien-panel:has(#storyPointsDisplay) .alien-tracker-row');
        if (container) {
            const btns = container.querySelectorAll('.alien-pip-btn');
            btns.forEach((btn, idx) => {
                const num = idx + 1;
                if (num <= val) btn.classList.add('active-story');
                else btn.classList.remove('active-story');
            });
        }
        if (window.characterData) window.characterData.story_points = val;
        updatePcField('story_points', val);
    };

    window.setXp = function(val) {
        val = Math.max(0, Math.min(10, parseInt(val) || 0));
        if (window.SFX) SFX.playClick();
        const disp = document.getElementById('xpDisplay');
        if (disp) disp.textContent = val;

        const container = document.querySelector('.alien-panel:has(#xpDisplay) .alien-tracker-row');
        if (container) {
            const btns = container.querySelectorAll('.alien-pip-btn');
            btns.forEach((btn, idx) => {
                const num = idx + 1;
                if (num <= val) btn.classList.add('active-xp');
                else btn.classList.remove('active-xp');
            });
        }
        if (window.characterData) window.characterData.experience = val;
        updatePcField('experience', val);
    };

    /**
     * Conditions
     */
    window.toggleCondition = function(condKey) {
        const btn = document.getElementById(`cond-${condKey}`);
        if (!btn) return;
        const isActive = btn.classList.contains('active');
        const newState = !isActive;

        if (newState) {
            btn.classList.add('active');
            if (window.SFX) SFX.playClick();
        } else {
            btn.classList.remove('active');
            if (window.SFX) SFX.playClick();
        }

        if (!window.characterData.conditions) window.characterData.conditions = {};
        window.characterData.conditions[condKey] = newState;

        updatePcField('conditions', { [condKey]: newState });
    };

    /**
     * Consumables (Air, Food, Power, Water)
     */
    window.stepConsumable = function(consKey, delta) {
        const el = document.getElementById(`cons-${consKey}`);
        if (!el) return;
        let cur = parseInt(el.textContent) || 0;
        cur = Math.max(0, cur + delta);
        el.textContent = cur;

        if (window.SFX) SFX.playClick();

        if (!window.characterData.consumables) window.characterData.consumables = {};
        window.characterData.consumables[consKey] = cur;

        updatePcField('consumables', { [consKey]: cur });
    };

    /**
     * Health (Pips)
     */
    window.renderPcHpPips = function() {
        const container = document.getElementById('pcHpPipsContainer');
        if (!container) return;

        const c = window.characterData || {};
        const maxHp = parseInt((c.attributes || {}).strength) || 2;
        const curHp = (c.current_hp !== undefined && c.current_hp !== null) ? parseInt(c.current_hp) : maxHp;
        const wounds = Math.max(0, maxHp - curHp);

        const valDisp = document.getElementById('hpValueDisplay');
        if (valDisp) valDisp.textContent = `${curHp} / ${maxHp}`;

        container.innerHTML = '';
        for (let i = 1; i <= maxHp; i++) {
            const box = document.createElement('div');
            box.className = 'alien-pip-btn';
            const isWounded = (i <= wounds);

            if (isWounded) {
                box.style.background = 'rgba(211, 47, 47, 0.45)';
                box.style.borderColor = 'var(--accent-red)';
                box.style.color = '#fff';
                box.innerHTML = '✕';
                box.title = `Herida ${i} marcada (Click para curar)`;
            } else {
                box.style.background = 'rgba(69, 183, 102, 0.25)';
                box.style.borderColor = 'var(--accent-green-bright)';
                box.style.color = 'var(--accent-green-bright)';
                box.innerHTML = `${maxHp - i + 1}`;
                box.title = `Salud ${maxHp - i + 1} (Click para recibir daño)`;
            }

            box.onclick = function() {
                const newWounds = isWounded ? (i - 1) : i;
                const targetHp = Math.max(0, maxHp - newWounds);
                setPcHp(targetHp);
            };

            container.appendChild(box);
        }
    };

    window.setPcHp = async function(targetHp) {
        if (!window.currentCharId) return;
        if (window.SFX) {
            if (targetHp === 0) SFX.playAlarm();
            else SFX.playClick();
        }
        try {
            const res = await fetch(`/api/character/${window.currentCharId}/hp`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ new_hp: targetHp })
            });
            if (res.ok) {
                const data = await res.json();
                if (window.characterData) window.characterData.current_hp = data.current_hp;
                renderPcHpPips();
            }
        } catch (e) {
            console.error("Error updating HP:", e);
        }
    };

    /**
     * Year Zero Engine Dice Roller & SFX
     */
    function rollD6() {
        return Math.floor(Math.random() * 6) + 1;
    }

    window.rollSimpleDice = function(sides) {
        if (window.SFX) SFX.playDiceRoll();
        const res = Math.floor(Math.random() * sides) + 1;
        showDiceResultModal(`Tirada de 1D${sides}`, `
            <div style="font-size: 2.2rem; font-weight: bold; color: #00e5ff; text-align: center; margin: 15px 0;">
                [ ${res} ]
            </div>
            <div style="color: var(--text-secondary); text-align: center; font-size: 0.75rem;">Resultado obtenido con 1D${sides}.</div>
        `);
    };

    window.rollMultipleD6 = function(count) {
        if (window.SFX) SFX.playDiceRoll();
        const rolls = [];
        let total = 0;
        for (let i = 0; i < count; i++) {
            const r = rollD6();
            rolls.push(r);
            total += r;
        }
        showDiceResultModal(`Tirada de ${count}D6`, `
            <div style="font-size: 1.5rem; font-weight: bold; color: #00e5ff; text-align: center; margin: 10px 0;">
                Dados: [ ${rolls.join(', ')} ]
            </div>
            <div style="text-align: center; font-size: 1.1rem; color: var(--accent-amber); font-weight: bold;">
                Total: ${total}
            </div>
        `);
    };

    window.rollD66 = function() {
        if (window.SFX) SFX.playDiceRoll();
        const d1 = rollD6();
        const d2 = rollD6();
        const d66 = `${d1}${d2}`;
        showDiceResultModal(`Tirada D66 (Alien RPG)`, `
            <div style="font-size: 2.5rem; font-weight: bold; color: var(--accent-amber); text-align: center; margin: 10px 0;">
                [ ${d66} ]
            </div>
            <div style="color: var(--text-secondary); text-align: center; font-size: 0.78rem;">
                Decenas: ${d1} &nbsp;|&nbsp; Unidades: ${d2}
            </div>
        `);
        return d66;
    };

    window.rollArmor = function(armorRating) {
        if (armorRating === undefined || armorRating === null || parseInt(armorRating) <= 0) {
            const input = document.getElementById('pcArmorInput');
            if (input) armorRating = parseInt(input.value) || 0;
        } else {
            armorRating = parseInt(armorRating) || 0;
        }

        if (armorRating <= 0) {
            showDiceResultModal(`🛡️ TIRADA DE BLINDAJE (ARMOR)`, `
                <div style="text-align: center; padding: 10px;">
                    <div style="color: var(--accent-amber); font-weight: bold; font-size: 1rem; margin-bottom: 8px;">
                        ⚠️ BLINDAJE ACTUAL: 0
                    </div>
                    <div style="font-size: 0.8rem; color: var(--text-secondary); margin-bottom: 15px; line-height: 1.4;">
                        El personaje no tiene puntos de blindaje asignados en la casilla <strong>ARMOR RATING</strong>.<br>
                        Introduce un valor numérico o elige cuántos dados de armadura deseas tirar ahora mismo:
                    </div>
                    <div style="display: flex; gap: 8px; justify-content: center; flex-wrap: wrap;">
                        ${[1, 2, 3, 4, 5, 6, 8, 10].map(n => `
                            <button type="button" class="action-btn" onclick="rollArmor(${n})" style="border-color:#00e5ff; color:#00e5ff; padding: 5px 12px; font-weight: bold;">
                                ${n}D6
                            </button>
                        `).join('')}
                    </div>
                </div>
            `);
            return;
        }

        if (window.SFX) SFX.playDiceRoll();
        const rolls = [];
        let successes = 0;
        for (let i = 0; i < armorRating; i++) {
            const r = rollD6();
            rolls.push(r);
            if (r === 6) successes++;
        }

        showDiceResultModal(`🛡️ Tirada de Blindaje (${armorRating}D6)`, `
            <div style="margin: 10px 0; font-size: 0.8rem; color: var(--text-secondary);">
                DADOS DE BLINDAJE LANZADOS (${armorRating}D6):
            </div>
            <div style="font-size: 1.35rem; font-weight: bold; color: #fff; margin: 8px 0; letter-spacing: 2px;">
                [ ${rolls.map(r => r === 6 ? `<span style="color:#00e5ff; text-shadow:0 0 8px #00e5ff;">6 (🛡️)</span>` : r).join(', ')} ]
            </div>
            <div style="margin-top: 14px; padding: 12px; border-radius: 4px; background: ${successes > 0 ? 'rgba(0, 229, 255, 0.15)' : 'rgba(211, 47, 47, 0.18)'}; border: 1px solid ${successes > 0 ? '#00e5ff' : 'var(--accent-red)'};">
                <div style="font-size: 1.15rem; font-weight: bold; color: ${successes > 0 ? '#00e5ff' : 'var(--accent-red)'};">
                    ${successes > 0 ? `🛡️ ¡DAÑO ABSORBIDO! Reducidos ${successes} punto(s) de daño.` : `❌ Blindaje superado (0 éxitos). El ataque penetra por completo.`}
                </div>
                <div style="font-size: 0.75rem; color: var(--text-secondary); margin-top: 4px;">
                    Cada '6' en dados de blindaje anula 1 punto de daño infligido.
                </div>
            </div>
        `);
    };

    window.rollPanicCheck = function() {
        if (window.SFX) SFX.playAlarm();
        
        let stress = 0;
        const stressDisp = document.getElementById('stressValueDisplay');
        if (stressDisp && stressDisp.textContent) {
            stress = parseInt(stressDisp.textContent) || 0;
        } else if (window.characterData && window.characterData.stress !== undefined) {
            stress = parseInt(window.characterData.stress) || 0;
        }

        const d = rollD6();
        const total = d + stress;
        const panicKey = Math.min(15, total);
        const entry = PANIC_TABLE[panicKey] || PANIC_TABLE[15];

        let stressGain = 0;
        if (entry.add_stress) {
            stressGain = 1;
            if (typeof window.setStressLevel === 'function') {
                window.setStressLevel(stress + 1);
            }
        }

        showDiceResultModal(`⚠️ CHEQUEO DE PÁNICO (1D6 + ESTRÉS)`, `
            <div style="display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid rgba(255,255,255,0.15); padding-bottom: 8px; margin-bottom: 12px; font-size: 0.95rem;">
                <span>🎲 Dado 1D6: <strong style="color: #00e5ff; font-size: 1.15rem;">${d}</strong></span>
                <span>⚡ Estrés actual: <strong style="color: var(--accent-warning); font-size: 1.15rem;">+${stress}</strong></span>
                <span style="font-size: 1.25rem; font-weight: bold; color: ${total >= 7 ? 'var(--accent-red)' : 'var(--accent-green-bright)'};">
                    TOTAL: ${total}
                </span>
            </div>

            <div style="background: ${total >= 7 ? 'rgba(211, 47, 47, 0.18)' : 'rgba(69, 183, 102, 0.15)'}; border: 1px solid ${total >= 7 ? 'var(--accent-red)' : 'var(--accent-green-bright)'}; padding: 12px; border-radius: 4px;">
                <div style="font-size: 1.1rem; font-weight: bold; color: ${total >= 7 ? 'var(--accent-red)' : 'var(--accent-green-bright)'}; margin-bottom: 6px; letter-spacing: 1px;">
                    ${total <= 6 ? `✅ RESULTADO #${panicKey}: ${entry.title}` : `⚠️ RESULTADO #${panicKey}: ${entry.title}`}
                </div>
                <div style="font-size: 0.85rem; color: var(--text-primary); line-height: 1.5;">
                    ${entry.desc}
                </div>
            </div>

            ${stressGain > 0 ? `
                <div style="margin-top: 10px; background: rgba(255, 170, 0, 0.15); border: 1px solid var(--accent-amber); padding: 8px; border-radius: 4px; font-size: 0.8rem; color: var(--accent-amber);">
                    ⚡ <strong>Efecto de estrés:</strong> El nivel de estrés del personaje se ha incrementado automáticamente en +1 (Nuevo estrés: ${stress + 1}).
                </div>
            ` : ''}

            ${entry.danger ? `
                <div style="margin-top: 10px; color: var(--accent-amber); font-size: 0.75rem;">
                    * Estado crítico de pánico: Se aconseja registrar este efecto en el registro o avisar a la tripulación.
                </div>
            ` : ''}
        `);
    };

    window.openCustomRollModal = function() {
        const modal = document.getElementById('diceResultModal');
        const titleEl = document.getElementById('diceResultTitle');
        const contentEl = document.getElementById('diceResultContent');
        if (titleEl) titleEl.innerHTML = `🎲 TIRADA PERSONALIZADA // YEAR ZERO`;
        if (contentEl) {
            const curStress = document.getElementById('stressValueDisplay') ? (parseInt(document.getElementById('stressValueDisplay').textContent) || 0) : 0;
            contentEl.innerHTML = `
                <div style="margin-bottom: 12px; font-size: 0.8rem; color: var(--text-secondary);">
                    Configura los dados a lanzar (Dados Base + Dados de Estrés):
                </div>
                <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 12px; margin-bottom: 15px;">
                    <div style="background: rgba(0, 229, 255, 0.08); border: 1px solid rgba(0, 229, 255, 0.3); padding: 10px; border-radius: 4px;">
                        <label style="font-size: 0.72rem; color: #00e5ff; font-weight: bold; display: block; margin-bottom: 6px;">DADOS BASE (D6):</label>
                        <input type="number" id="customBaseDice" value="4" min="1" max="25" style="width: 100%; box-sizing: border-box; background: #000; border: 1px solid var(--border-color); color: #fff; font-size: 1.2rem; font-weight: bold; padding: 6px; text-align: center; font-family: var(--font-mono);">
                    </div>
                    <div style="background: rgba(255, 170, 0, 0.08); border: 1px solid rgba(255, 170, 0, 0.3); padding: 10px; border-radius: 4px;">
                        <label style="font-size: 0.72rem; color: var(--accent-amber); font-weight: bold; display: block; margin-bottom: 6px;">DADOS DE ESTRÉS (D6):</label>
                        <input type="number" id="customStressDice" value="${curStress}" min="0" max="15" style="width: 100%; box-sizing: border-box; background: #000; border: 1px solid var(--border-color); color: var(--accent-amber); font-size: 1.2rem; font-weight: bold; padding: 6px; text-align: center; font-family: var(--font-mono);">
                    </div>
                </div>
                <div style="display: flex; gap: 8px; justify-content: flex-end;">
                    <button type="button" class="action-btn" onclick="executeCustomRoll()" style="border-color: #00e5ff; color: #00e5ff; font-weight: bold; padding: 6px 16px;">
                        🎲 ¡LANZAR DADOS!
                    </button>
                </div>
            `;
        }
        if (modal) modal.style.display = 'flex';
    };

    window.executeCustomRoll = function() {
        const base = parseInt(document.getElementById('customBaseDice')?.value) || 1;
        const stress = parseInt(document.getElementById('customStressDice')?.value) || 0;
        
        if (window.SFX) SFX.playDiceRoll();
        const baseRolls = [];
        let baseHits = 0;
        for (let i = 0; i < base; i++) {
            const r = rollD6();
            baseRolls.push(r);
            if (r === 6) baseHits++;
        }

        const stressRolls = [];
        let stressHits = 0;
        let panicTriggered = false;
        for (let i = 0; i < stress; i++) {
            const r = rollD6();
            stressRolls.push(r);
            if (r === 6) stressHits++;
            if (r === 1) panicTriggered = true;
        }

        const totalHits = baseHits + stressHits;

        showDiceResultModal(`🎲 Tirada Personalizada (${base} Base + ${stress} Estrés)`, `
            <div style="margin-bottom: 10px;">
                <div style="color: var(--text-secondary); font-size: 0.75rem;">DADOS BASE (${base}D6):</div>
                <div style="font-size: 1.1rem; color: #fff; font-weight: bold; margin: 4px 0;">
                    [ ${baseRolls.map(r => r === 6 ? `<span style="color:#00e5ff; text-shadow:0 0 6px #00e5ff;">6 (🎯)</span>` : r).join(', ')} ]
                </div>
            </div>
            ${stress > 0 ? `
                <div style="margin-bottom: 10px;">
                    <div style="color: var(--accent-warning); font-size: 0.75rem;">DADOS DE ESTRÉS (${stress}D6):</div>
                    <div style="font-size: 1.1rem; color: var(--accent-warning); font-weight: bold; margin: 4px 0;">
                        [ ${stressRolls.map(r => {
                            if (r === 6) return `<span style="color:#00e5ff; text-shadow:0 0 6px #00e5ff;">6 (🎯)</span>`;
                            if (r === 1) return `<span style="color:var(--accent-red); text-shadow:0 0 8px red;">1 (⚠️ PÁNICO)</span>`;
                            return r;
                        }).join(', ')} ]
                    </div>
                </div>
            ` : ''}
            <div style="border-top: 1px solid rgba(255,255,255,0.1); padding-top: 10px; margin-top: 10px;">
                <div style="font-size: 1.25rem; font-weight: bold; color: ${totalHits > 0 ? 'var(--accent-green-bright)' : 'var(--accent-red)'};">
                    ${totalHits > 0 ? `🎯 ¡ÉXITO! (${totalHits} impacto(s))` : `❌ FALLO (0 impactos)`}
                </div>
                ${panicTriggered ? `
                    <div style="background: rgba(211, 47, 47, 0.2); border: 1px solid var(--accent-red); color: #ff6666; padding: 8px; border-radius: 4px; font-weight: bold; margin-top: 10px; font-size: 0.85rem;">
                        ⚠️ ¡ALERTA DE PÁNICO ACTIVADA! Ha salido al menos un 1 en los dados de estrés.
                        <div style="margin-top: 6px;">
                            <button type="button" class="action-btn text-danger" onclick="rollPanicCheck()" style="border-color:var(--accent-red); font-size:0.75rem; padding:3px 10px;">TIRAR CHEQUEO DE PÁNICO AHORA ▶</button>
                        </div>
                    </div>
                ` : ''}
            </div>
        `);
    };

    /**
     * Year Zero Attribute + Skill + Stress Dice Roll
     */
    window.rollStatSkill = function(label, statVal, skillVal) {
        rollCore(label, (parseInt(statVal) || 0) + (parseInt(skillVal) || 0));
    };

    window.rollStat = function(label, statVal) {
        rollCore(label, parseInt(statVal) || 0);
    };

    function rollCore(title, baseCount) {
        if (window.SFX) SFX.playDiceRoll();
        const c = window.characterData || {};
        const stressCount = parseInt(c.stress) || 0;
        baseCount = Math.max(1, baseCount);

        const baseRolls = [];
        let baseSuccesses = 0;
        for (let i = 0; i < baseCount; i++) {
            const r = rollD6();
            baseRolls.push(r);
            if (r === 6) baseSuccesses++;
        }

        const stressRolls = [];
        let stressSuccesses = 0;
        let panicTriggered = false;
        for (let i = 0; i < stressCount; i++) {
            const r = rollD6();
            stressRolls.push(r);
            if (r === 6) stressSuccesses++;
            if (r === 1) panicTriggered = true;
        }

        const totalSuccesses = baseSuccesses + stressSuccesses;

        let resultHtml = `
            <div style="margin-bottom: 10px;">
                <div style="color: var(--text-secondary); font-size: 0.75rem;">DADOS BASE (${baseCount}D6):</div>
                <div style="font-size: 1.1rem; color: #fff; font-weight: bold; margin: 3px 0;">
                    [ ${baseRolls.map(r => r === 6 ? `<span style="color:#00e5ff; text-shadow: 0 0 6px #00e5ff;">6 (🎯)</span>` : r).join(', ')} ]
                </div>
            </div>
        `;

        if (stressCount > 0) {
            resultHtml += `
                <div style="margin-bottom: 10px;">
                    <div style="color: var(--accent-warning); font-size: 0.75rem;">DADOS DE ESTRÉS (${stressCount}D6):</div>
                    <div style="font-size: 1.1rem; color: var(--accent-warning); font-weight: bold; margin: 3px 0;">
                        [ ${stressRolls.map(r => {
                            if (r === 6) return `<span style="color:#00e5ff; text-shadow:0 0 6px #00e5ff;">6 (🎯)</span>`;
                            if (r === 1) return `<span style="color:var(--accent-red); text-shadow:0 0 8px red;">1 (⚠️ PÁNICO)</span>`;
                            return r;
                        }).join(', ')} ]
                    </div>
                </div>
            `;
        }

        resultHtml += `
            <div style="border-top: 1px solid rgba(255,255,255,0.1); padding-top: 10px; margin-top: 10px;">
                <div style="font-size: 1.25rem; font-weight: bold; color: ${totalSuccesses > 0 ? 'var(--accent-green-bright)' : 'var(--accent-red)'};">
                    ${totalSuccesses > 0 ? `🎯 ¡ÉXITO! (${totalSuccesses} impacto(s))` : `❌ FALLO (0 impactos)`}
                </div>
                ${panicTriggered ? `
                    <div style="background: rgba(211, 47, 47, 0.2); border: 1px solid var(--accent-red); color: #ff6666; padding: 8px; border-radius: 4px; font-weight: bold; margin-top: 10px; font-size: 0.85rem;">
                        ⚠️ ¡ALERTA DE PÁNICO ACTIVADA! Ha salido al menos un 1 en los dados de estrés.
                        <div style="margin-top: 6px;">
                            <button type="button" class="action-btn text-danger" onclick="rollPanicCheck()" style="border-color:var(--accent-red); font-size:0.75rem; padding:3px 10px;">TIRAR CHEQUEO DE PÁNICO AHORA ▶</button>
                        </div>
                    </div>
                ` : ''}
            </div>
        `;

        showDiceResultModal(`Tirada: ${title}`, resultHtml);
    }

    /**
     * Modal dialogs
     */
    function showDiceResultModal(title, contentHtml) {
        const modal = document.getElementById('diceResultModal');
        const titleEl = document.getElementById('diceResultTitle');
        const contentEl = document.getElementById('diceResultContent');
        if (titleEl) titleEl.innerHTML = title;
        if (contentEl) contentEl.innerHTML = contentHtml;
        if (modal) modal.style.display = 'flex';
    }

    window.closeDiceResultModal = function() {
        const modal = document.getElementById('diceResultModal');
        if (modal) modal.style.display = 'none';
    };

    /**
     * Critical Injuries Modal & Management
     */
    window.openCriticalInjuryModal = function() {
        const modal = document.getElementById('criticalInjuryModal');
        if (!modal) return;
        renderCritInjuriesTable();
        modal.style.display = 'flex';
    };

    window.closeCriticalInjuryModal = function() {
        const modal = document.getElementById('criticalInjuryModal');
        if (modal) modal.style.display = 'none';
    };

    function renderCritInjuriesTable(filterText = '') {
        const container = document.getElementById('critInjuriesTableContainer');
        if (!container) return;

        filterText = filterText.toLowerCase();
        let rows = CRITICAL_INJURIES_DB.filter(inj => 
            inj.roll.includes(filterText) || inj.injury.toLowerCase().includes(filterText) || inj.effect.toLowerCase().includes(filterText)
        );

        let html = `
            <table style="width: 100%; border-collapse: collapse; font-size: 0.72rem;">
                <thead>
                    <tr style="border-bottom: 1px solid var(--accent-red); color: var(--accent-red); text-align: left;">
                        <th style="padding: 4px; width: 35px;">D66</th>
                        <th style="padding: 4px;">HERIDA</th>
                        <th style="padding: 4px; width: 50px;">LETAL</th>
                        <th style="padding: 4px; width: 75px;">LÍMITE</th>
                        <th style="padding: 4px;">EFECTO</th>
                        <th style="padding: 4px; width: 60px;"></th>
                    </tr>
                </thead>
                <tbody>
        `;

        rows.forEach(inj => {
            html += `
                <tr style="border-bottom: 1px solid rgba(255,255,255,0.05);">
                    <td style="padding: 5px 4px; font-weight: bold; color: var(--accent-amber);">#${inj.roll}</td>
                    <td style="padding: 5px 4px; font-weight: bold; color: #fff;">${inj.injury}</td>
                    <td style="padding: 5px 4px; color: ${inj.lethal ? 'var(--accent-red)' : 'var(--text-secondary)'}; font-weight: bold;">
                        ${inj.lethal ? 'SÍ' : 'NO'}
                    </td>
                    <td style="padding: 5px 4px; color: var(--text-secondary);">${inj.time_limit}</td>
                    <td style="padding: 5px 4px; color: var(--text-primary); font-size: 0.68rem;">${inj.effect}</td>
                    <td style="padding: 5px 4px; text-align: right;">
                        <button type="button" class="action-btn text-danger" onclick="assignCriticalInjury('${inj.roll}')" style="border-color:var(--accent-red); font-size:0.65rem; padding:2px 6px;">
                            ASIGNAR
                        </button>
                    </td>
                </tr>
            `;
        });

        html += `</tbody></table>`;
        container.innerHTML = html;
    }

    window.filterCriticalInjuries = function() {
        const input = document.getElementById('critSearchInput');
        renderCritInjuriesTable(input ? input.value : '');
    };

    window.rollRandomCriticalInjury = function() {
        const roll = rollD66();
        assignCriticalInjury(roll);
    };

    window.assignCriticalInjury = function(roll) {
        const entry = CRITICAL_INJURIES_DB.find(i => i.roll === String(roll));
        if (!entry) return;

        if (!window.characterData.critical_injuries) window.characterData.critical_injuries = [];
        window.characterData.critical_injuries.push(entry);

        updatePcField('critical_injuries', window.characterData.critical_injuries);
        renderCriticalInjuriesList();
        closeCriticalInjuryModal();
        if (window.SFX) SFX.playAlarm();
    };

    window.removeCriticalInjury = function(index) {
        if (!window.characterData.critical_injuries) return;
        window.characterData.critical_injuries.splice(index, 1);
        updatePcField('critical_injuries', window.characterData.critical_injuries);
        renderCriticalInjuriesList();
        if (window.SFX) SFX.playClick();
    };

    function renderCriticalInjuriesList() {
        const container = document.getElementById('pcCriticalInjuriesList');
        if (!container) return;

        const list = window.characterData.critical_injuries || [];
        if (list.length === 0) {
            container.innerHTML = `<div style="color: var(--text-secondary); font-size: 0.72rem; text-align: center; padding: 8px;">Sin heridas críticas registradas.</div>`;
            return;
        }

        container.innerHTML = list.map((inj, idx) => `
            <div style="background: rgba(211, 47, 47, 0.15); border: 1px solid var(--accent-red); padding: 5px 8px; border-radius: 3px; font-size: 0.72rem; display: flex; justify-content: space-between; align-items: center;">
                <div>
                    <div style="color: var(--accent-red); font-weight: bold;">#${inj.roll}: ${inj.injury} ${inj.lethal ? '<span style="font-size:0.6rem; color:#ff3333;">[LETAL]</span>' : ''}</div>
                    <div style="color: var(--text-secondary); font-size: 0.65rem;">${inj.effect} (Recup: ${inj.healing_time})</div>
                </div>
                <button type="button" onclick="removeCriticalInjury(${idx})" style="background: none; border: none; color: var(--text-secondary); cursor: pointer; font-size: 0.85rem;" title="Eliminar">&times;</button>
            </div>
        `).join('');
    }

    /**
     * Talents Modal & Management
     */
    window.openAddTalentModal = function() {
        const modal = document.getElementById('addTalentModal');
        if (modal) modal.style.display = 'flex';
    };

    window.closeAddTalentModal = function() {
        const modal = document.getElementById('addTalentModal');
        if (modal) modal.style.display = 'none';
    };

    window.saveNewTalent = function() {
        const nameEl = document.getElementById('newTalentName');
        const descEl = document.getElementById('newTalentDesc');
        if (!nameEl || !nameEl.value.trim()) return;

        const tal = { name: nameEl.value.trim(), description: descEl ? descEl.value.trim() : '' };
        if (!window.characterData.talents) window.characterData.talents = [];
        window.characterData.talents.push(tal);

        updatePcField('talents', window.characterData.talents);
        renderTalentsList();
        closeAddTalentModal();

        nameEl.value = '';
        if (descEl) descEl.value = '';
        if (window.SFX) SFX.playClick();
    };

    window.removeTalent = function(index) {
        if (!window.characterData.talents) return;
        window.characterData.talents.splice(index, 1);
        updatePcField('talents', window.characterData.talents);
        renderTalentsList();
        if (window.SFX) SFX.playClick();
    };

    function renderTalentsList() {
        const container = document.getElementById('pcTalentsList');
        if (!container) return;

        const list = window.characterData.talents || [];
        if (list.length === 0) {
            container.innerHTML = `<div style="color: var(--text-secondary); font-size: 0.72rem; text-align: center; padding: 10px;">Sin talentos registrados.</div>`;
            return;
        }

        container.innerHTML = list.map((tal, idx) => `
            <div style="background: rgba(45, 115, 67, 0.15); border: 1px solid var(--accent-green-bright); padding: 6px 8px; border-radius: 3px; font-size: 0.72rem;">
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 2px;">
                    <strong style="color: var(--accent-green-bright);">${tal.name}</strong>
                    <button type="button" onclick="removeTalent(${idx})" style="background: none; border: none; color: var(--text-secondary); cursor: pointer;" title="Eliminar">&times;</button>
                </div>
                <div style="color: var(--text-secondary); font-size: 0.68rem; line-height: 1.3;">${tal.description}</div>
            </div>
        `).join('');
    }

    /**
     * Gear & Equipment Management
     */
    window.openAddGearModal = function() {
        const modal = document.getElementById('addGearModal');
        if (!modal) return;
        filterGearObjects();
        modal.style.display = 'flex';
    };

    window.closeAddGearModal = function() {
        const modal = document.getElementById('addGearModal');
        if (modal) modal.style.display = 'none';
    };

    window.filterGearObjects = function() {
        const searchInput = document.getElementById('gearSearchInput');
        const catSelect = document.getElementById('gearCategoryFilter');
        const container = document.getElementById('gearSearchResultsList');
        if (!container) return;

        const query = searchInput ? searchInput.value.toLowerCase() : '';
        const cat = catSelect ? catSelect.value : 'ALL';
        const all = window.allObjects || [];

        const filtered = all.filter(o => {
            const matchName = o.name.toLowerCase().includes(query) || (o.tags && o.tags.toLowerCase().includes(query));
            const matchCat = (cat === 'ALL') || (o.category === cat);
            return matchName && matchCat;
        });

        if (filtered.length === 0) {
            container.innerHTML = `<div style="padding:15px; color:var(--text-secondary); text-align:center;">No se encontraron objetos.</div>`;
            return;
        }

        container.innerHTML = filtered.map(o => `
            <div style="background: rgba(0, 229, 255, 0.05); border: 1px solid rgba(0, 229, 255, 0.2); padding: 8px; border-radius: 3px; display: flex; justify-content: space-between; align-items: center;">
                <div>
                    <div style="color: #fff; font-weight: bold; font-size: 0.8rem;">
                        ${o.name} <span style="font-size: 0.68rem; color: var(--accent-amber); font-weight: normal;">[${o.category}]</span>
                    </div>
                    <div style="font-size: 0.68rem; color: var(--text-secondary);">
                        ${o.damage ? `Daño: ${o.damage} | ` : ''}${o.bonus ? `Bonus: ${o.bonus} | ` : ''}Peso: ${o.weight || '1'}
                    </div>
                </div>
                <div style="display: flex; gap: 5px;">
                    <button type="button" class="action-btn" onclick="openEquipModal('${o.name.replace(/'/g, "\\'")}')" style="border-color:var(--border-color); font-size:0.68rem; padding:3px 8px;">VER CARTA</button>
                    <button type="button" class="action-btn" onclick="addGearItemToPc('${o.name.replace(/'/g, "\\'")}', 1, '${o.weight || 1}')" style="border-color:#00e5ff; color:#00e5ff; font-weight:bold; font-size:0.68rem; padding:3px 8px;">+ AÑADIR</button>
                </div>
            </div>
        `).join('');
    };

    window.addGearItemToPc = function(itemName, qty, weight) {
        if (!window.characterData) return;
        const all = window.allObjects || [];
        const obj = all.find(o => o.name.toLowerCase() === itemName.toLowerCase());
        const wt = parseWeight(obj ? obj.weight : weight);

        if (!window.characterData.inventory_items) {
            window.characterData.inventory_items = getParsedInventory();
        }

        window.characterData.inventory_items.push({
            name: itemName,
            qty: parseInt(qty) || 1,
            weight: wt,
            category: obj ? obj.category : 'EQUIPO / OBJETOS'
        });

        updatePcField('inventory_items', window.characterData.inventory_items);
        renderGearTable();
        renderWeapons();
        closeAddGearModal();
        if (window.SFX) SFX.playClick();
    };

    window.removeGearItem = function(index) {
        const items = getParsedInventory();
        items.splice(index, 1);
        window.characterData.inventory_items = items;
        updatePcField('inventory_items', items);
        renderGearTable();
        renderWeapons();
        if (window.SFX) SFX.playClick();
    };

    function parseWeight(wtStr) {
        if (!wtStr) return 1;
        wtStr = String(wtStr).trim();
        if (wtStr === '1/2' || wtStr === '0.5') return 0.5;
        if (wtStr === '1/4' || wtStr === '0.25') return 0.25;
        if (wtStr === '-') return 0;
        const n = parseFloat(wtStr);
        return isNaN(n) ? 1 : n;
    }

    function getParsedInventory() {
        const c = window.characterData || {};
        if (c.inventory_items && Array.isArray(c.inventory_items)) {
            return c.inventory_items;
        }

        // Parse legacy string inventory
        const invStr = c.inventory || '';
        const lines = invStr.split('\n').map(l => l.trim().replace(/^[-*]\s*/, '')).filter(l => l.length > 0);
        const all = window.allObjects || [];

        return lines.map(itemLine => {
            const obj = all.find(o => o.name.toLowerCase() === itemLine.toLowerCase());
            return {
                name: itemLine,
                qty: 1,
                weight: parseWeight(obj ? obj.weight : 1),
                category: obj ? obj.category : 'EQUIPO / OBJETOS'
            };
        });
    }

    window.renderGearTable = function() {
        const tbody = document.getElementById('pcGearTableBody');
        if (!tbody) return;

        const items = getParsedInventory();
        let totalWeight = 0;

        if (items.length === 0) {
            tbody.innerHTML = `<tr><td colspan="4" style="text-align:center; color:var(--text-secondary); padding:15px;">Inventario vacío. Usa el botón + AGREGAR.</td></tr>`;
        } else {
            tbody.innerHTML = items.map((it, idx) => {
                const wt = parseWeight(it.weight) * (parseInt(it.qty) || 1);
                totalWeight += wt;
                return `
                    <tr>
                        <td style="color:var(--text-secondary);">${it.qty || 1}</td>
                        <td>
                            <span class="alien-gear-item-name" onclick="openEquipModal('${it.name.replace(/'/g, "\\'")}')" title="Clic para ver Carta de Equipo">
                                ${it.name}
                            </span>
                        </td>
                        <td style="text-align:center; color:var(--accent-amber); font-weight:bold;">${it.weight}</td>
                        <td style="text-align:right;">
                            <button type="button" onclick="removeGearItem(${idx})" style="background:none; border:none; color:var(--text-secondary); cursor:pointer; font-size:0.8rem;" title="Eliminar">&times;</button>
                        </td>
                    </tr>
                `;
            }).join('');
        }

        // Update Encumbrance
        const c = window.characterData || {};
        const str = parseInt((c.attributes || {}).strength) || 2;
        const maxEnc = str * 2;
        const curWeightSpan = document.getElementById('currentWeightVal');
        const maxEncSpan = document.getElementById('maxEncumbranceVal');
        const badge = document.getElementById('encumbranceBadge');

        if (curWeightSpan) curWeightSpan.textContent = totalWeight;
        if (maxEncSpan) maxEncSpan.textContent = maxEnc;
        if (badge) {
            if (totalWeight > maxEnc) {
                badge.style.color = 'var(--accent-red)';
                badge.title = '¡SOBRECARGADO! Superas tu límite de carga.';
            } else {
                badge.style.color = '#fff';
                badge.title = 'Capacidad de carga normal.';
            }
        }
        const statusText = document.getElementById('encumbranceStatusText');
        if (statusText) {
            if (totalWeight > maxEnc) {
                statusText.textContent = '⚠️ SOBRECARGADO (-2 Movilidad)';
                statusText.style.color = 'var(--accent-red)';
            } else {
                statusText.textContent = '✓ Capacidad normal (STR × 2)';
                statusText.style.color = 'var(--accent-green-bright)';
            }
        }
    };

    /**
     * Weapons Management (Active tab and Attack roll)
     */
    window.renderWeapons = function() {
        const tabsContainer = document.getElementById('weaponTabsContainer');
        const box = document.getElementById('activeWeaponBox');
        if (!tabsContainer || !box) return;

        const all = window.allObjects || [];
        const invItems = getParsedInventory();

        // Find weapons in inventory
        const weapons = [];
        invItems.forEach(it => {
            const obj = all.find(o => o.name.toLowerCase() === it.name.toLowerCase());
            if (obj && (obj.category === 'ARMAS' || obj.damage)) {
                weapons.push(obj);
            }
        });

        // Add unarmed close combat as default fallback if empty
        if (weapons.length === 0) {
            weapons.push({
                name: "Combate Desarmado (Golpe)",
                bonus: "0",
                damage: "1",
                range: "Engaged",
                weight: "0",
                category: "ARMAS",
                tags: "Cuerpo a cuerpo"
            });
        }

        // Render Tabs (I, II, III...)
        tabsContainer.innerHTML = weapons.map((w, idx) => `
            <button type="button" class="alien-tab-pill ${idx === activeWeaponIndex ? 'active' : ''}" onclick="selectWeaponTab(${idx})">
                ${['I', 'II', 'III', 'IV', 'V', 'VI'][idx] || (idx + 1)}: ${w.name.length > 18 ? w.name.substring(0,18)+'...' : w.name}
            </button>
        `).join('');

        const activeW = weapons[activeWeaponIndex] || weapons[0];
        const isRanged = !activeW.range || !activeW.range.toLowerCase().includes('engaged') && !activeW.range.toLowerCase().includes('melee');

        box.innerHTML = `
            <div class="alien-weapon-header">
                <div>
                    <h4 style="margin: 0; color: #fff; font-size: 0.95rem;">${activeW.name}</h4>
                    <span style="font-size: 0.68rem; color: var(--accent-amber);">${activeW.tags || activeW.category || 'Arma estándar'}</span>
                </div>
                <div style="display: flex; gap: 6px;">
                    <button type="button" class="action-btn" onclick="openEquipModal('${activeW.name.replace(/'/g, "\\'")}')" style="border-color:var(--border-color); font-size:0.7rem; padding:4px 8px;">
                        🔍 CARTA
                    </button>
                    <button type="button" class="action-btn" onclick="rollWeaponAttack(${activeWeaponIndex})" style="border-color:var(--accent-red); color:var(--accent-red); font-weight:bold; font-size:0.8rem; padding:5px 14px; box-shadow:0 0 10px rgba(211,47,47,0.4);">
                        ⚔️ ATACAR
                    </button>
                </div>
            </div>

            <div class="alien-weapon-stats-row">
                <div>
                    <div style="font-size: 0.6rem; color: var(--text-secondary);">BONUS</div>
                    <div style="font-weight: bold; color: #00e5ff;">${activeW.bonus || '0'}</div>
                </div>
                <div>
                    <div style="font-size: 0.6rem; color: var(--text-secondary);">DAMAGE (DAÑO)</div>
                    <div style="font-weight: bold; color: var(--accent-red);">${activeW.damage || '1'}</div>
                </div>
                <div>
                    <div style="font-size: 0.6rem; color: var(--text-secondary);">RANGE (ALCANCE)</div>
                    <div style="font-weight: bold; color: #fff;">${activeW.range || 'Medio'}</div>
                </div>
                <div>
                    <div style="font-size: 0.6rem; color: var(--text-secondary);">WEIGHT (PESO)</div>
                    <div style="font-weight: bold; color: var(--accent-amber);">${activeW.weight || '1'}</div>
                </div>
                <div>
                    <div style="font-size: 0.6rem; color: var(--text-secondary);">TIPO</div>
                    <div style="font-weight: bold; color: #fff;">${isRanged ? 'RC (Distancia)' : 'CC (Cuerpo a cuerpo)'}</div>
                </div>
            </div>
            ${activeW.description ? `<div style="font-size: 0.68rem; color: var(--text-secondary); line-height: 1.3;">${activeW.description}</div>` : ''}
        `;
    };

    window.selectWeaponTab = function(idx) {
        activeWeaponIndex = idx;
        renderWeapons();
        if (window.SFX) SFX.playTab();
    };

    window.openAddWeaponModal = function() {
        const catSelect = document.getElementById('gearCategoryFilter');
        if (catSelect) catSelect.value = 'ARMAS';
        openAddGearModal();
    };

    window.rollWeaponAttack = function(wIndex) {
        const all = window.allObjects || [];
        const invItems = getParsedInventory();
        const weapons = [];
        invItems.forEach(it => {
            const obj = all.find(o => o.name.toLowerCase() === it.name.toLowerCase());
            if (obj && (obj.category === 'ARMAS' || obj.damage)) weapons.push(obj);
        });

        const activeW = weapons[wIndex] || {
            name: "Combate Desarmado",
            bonus: "0",
            damage: "1",
            range: "Engaged"
        };

        const c = window.characterData || {};
        const attrs = c.attributes || {};
        const skills = c.skills || {};

        const isRanged = !activeW.range || !activeW.range.toLowerCase().includes('engaged') && !activeW.range.toLowerCase().includes('melee');
        const attrVal = isRanged ? (parseInt(attrs.agility) || 2) : (parseInt(attrs.strength) || 2);
        const skillVal = isRanged ? (parseInt(skills.ranged_combat) || 0) : (parseInt(skills.close_combat) || 0);
        const bonusVal = parseInt(activeW.bonus) || 0;

        const totalBase = attrVal + skillVal + bonusVal;
        rollCore(`ATAQUE: ${activeW.name} (Daño: ${activeW.damage || 1})`, totalBase);
    };

    window.initPcSheet = function() {
        renderPcHpPips();
        renderGearTable();
        renderWeapons();
    };

    /**
     * Switch view / Tabs helper
     */
    window.switchSheetView = function(viewName) {
        if (window.switchSheetTab) {
            window.switchSheetTab(viewName === 'dossier' ? 'dossier' : 'tactical');
            return;
        }
        if (window.toggleTacticalAccordion) {
            window.toggleTacticalAccordion();
        }
    };

    window.togglePcType = async function() {
        if (!window.characterData) return;
        const currentIsPc = window.characterData.is_pc || window.characterData.type === 'pc';
        const newIsPc = !currentIsPc;
        const newType = newIsPc ? 'pc' : 'character';

        await updatePcField('type', newType);
        await updatePcField('is_pc', newIsPc);
        location.reload();
    };

    /* ==============================================================
       GESTIÓN DE ESTADO (ACTIVO / INACTIVO) & GASTO DE PX (ALIEN RPG)
       ============================================================== */
    window.toggleCharacterStatus = async function(charId) {
        try {
            const res = await fetch(`/api/character/${charId}/toggle_status`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json', 'X-Requested-With': 'XMLHttpRequest' }
            });
            const data = await res.json();
            if (!data.success) throw new Error(data.error || 'Error al cambiar estado');

            const newStatus = data.new_status;
            if (window.characterData) window.characterData.status = newStatus;

            const label = document.getElementById('pcStatusLabel');
            const btn = document.getElementById('btnTogglePcStatus');
            if (label) label.textContent = newStatus;
            if (btn) {
                const color = (newStatus === 'ACTIVO') ? 'var(--accent-green-bright)' : 'var(--accent-amber)';
                btn.style.borderColor = color;
                btn.style.color = color;
            }

            if (window.showToast) {
                window.showToast(`Estado cambiado a [ ${newStatus} ]`);
            }
            if (window.SFX && window.SFX.playBeep) SFX.playBeep();
        } catch (err) {
            alert("ERROR: " + err.message);
        }
    };

    const alienSkillsCatalog = {
        close_combat: { name: 'Combate Cuerpo a Cuerpo', attr: 'FUERZA' },
        heavy_machinery: { name: 'Maquinaria Pesada', attr: 'FUERZA' },
        stamina: { name: 'Resistencia', attr: 'FUERZA' },
        ranged_combat: { name: 'Disparo', attr: 'AGILIDAD' },
        mobility: { name: 'Movilidad', attr: 'AGILIDAD' },
        piloting: { name: 'Pilotaje', attr: 'AGILIDAD' },
        observation: { name: 'Observación', attr: 'INGENIO' },
        survival: { name: 'Supervivencia', attr: 'INGENIO' },
        comtech: { name: 'Tecnología', attr: 'INGENIO' },
        command: { name: 'Mando', attr: 'EMPATÍA' },
        manipulation: { name: 'Manipulación', attr: 'EMPATÍA' },
        medical_aid: { name: 'Primeros Auxilios', attr: 'EMPATÍA' }
    };

    window.openSpendXpModal = function() {
        const modal = document.getElementById('spendXpModal');
        if (!modal) return;
        modal.style.display = 'flex';
        document.body.style.overflow = 'hidden';
        renderSpendSkillsList();
        loadAvailableTalents();
    };

    window.closeSpendXpModal = function() {
        const modal = document.getElementById('spendXpModal');
        if (modal) modal.style.display = 'none';
        document.body.style.overflow = '';
    };

    window.switchSpendXpTab = function(tab) {
        const isSkills = (tab === 'skills');
        const tabSkills = document.getElementById('spendTabSkills');
        const tabTalents = document.getElementById('spendTabTalents');
        const btnSkills = document.getElementById('tabBtnSpendSkills');
        const btnTalents = document.getElementById('tabBtnSpendTalents');

        if (tabSkills) tabSkills.style.display = isSkills ? 'block' : 'none';
        if (tabTalents) tabTalents.style.display = isSkills ? 'none' : 'block';

        if (btnSkills) {
            btnSkills.style.borderColor = isSkills ? '#00f0ff' : 'transparent';
            btnSkills.style.color = isSkills ? '#00f0ff' : 'var(--text-secondary)';
            btnSkills.style.background = isSkills ? 'rgba(0, 240, 255, 0.1)' : 'transparent';
        }
        if (btnTalents) {
            btnTalents.style.borderColor = !isSkills ? '#00f0ff' : 'transparent';
            btnTalents.style.color = !isSkills ? '#00f0ff' : 'var(--text-secondary)';
            btnTalents.style.background = !isSkills ? 'rgba(0, 240, 255, 0.1)' : 'transparent';
        }
    };

    function renderSpendSkillsList() {
        const container = document.getElementById('spendSkillsContainer');
        if (!container || !window.characterData) return;

        const curXp = parseInt(window.characterData.experience || 0, 10);
        const modalXp = document.getElementById('modalXpAvailable');
        if (modalXp) modalXp.textContent = curXp;

        const skillsObj = window.characterData.skills || {};
        container.innerHTML = '';

        Object.entries(alienSkillsCatalog).forEach(([sKey, sInfo]) => {
            const lvl = parseInt(skillsObj[sKey] || 0, 10);
            const canAfford = (curXp >= 5);
            const isMax = (lvl >= 5);

            const div = document.createElement('div');
            div.style.padding = '8px 10px';
            div.style.background = 'rgba(0,0,0,0.5)';
            div.style.border = '1px solid var(--border-color)';
            div.style.borderRadius = '3px';
            div.style.display = 'flex';
            div.style.justifyContent = 'space-between';
            div.style.alignItems = 'center';

            div.innerHTML = `
                <div>
                    <div style="font-size: 0.8rem; font-weight: bold; color: #fff;">${sInfo.name}</div>
                    <div style="font-size: 0.68rem; color: var(--text-secondary);">${sInfo.attr} // NIVEL ACTUAL: <strong style="color: #00f0ff;">${lvl}</strong>/5</div>
                </div>
                <div>
                    ${isMax ? `
                        <span style="font-size: 0.7rem; color: var(--accent-green-bright); border: 1px solid var(--accent-green-bright); padding: 2px 6px; border-radius: 2px;">
                            MÁXIMO (5)
                        </span>
                    ` : `
                        <button type="button" class="action-btn" onclick="spendXpOnSkill('${sKey}', '${sInfo.name}')" ${!canAfford ? 'disabled' : ''} style="font-size: 0.72rem; padding: 4px 8px; border-color: ${canAfford ? '#ffd700' : 'rgba(255,255,255,0.2)'}; color: ${canAfford ? '#ffd700' : '#666'}; background: ${canAfford ? 'rgba(255,215,0,0.1)' : 'transparent'}; cursor: ${canAfford ? 'pointer' : 'not-allowed'}; font-weight: bold;">
                            SUBIR +1 (${lvl + 1}) [ 5 PX ]
                        </button>
                    `}
                </div>
            `;
            container.appendChild(div);
        });
    }

    async function loadAvailableTalents() {
        const container = document.getElementById('spendTalentsContainer');
        if (!container || !window.characterData) return;
        container.innerHTML = '<div style="color: #ffd700; font-size: 0.8rem; padding: 10px;">📡 Consultando talentos disponibles en MU/TH/UR...</div>';

        try {
            const res = await fetch(`/api/character/${window.characterData.id}/available_talents`);
            const data = await res.json();
            const curXp = parseInt(window.characterData.experience || 0, 10);
            const canAfford = (curXp >= 5);

            container.innerHTML = '';
            const allTalents = [
                ...(data.career_talents || []).map(t => ({ ...t, type: 'CARRERA' })),
                ...(data.general_talents || []).map(t => ({ ...t, type: 'GENERAL' }))
            ];

            if (allTalents.length === 0) {
                container.innerHTML = '<div class="text-secondary" style="font-size: 0.8rem; padding: 10px;">Has asimilado todos los talentos disponibles para este expediente.</div>';
                return;
            }

            allTalents.forEach(tal => {
                const div = document.createElement('div');
                div.style.padding = '10px 12px';
                div.style.background = 'rgba(0,0,0,0.5)';
                div.style.border = '1px solid var(--border-color)';
                div.style.borderRadius = '4px';

                div.innerHTML = `
                    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 4px;">
                        <div>
                            <strong style="color: ${tal.type === 'CARRERA' ? '#00f0ff' : 'var(--accent-green-bright)'}; font-size: 0.85rem;">
                                ${tal.name}
                            </strong>
                            <span style="font-size: 0.65rem; color: #94a3b8; margin-left: 6px;">[ ${tal.type} ]</span>
                        </div>
                        <button type="button" class="action-btn" onclick="spendXpOnTalent('${tal.id}', '${tal.name.replace(/'/g, "\\'")}', '${(tal.description || '').replace(/'/g, "\\'")}')" ${!canAfford ? 'disabled' : ''} style="font-size: 0.72rem; padding: 4px 10px; border-color: ${canAfford ? '#ffd700' : 'rgba(255,255,255,0.2)'}; color: ${canAfford ? '#ffd700' : '#666'}; background: ${canAfford ? 'rgba(255,215,0,0.1)' : 'transparent'}; cursor: ${canAfford ? 'pointer' : 'not-allowed'}; font-weight: bold;">
                            APRENDER [ 5 PX ]
                        </button>
                    </div>
                    <p style="font-size: 0.75rem; color: #cbd5e1; margin: 0; line-height: 1.3;">${tal.description || ''}</p>
                `;
                container.appendChild(div);
            });
        } catch (err) {
            container.innerHTML = `<div class="text-danger" style="font-size: 0.8rem;">Error al cargar talentos: ${err.message}</div>`;
        }
    }

    window.spendXpOnSkill = async function(skillKey, skillLabel) {
        if (!window.characterData) return;
        const curLvl = parseInt((window.characterData.skills || {})[skillKey] || 0, 10);
        if (!confirm(`¿Confirmar inversión de 5 PX para entrenar ${skillLabel.toUpperCase()} del nivel ${curLvl} al ${curLvl + 1}?`)) {
            return;
        }

        try {
            const res = await fetch(`/api/character/${window.characterData.id}/spend_xp`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json', 'X-Requested-With': 'XMLHttpRequest' },
                body: JSON.stringify({
                    action: 'upgrade_skill',
                    payload: { skill_name: skillKey }
                })
            });
            const data = await res.json();
            if (!data.success) throw new Error(data.error || 'Error al mejorar habilidad');

            if (!window.characterData.skills) window.characterData.skills = {};
            window.characterData.skills[skillKey] = data.new_level;
            window.characterData.experience = data.remaining_xp;

            // Actualizar DOM en la ficha táctica
            window.setXp(data.remaining_xp);
            renderSpendSkillsList();
            if (window.renderTalentsList) window.renderTalentsList();

            if (window.showToast) window.showToast(data.message);
            else alert(data.message);

            setTimeout(() => location.reload(), 1000);
        } catch (err) {
            alert("ERROR: " + err.message);
        }
    };

    window.spendXpOnTalent = async function(talId, talName, talDesc) {
        if (!window.characterData) return;
        if (!confirm(`¿Confirmar inversión de 5 PX para aprender el talento '${talName}'?`)) {
            return;
        }

        try {
            const res = await fetch(`/api/character/${window.characterData.id}/spend_xp`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json', 'X-Requested-With': 'XMLHttpRequest' },
                body: JSON.stringify({
                    action: 'learn_talent',
                    payload: { talent: { id: talId, name: talName, description: talDesc } }
                })
            });
            const data = await res.json();
            if (!data.success) throw new Error(data.error || 'Error al aprender talento');

            if (!window.characterData.talents) window.characterData.talents = [];
            window.characterData.talents.push({ id: talId, name: talName, description: talDesc });
            window.characterData.experience = data.remaining_xp;

            window.setXp(data.remaining_xp);
            loadAvailableTalents();
            if (window.renderTalentsList) window.renderTalentsList();

            if (window.showToast) window.showToast(data.message);
            else alert(data.message);

            setTimeout(() => location.reload(), 1000);
        } catch (err) {
            alert("ERROR: " + err.message);
        }
    };

    // Initialize components on load
    document.addEventListener('DOMContentLoaded', () => {
        window.initPcSheet();
    });

})(window);
