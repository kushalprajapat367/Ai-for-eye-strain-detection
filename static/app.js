/**
 * EyeGuard AI - Frontend Application
 * Real-time eye strain monitoring dashboard
 */

// ─── DOM Elements ───
const elements = {
    videoFeed: document.getElementById('videoFeed'),
    videoOverlay: document.getElementById('videoOverlay'),
    faceStatus: document.getElementById('faceStatus'),
    sessionTimer: document.getElementById('sessionTimer'),
    alertBanner: document.getElementById('alertBanner'),
    alertText: document.getElementById('alertText'),
    alertDismiss: document.getElementById('alertDismiss'),
    strainScore: document.getElementById('strainScore'),
    gaugeFill: document.getElementById('gaugeFill'),
    strainLabel: document.getElementById('strainLabel'),
    blinkRate: document.getElementById('blinkRate'),
    blinkBar: document.getElementById('blinkBar'),
    earValue: document.getElementById('earValue'),
    earBar: document.getElementById('earBar'),
    distValue: document.getElementById('distValue'),
    distBar: document.getElementById('distBar'),
    totalBlinks: document.getElementById('totalBlinks'),
    breakTimerText: document.getElementById('breakTimerText'),
    breakFill: document.getElementById('breakFill'),
    btnTakeBreak: document.getElementById('btnTakeBreak'),
    btnEndBreak: document.getElementById('btnEndBreak'),
    btnReset: document.getElementById('btnReset'),
    breakOverlay: document.getElementById('breakOverlay'),
    breakCountdown: document.getElementById('breakCountdown'),
    btnSkipBreak: document.getElementById('btnSkipBreak'),
};

// ─── State ───
let currentStats = null;
let breakCountdownInterval = null;
let alertDismissed = false;
let lastAlertLevel = 'none';

// ─── Gauge Config ───
const GAUGE_CIRCUMFERENCE = 2 * Math.PI * 85; // ~534
const BREAK_CIRCUMFERENCE = 2 * Math.PI * 52;  // ~327

// ─── Initialize ───
function init() {
    // Video feed loaded
    elements.videoFeed.addEventListener('load', () => {
        elements.videoOverlay.classList.add('loaded');
    });

    elements.videoFeed.addEventListener('error', () => {
        elements.videoOverlay.classList.remove('loaded');
        elements.videoOverlay.querySelector('p').textContent = 'Camera connection failed';
    });

    // Alert dismiss
    elements.alertDismiss.addEventListener('click', () => {
        elements.alertBanner.classList.add('hidden');
        alertDismissed = true;
        setTimeout(() => { alertDismissed = false; }, 10000);
    });

    // Break buttons
    elements.btnTakeBreak.addEventListener('click', startBreak);
    elements.btnEndBreak.addEventListener('click', endBreak);
    elements.btnSkipBreak.addEventListener('click', endBreak);

    // Reset
    elements.btnReset.addEventListener('click', resetSession);

    // Start polling stats
    fetchStats();
    setInterval(fetchStats, 500);

    // Session timer update
    setInterval(updateSessionTimer, 1000);
}

// ─── Fetch Stats ───
async function fetchStats() {
    try {
        const response = await fetch('/api/stats');
        if (!response.ok) throw new Error('Failed to fetch');
        currentStats = await response.json();
        updateDashboard(currentStats);
    } catch (err) {
        console.warn('Stats fetch error:', err);
    }
}

// ─── Update Dashboard ───
function updateDashboard(stats) {
    // Strain Score Gauge
    const score = stats.strain_score || 0;
    const offset = GAUGE_CIRCUMFERENCE - (score / 100) * GAUGE_CIRCUMFERENCE;
    elements.gaugeFill.style.strokeDashoffset = offset;
    elements.strainScore.textContent = score;

    // Gauge color
    let gaugeColor, labelClass, labelText;
    if (score < 20) {
        gaugeColor = 'var(--green)';
        labelClass = 'low';
        labelText = 'Low Strain';
    } else if (score < 40) {
        gaugeColor = 'var(--yellow)';
        labelClass = 'moderate';
        labelText = 'Moderate Strain';
    } else if (score < 65) {
        gaugeColor = 'var(--orange)';
        labelClass = 'high';
        labelText = 'High Strain';
    } else {
        gaugeColor = 'var(--red)';
        labelClass = 'severe';
        labelText = 'Severe Strain';
    }

    elements.gaugeFill.style.stroke = gaugeColor;
    elements.strainLabel.className = 'strain-label ' + labelClass;
    elements.strainLabel.textContent = stats.face_detected ? labelText : 'No Data';

    // Blink Rate
    const blinkRate = stats.blink_rate || 0;
    elements.blinkRate.textContent = blinkRate;
    const blinkPct = Math.min((blinkRate / 40) * 100, 100);
    elements.blinkBar.style.width = blinkPct + '%';
    elements.blinkBar.className = 'metric-bar-fill ' +
        (blinkRate < 8 ? 'danger' : blinkRate < 12 ? 'warning' : blinkRate <= 25 ? 'good' : 'warning');

    // Eye Aspect Ratio
    const ear = stats.avg_ear || 0;
    elements.earValue.textContent = ear.toFixed(2);
    const earPct = Math.min((ear / 0.4) * 100, 100);
    elements.earBar.style.width = earPct + '%';
    elements.earBar.className = 'metric-bar-fill ' +
        (ear < 0.18 ? 'danger' : ear < 0.22 ? 'warning' : 'good');

    // Distance
    const dist = stats.distance || 0;
    elements.distValue.textContent = dist > 0 ? Math.round(dist) : '--';
    const distPct = dist > 0 ? Math.min((dist / 100) * 100, 100) : 0;
    elements.distBar.style.width = distPct + '%';
    elements.distBar.className = 'metric-bar-fill ' +
        (dist > 0 && dist < 35 ? 'danger' : dist > 0 && dist < 50 ? 'warning' : 'good');

    // Total Blinks
    elements.totalBlinks.textContent = stats.total_blinks || 0;

    // Face Status
    const statusDot = elements.faceStatus.querySelector('.status-dot');
    const statusText = elements.faceStatus.querySelector('span:last-child');
    if (stats.face_detected) {
        statusDot.className = 'status-dot online';
        statusText.textContent = 'Face detected';
    } else {
        statusDot.className = 'status-dot offline';
        statusText.textContent = 'No face detected';
    }

    // Break Timer
    updateBreakTimer(stats.time_since_break || 0);

    // Alerts
    updateAlert(stats.alert_message, stats.alert_level);
}

