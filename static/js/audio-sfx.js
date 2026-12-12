/**
 * RPG Campaign Dashboard - Diegetic Sci-Fi Audio Synthesizer (Web Audio API)
 * Weyland-Yutani Terminal & Alien RPG Audio System
 *
 * All sounds are synthesized natively in-browser via Web Audio API:
 *  - Zero external MP3/WAV dependencies
 *  - Ultra-low latency (<5ms)
 *  - Retro-futuristic 80s CRT and Alien universe aesthetics
 */

(function(window) {
    'use strict';

    let audioCtx = null;
    let masterGain = null;

    let sfxEnabled = localStorage.getItem('rpg_sfx_enabled') !== 'false'; // default enabled
    let sfxVolume = parseFloat(localStorage.getItem('rpg_sfx_volume') || '0.35'); // comfortable default

    function initAudioContext() {
        if (!audioCtx) {
            const AudioContextClass = window.AudioContext || window.webkitAudioContext;
            if (!AudioContextClass) return null;
            audioCtx = new AudioContextClass();
            masterGain = audioCtx.createGain();
            masterGain.gain.setValueAtTime(sfxEnabled ? sfxVolume : 0, audioCtx.currentTime);
            masterGain.connect(audioCtx.destination);
        }
        if (audioCtx.state === 'suspended') {
            audioCtx.resume().catch(() => {});
        }
        return audioCtx;
    }

    // Auto-resume on first user gesture
    ['click', 'keydown', 'touchstart'].forEach(evt => {
        document.addEventListener(evt, () => {
            if (audioCtx && audioCtx.state === 'suspended') {
                audioCtx.resume().catch(() => {});
            }
        }, { once: true, passive: true });
    });

    const SFX = {
        get enabled() { return sfxEnabled; },
        get volume() { return sfxVolume; },

        toggle() {
            sfxEnabled = !sfxEnabled;
            localStorage.setItem('rpg_sfx_enabled', sfxEnabled);
            if (masterGain && audioCtx) {
                masterGain.gain.setValueAtTime(sfxEnabled ? sfxVolume : 0, audioCtx.currentTime);
            }
            if (sfxEnabled) {
                this.playClick();
            }
            this.updateUiButtons();
            return sfxEnabled;
        },

        setVolume(val) {
            sfxVolume = Math.max(0, Math.min(1, parseFloat(val)));
            localStorage.setItem('rpg_sfx_volume', sfxVolume);
            if (masterGain && audioCtx && sfxEnabled) {
                masterGain.gain.setValueAtTime(sfxVolume, audioCtx.currentTime);
            }
        },

        updateUiButtons() {
            document.querySelectorAll('.sfx-toggle-btn').forEach(btn => {
                if (sfxEnabled) {
                    btn.classList.add('active');
                    btn.setAttribute('title', 'Sonidos de interfaz: ACTIVADOS');
                    btn.innerHTML = '<span>🔊</span> SFX ON';
                } else {
                    btn.classList.remove('active');
                    btn.setAttribute('title', 'Sonidos de interfaz: SILENCIADOS');
                    btn.innerHTML = '<span>🔇</span> SFX OFF';
                }
            });
        },

        /**
         * 1. Tactile Mechanical Button Click / Relay
         */
        playClick() {
            if (!sfxEnabled) return;
            const ctx = initAudioContext();
            if (!ctx) return;

            const t = ctx.currentTime;
            const osc = ctx.createOscillator();
            const gain = ctx.createGain();

            osc.type = 'triangle';
            osc.frequency.setValueAtTime(1100, t);
            osc.frequency.exponentialRampToValueAtTime(320, t + 0.022);

            gain.gain.setValueAtTime(0.28, t);
            gain.gain.exponentialRampToValueAtTime(0.001, t + 0.022);

            osc.connect(gain);
            gain.connect(masterGain);

            osc.start(t);
            osc.stop(t + 0.024);
        },

        /**
         * 2. CRT Screen / Mode Switch (Dual Harmonic Chime)
         */
        playTab() {
            if (!sfxEnabled) return;
            const ctx = initAudioContext();
            if (!ctx) return;

            const t = ctx.currentTime;
            
            // Dual tone (750Hz + 1500Hz)
            [750, 1500].forEach((freq, idx) => {
                const osc = ctx.createOscillator();
                const gain = ctx.createGain();

                osc.type = 'sine';
                osc.frequency.setValueAtTime(freq, t);
                osc.frequency.exponentialRampToValueAtTime(freq * 0.9, t + 0.045);

                const vol = idx === 0 ? 0.22 : 0.12;
                gain.gain.setValueAtTime(vol, t);
                gain.gain.exponentialRampToValueAtTime(0.001, t + 0.045);

                osc.connect(gain);
                gain.connect(masterGain);

                osc.start(t);
                osc.stop(t + 0.048);
            });
        },

        /**
         * 3. Iconic Motion Tracker Radar Ping (Turn Advance / Sensor Chirp)
         */
        playMotionTracker() {
            if (!sfxEnabled) return;
            const ctx = initAudioContext();
            if (!ctx) return;

            const t = ctx.currentTime;
            
            // Primary Ping
            const osc = ctx.createOscillator();
            const gain = ctx.createGain();

            osc.type = 'sine';
            osc.frequency.setValueAtTime(2250, t);
            osc.frequency.exponentialRampToValueAtTime(2100, t + 0.07);

            gain.gain.setValueAtTime(0.4, t);
            gain.gain.exponentialRampToValueAtTime(0.001, t + 0.07);

            osc.connect(gain);
            gain.connect(masterGain);

            osc.start(t);
            osc.stop(t + 0.075);

            // Resonant Echo / Sub-ping
            setTimeout(() => {
                if (!audioCtx) return;
                const t2 = audioCtx.currentTime;
                const osc2 = audioCtx.createOscillator();
                const gain2 = audioCtx.createGain();

                osc2.type = 'sine';
                osc2.frequency.setValueAtTime(2100, t2);
                gain2.gain.setValueAtTime(0.12, t2);
                gain2.gain.exponentialRampToValueAtTime(0.001, t2 + 0.05);

                osc2.connect(gain2);
                gain2.connect(masterGain);

                osc2.start(t2);
                osc2.stop(t2 + 0.055);
            }, 60);
        },

        /**
         * 4. Kinetic Dice Roll (Multi-pulse rattle on table)
         */
        playDiceRoll() {
            if (!sfxEnabled) return;
            const ctx = initAudioContext();
            if (!ctx) return;

            const t = ctx.currentTime;
            const rattleCount = 6;
            
            for (let i = 0; i < rattleCount; i++) {
                const delay = i * 0.038 + (Math.random() * 0.015);
                const impactT = t + delay;
                
                const osc = ctx.createOscillator();
                const gain = ctx.createGain();

                osc.type = 'triangle';
                const baseFreq = 220 + Math.random() * 380;
                osc.frequency.setValueAtTime(baseFreq, impactT);
                osc.frequency.exponentialRampToValueAtTime(baseFreq * 0.4, impactT + 0.025);

                const amp = (0.25 - (i * 0.025)) * (0.8 + Math.random() * 0.4);
                gain.gain.setValueAtTime(Math.max(0.05, amp), impactT);
                gain.gain.exponentialRampToValueAtTime(0.001, impactT + 0.025);

                osc.connect(gain);
                gain.connect(masterGain);

                osc.start(impactT);
                osc.stop(impactT + 0.028);
            }
        },

        /**
         * 5. Success Chime (Alien RPG 6 Success Rolled)
         */
        playSuccess() {
            if (!sfxEnabled) return;
            const ctx = initAudioContext();
            if (!ctx) return;

            const t = ctx.currentTime;
            [1100, 1650].forEach((freq, idx) => {
                const startT = t + (idx * 0.04);
                const osc = ctx.createOscillator();
                const gain = ctx.createGain();

                osc.type = 'sine';
                osc.frequency.setValueAtTime(freq, startT);

                gain.gain.setValueAtTime(0.25, startT);
                gain.gain.exponentialRampToValueAtTime(0.001, startT + 0.09);

                osc.connect(gain);
                gain.connect(masterGain);

                osc.start(startT);
                osc.stop(startT + 0.095);
            });
        },

        /**
         * 6. Weyland-Yutani Emergency Klaxon (Panic Roll & Threat Alarm)
         */
        playPanicAlarm() {
            if (!sfxEnabled) return;
            const ctx = initAudioContext();
            if (!ctx) return;

            const t = ctx.currentTime;
            // 2 Warbling alert pulses
            for (let i = 0; i < 2; i++) {
                const pulseStart = t + (i * 0.16);

                const osc = ctx.createOscillator();
                const gain = ctx.createGain();

                osc.type = 'sawtooth';
                osc.frequency.setValueAtTime(680, pulseStart);
                osc.frequency.linearRampToValueAtTime(940, pulseStart + 0.07);
                osc.frequency.linearRampToValueAtTime(540, pulseStart + 0.14);

                gain.gain.setValueAtTime(0.28, pulseStart);
                gain.gain.exponentialRampToValueAtTime(0.001, pulseStart + 0.14);

                osc.connect(gain);
                gain.connect(masterGain);

                osc.start(pulseStart);
                osc.stop(pulseStart + 0.15);
            }
        },

        playAlarm() {
            return this.playPanicAlarm();
        },

        /**
         * 7. Initiative Card Shuffle / Digital Token Stream
         */
        playShuffle() {
            if (!sfxEnabled) return;
            const ctx = initAudioContext();
            if (!ctx) return;

            const t = ctx.currentTime;
            const notes = [440, 660, 550, 880, 770, 1100];
            
            notes.forEach((freq, idx) => {
                const noteT = t + (idx * 0.024);
                const osc = ctx.createOscillator();
                const gain = ctx.createGain();

                osc.type = 'sine';
                osc.frequency.setValueAtTime(freq, noteT);

                gain.gain.setValueAtTime(0.18, noteT);
                gain.gain.exponentialRampToValueAtTime(0.001, noteT + 0.022);

                osc.connect(gain);
                gain.connect(masterGain);

                osc.start(noteT);
                osc.stop(noteT + 0.024);
            });
        },

        /**
         * 8. Armor Absorption Deflect (Kinetic Metallic Clink)
         */
        playArmor() {
            if (!sfxEnabled) return;
            const ctx = initAudioContext();
            if (!ctx) return;

            const t = ctx.currentTime;
            const osc = ctx.createOscillator();
            const gain = ctx.createGain();

            osc.type = 'sine';
            osc.frequency.setValueAtTime(1760, t);
            osc.frequency.exponentialRampToValueAtTime(880, t + 0.09);

            gain.gain.setValueAtTime(0.35, t);
            gain.gain.exponentialRampToValueAtTime(0.001, t + 0.09);

            osc.connect(gain);
            gain.connect(masterGain);

            osc.start(t);
            osc.stop(t + 0.095);
        },

        /**
         * 9. Xenomorph / Creature Attack Drone (Sub-bass Dread Pulse)
         */
        playCreature() {
            if (!sfxEnabled) return;
            const ctx = initAudioContext();
            if (!ctx) return;

            const t = ctx.currentTime;
            const osc = ctx.createOscillator();
            const gain = ctx.createGain();

            osc.type = 'sawtooth';
            osc.frequency.setValueAtTime(120, t);
            osc.frequency.exponentialRampToValueAtTime(38, t + 0.32);

            gain.gain.setValueAtTime(0.38, t);
            gain.gain.exponentialRampToValueAtTime(0.001, t + 0.32);

            osc.connect(gain);
            gain.connect(masterGain);

            osc.start(t);
            osc.stop(t + 0.33);
        },

        /**
         * 10. Soft Mechanical Typing Click (Inputs / Search)
         */
        playTyping() {
            if (!sfxEnabled) return;
            const ctx = initAudioContext();
            if (!ctx) return;

            const t = ctx.currentTime;
            const osc = ctx.createOscillator();
            const gain = ctx.createGain();

            osc.type = 'triangle';
            osc.frequency.setValueAtTime(450 + (Math.random() * 120), t);

            gain.gain.setValueAtTime(0.08, t);
            gain.gain.exponentialRampToValueAtTime(0.001, t + 0.015);

            osc.connect(gain);
            gain.connect(masterGain);

            osc.start(t);
            osc.stop(t + 0.016);
        }
    };

    // Attach to global window
    window.SFX = SFX;

    // Automatic delegation for common UI elements
    document.addEventListener('DOMContentLoaded', () => {
        SFX.updateUiButtons();

        // 1. Play click on navigation and action buttons
        document.body.addEventListener('click', (e) => {
            const btn = e.target.closest('button, .nav-link, .tab-btn, .char-card-link, .deploy-unit-card, .theme-opt-btn, .layout-opt-btn, .roster-row');
            if (btn) {
                // If it's a tab switch, play tab chime
                if (btn.classList.contains('tab-btn') || btn.classList.contains('master-tab') || btn.classList.contains('char-tab')) {
                    SFX.playTab();
                } else if (btn.classList.contains('sfx-toggle-btn')) {
                    // Handled directly by toggle
                } else {
                    SFX.playClick();
                }
            }
        }, true);

        // 2. Play subtle typing sound on search inputs (debounced)
        let typeTimer = null;
        document.body.addEventListener('input', (e) => {
            if (e.target.matches('input[type="text"], input[type="search"]')) {
                if (!typeTimer) {
                    SFX.playTyping();
                    typeTimer = setTimeout(() => { typeTimer = null; }, 55);
                }
            }
        }, true);
    });

})(window);
