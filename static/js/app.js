let ytPlayer;
let isYtReady = false;
let currentAmbientUrl = localStorage.getItem('ambientUrl');
let currentAmbientName = localStorage.getItem('ambientName');
let isAmbientPlaying = localStorage.getItem('ambientPlaying') === 'true';
let ambientVolume = parseInt(localStorage.getItem('ambientVolume') || '50');

// 1. YouTube Iframe API Initialization
const tag = document.createElement('script');
tag.src = "https://www.youtube.com/iframe_api";
const firstScriptTag = document.getElementsByTagName('script')[0];
firstScriptTag.parentNode.insertBefore(tag, firstScriptTag);

window.onYouTubeIframeAPIReady = function() {
    const vid = extractVideoID(currentAmbientUrl);
    const playerVars = {
        'playsinline': 1,
        'autoplay': 0, // We handle autoplay manually
        'controls': 0,
        'loop': 1
    };
    if (vid) playerVars.playlist = vid; // Necesario para el bucle de un solo vídeo
    
    let playerOptions = {
        height: '200',
        width: '200',
        playerVars: playerVars,
        events: {
            'onReady': onPlayerReady,
            'onStateChange': onPlayerStateChange
        }
    };
    if (vid) {
        playerOptions.videoId = vid;
    } else {
        // Use a 1-second silent video or just avoid setting videoId
        playerOptions.videoId = 'aqz-KE-bpKQ'; // 1 second of silence, standard workaround
    }
    
    ytPlayer = new YT.Player('yt-player', playerOptions);
}

