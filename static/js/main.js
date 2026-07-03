// Horloge temps réel
function updateClock() {
    const now = new Date();
    const timeEl = document.getElementById('clock-time');
    const dateEl = document.getElementById('clock-date');
    if (timeEl) {
        timeEl.textContent = now.toLocaleTimeString('fr-FR');
    }
    if (dateEl) {
        dateEl.textContent = now.toLocaleDateString('fr-FR', {
            weekday: 'long', year: 'numeric', month: 'long', day: 'numeric'
        });
    }
}
setInterval(updateClock, 1000);
document.addEventListener('DOMContentLoaded', updateClock);

// Toggle du menu latéral (mobile)
document.addEventListener('DOMContentLoaded', function () {
    const toggle = document.querySelector('.sidebar-toggle');
    const sidebar = document.querySelector('.sidebar');
    if (toggle && sidebar) {
        toggle.addEventListener('click', function () {
            sidebar.classList.toggle('show');
        });
    }
});

// Connexion WebSocket au centre de supervision (temps réel)
function connectDashboardSocket(onMessage) {
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const socket = new WebSocket(protocol + '//' + window.location.host + '/ws/dashboard/');

    socket.onmessage = function (event) {
        const data = JSON.parse(event.data);
        if (typeof onMessage === 'function') {
            onMessage(data);
        }
    };

    socket.onclose = function () {
        setTimeout(() => connectDashboardSocket(onMessage), 5000);
    };

    return socket;
}