// ─── Break Timer ───
const BREAK_INTERVAL_SECONDS = 1200; // 20 minutes

function updateBreakTimer(timeSinceBreak) {
    const remaining = Math.max(0, BREAK_INTERVAL_SECONDS - timeSinceBreak);
    const mins = Math.floor(remaining / 60);
    const secs = Math.floor(remaining % 60);
    elements.breakTimerText.textContent = `${mins}:${secs.toString().padStart(2, '0')}`;

    // Update ring
    const progress = timeSinceBreak / BREAK_INTERVAL_SECONDS;
    const offset = BREAK_CIRCUMFERENCE - progress * BREAK_CIRCUMFERENCE;
    elements.breakFill.style.strokeDashoffset = Math.max(0, offset);

    // Color coding
    if (progress >= 1) {
        elements.breakFill.classList.add('danger');
        elements.breakFill.classList.remove('warning');
    } else if (progress >= 0.75) {
        elements.breakFill.classList.add('warning');
        elements.breakFill.classList.remove('danger');
    } else {
        elements.breakFill.classList.remove('warning', 'danger');
    }
}

// ─── Alert Handling ───
function updateAlert(message, level) {
    if (alertDismissed && level === lastAlertLevel) return;

    if (!message || level === 'none') {
        elements.alertBanner.classList.add('hidden');
        lastAlertLevel = 'none';
        return;
    }

    elements.alertBanner.classList.remove('hidden', 'level-info', 'level-warning', 'level-danger');
    elements.alertBanner.classList.add('level-' + level);
    elements.alertText.textContent = message;
    lastAlertLevel = level;
}

// ─── Session Timer ───
function updateSessionTimer() {
    if (!currentStats) return;
    const duration = currentStats.session_duration || 0;
    const hours = Math.floor(duration / 3600);
    const mins = Math.floor((duration % 3600) / 60);
    const secs = Math.floor(duration % 60);
    const timeStr = `${hours.toString().padStart(2, '0')}:${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
    elements.sessionTimer.querySelector('span').textContent = timeStr;
}

// ─── Break Actions ───
async function startBreak() {
    try {
        await fetch('/api/break_start', { method: 'POST' });
        elements.btnTakeBreak.style.display = 'none';
        elements.btnEndBreak.style.display = 'inline-flex';
        elements.breakOverlay.classList.remove('hidden');

        // Start 20-second countdown
        let countdown = 20;
        elements.breakCountdown.textContent = countdown;

        breakCountdownInterval = setInterval(() => {
            countdown--;
            elements.breakCountdown.textContent = countdown;

            if (countdown <= 0) {
                endBreak();
            }
        }, 1000);
    } catch (err) {
        console.error('Break start error:', err);
    }
}

async function endBreak() {
    try {
        if (breakCountdownInterval) {
            clearInterval(breakCountdownInterval);
            breakCountdownInterval = null;
        }

        await fetch('/api/break_end', { method: 'POST' });
        elements.breakOverlay.classList.add('hidden');
        elements.btnTakeBreak.style.display = 'inline-flex';
        elements.btnEndBreak.style.display = 'none';
    } catch (err) {
        console.error('Break end error:', err);
    }
}

// ─── Reset Session ───
async function resetSession() {
    if (!confirm('Reset the entire session? All data will be lost.')) return;

    try {
        await fetch('/api/reset', { method: 'POST' });
        currentStats = null;
    } catch (err) {
        console.error('Reset error:', err);
    }
}

// ─── Start ───
document.addEventListener('DOMContentLoaded', init);