function extractVideoID(url) {
    if (!url) return null;
    let match = url.match(/(?:youtu\.be\/|youtube\.com\/(?:embed\/|v\/|watch\?v=|watch\?.+&v=))([^"&?\/\s]{11})/);
    return match ? match[1] : null;
}

function onPlayerReady(event) {
    isYtReady = true;
    window.ytPlayer = ytPlayer;      // expuesto para depuración / diagnóstico
    window.isYtReady = true;
    event.target.setVolume(ambientVolume);
    if (currentAmbientUrl) {
        document.getElementById('ambient-audio-bar').style.display = 'flex';
        document.getElementById('ambient-scene-name').innerText = currentAmbientName;
        if (isAmbientPlaying) {
            try { ytPlayer.playVideo(); } catch (e) {}
            // Tras una recarga completa el navegador puede bloquear el autoplay (no hay gesto
            // del usuario). Comprobamos si arrancó de verdad; si no, dejamos el botón en PLAY
            // para que la escena guardada se reanude con un solo clic (que sí es un gesto).
            setTimeout(function() {
                var playing = false;
                try { playing = ytPlayer.getPlayerState && ytPlayer.getPlayerState() === 1; } catch (e) {}
                document.getElementById('ambient-play-btn').innerText = playing ? 'PAUSE' : 'PLAY';
            }, 1200);
        } else {
            document.getElementById('ambient-play-btn').innerText = 'PLAY';
        }
    }
}

function onPlayerStateChange(event) {
    if (event.data === 1) {
        document.getElementById('ambient-play-btn').innerText = 'PAUSE';
        localStorage.setItem('ambientPlaying', 'true');
        isAmbientPlaying = true;
    } else if (event.data === 2) {
        document.getElementById('ambient-play-btn').innerText = 'PLAY';
        localStorage.setItem('ambientPlaying', 'false');
        isAmbientPlaying = false;
    }
}

// 2. Global Audio Controls
window.setAmbientAudio = function(url, name) {
    if (!url) {
        alert("No hay URL de audio configurada para esta localización.");
        return;
    }
    
    currentAmbientUrl = url;
    currentAmbientName = name;
    localStorage.setItem('ambientUrl', url);
    localStorage.setItem('ambientName', name);
    localStorage.setItem('ambientPlaying', 'true');
    isAmbientPlaying = true;
    
    document.getElementById('ambient-audio-bar').style.display = 'flex';
    document.getElementById('ambient-scene-name').innerText = name;
    
    if (isYtReady) {
        const vid = extractVideoID(url);
        if (vid) {
            ytPlayer.loadVideoById({videoId: vid});
            ytPlayer.setLoop(true);
            document.getElementById('ambient-play-btn').innerText = 'PAUSE';
        } else {
            alert("No se pudo extraer el ID del vídeo de YouTube. Comprueba la URL.");
        }
    }
}

window.toggleAmbientAudio = function() {
    if (!isYtReady) return;
    if (isAmbientPlaying) {
        ytPlayer.pauseVideo();
    } else {
        ytPlayer.playVideo();
    }
}

window.stopAmbientAudio = function() {
    if (!isYtReady) return;
    ytPlayer.stopVideo();
    document.getElementById('ambient-audio-bar').style.display = 'none';
    localStorage.removeItem('ambientUrl');
    localStorage.removeItem('ambientName');
    localStorage.setItem('ambientPlaying', 'false');
    isAmbientPlaying = false;
    currentAmbientUrl = null;
}

window.setAmbientVolume = function(vol) {
    ambientVolume = parseInt(vol);
    localStorage.setItem('ambientVolume', vol);
    if (isYtReady) {
        ytPlayer.setVolume(ambientVolume);
    }
}

// 3. SPA-lite Router
function initRouter() {
    document.addEventListener('click', e => {
        const link = e.target.closest('a');
        if (!link) return;
        const href = link.getAttribute('href');
        
        if (href && href.startsWith('/') && !link.hasAttribute('target') && !link.hasAttribute('download')) {
            // Except for API endpoints or toggle GM
            if (href.startsWith('/api/')) return;
            
            e.preventDefault();
            navigateTo(href);
        }
    });

    window.addEventListener('popstate', () => {
        navigateTo(window.location.pathname + window.location.search, false);
    });
}

function navigateTo(url, pushState = true) {
    document.querySelectorAll('.nav-link').forEach(link => {
        if (link.getAttribute('href') === url.split('?')[0]) {
            link.classList.add('active');
        } else {
            link.classList.remove('active');
        }
    });

    fetch(url)
        .then(response => {
            if (response.redirected) {
                url = response.url;
            }
            return response.text();
        })
        .then(html => {
            const parser = new DOMParser();
            const doc = parser.parseFromString(html, 'text/html');
            const newContent = doc.querySelector('.content-area');

            if (newContent) {
                const container = document.querySelector('.content-area');

                // 1) Extrae los <script> del documento parseado ANTES de volcar el HTML.
                //    (innerHTML no ejecuta scripts y, según el navegador, ni los conserva
                //    como elementos consultables — por eso la versión anterior fallaba.)
                const scriptSources = Array.from(newContent.querySelectorAll('script'));
                scriptSources.forEach(s => s.remove());

                // 2) Vuelca el HTML sin scripts.
                container.innerHTML = newContent.innerHTML;

                // 3) Re-ejecuta cada script recreándolo como elemento nuevo (código tomado
                //    del documento parseado). Al insertarlo en el DOM vivo, se ejecuta.
                scriptSources.forEach(oldScript => {
                    const newScript = document.createElement('script');
                    Array.from(oldScript.attributes).forEach(attr => newScript.setAttribute(attr.name, attr.value));
                    if (oldScript.src) {
                        newScript.src = oldScript.src;
                    } else {
                        newScript.textContent = oldScript.textContent;
                    }
                    container.appendChild(newScript);
                });

                if (pushState) {
                    window.history.pushState({}, '', url);
                }
            } else {
                window.location.href = url;
            }
        })
        .catch(err => {
            console.error("Navigation error:", err);
            window.location.href = url;
        });
}

document.addEventListener('DOMContentLoaded', () => {
    initRouter();
    
    const currentPath = window.location.pathname;
    document.querySelectorAll('.nav-link').forEach(link => {
        if (link.getAttribute('href') === currentPath) {
            link.classList.add('active');
        }
    });
    
    const volSlider = document.getElementById('ambient-vol');
    if (volSlider) {
        volSlider.value = ambientVolume;
    }
});
