/* Interactive 14-step spotlight, pulsing focus circle & animated SVG arrow tour for PSSC Technical Staff */
(() => {
    const STORAGE_KEY = 'pssc_staff_tour_disabled';

    function resetToBooth(collapseSidebar = false) {
        if (typeof window.closeSettingsDrawer === 'function') window.closeSettingsDrawer();
        document.getElementById('navBooth')?.click();
        const sidebar = document.getElementById('appSidebar');
        if (collapseSidebar && sidebar && !sidebar.classList.contains('is-collapsed')) {
            document.getElementById('btnToggleSidebar')?.click();
        }
    }

    const STEPS = [
        {
            centered: true,
            kind: 'welcome',
            badge: 'Welcome',
            title: 'Hello, PSSC Staff!',
            text: 'Would you like a quick guided tutorial of the PhotoBooth software so you know how everything works around here?',
            prepare() {
                resetToBooth(true);
            }
        },
        {
            selector: '#viewfinderWrapper',
            title: 'Live Camera Viewfinder',
            text: 'Check guest framing and lighting here before starting. The second screen at /guest mirrors this live feed automatically.',
            placement: 'right',
            prepare() {
                resetToBooth(true);
            }
        },
        {
            selector: '.ticket-preview-card',
            title: 'Live Photostrip Preview',
            text: 'Preview the selected strip design here. As each photo is taken, shots appear live inside the strip preview slots.',
            placement: 'left',
            prepare() {
                resetToBooth(false);
            }
        },
        {
            selector: '#templateCardsGrid',
            title: 'Choose an Event Template',
            text: 'Click any approved template (such as Christmas - Red or Christmas - Green) to update both the booth and guest screen.',
            placement: 'left',
            prepare() {
                resetToBooth(false);
            }
        },
        {
            selector: '.booth-opts',
            title: 'Guest Name & Capture Options',
            text: 'Type the guest name for tracking, then pick Filter, Layout (1 or 2 Strips), Corners, and countdown Delay (3s or 5s).',
            placement: 'top',
            prepare() {
                resetToBooth(false);
            }
        },
        {
            selector: '#btnStartBooth',
            title: 'Start the Photo Session',
            text: 'Click Pose & Snap to launch the 3-shot countdown. Voice prompts guide guests and open the Print & QR window at the end.',
            placement: 'top',
            prepare() {
                resetToBooth(false);
            }
        },
        {
            selector: '.topbar-right',
            title: 'Display, Settings & Queue Bar',
            text: 'Switch Fullscreen mode, toggle Snowfall, change Light/Dark theme, pull open Settings, or click the Queue counter to reset it.',
            placement: 'bottom',
            prepare() {
                resetToBooth(false);
            }
        },
        {
            selector: '.gallery-toolbar',
            title: 'Session Gallery & Order Tracker',
            text: 'Filter All, Unpaid, or Not Given orders, click Sync Sheets to refresh statuses, or click any strip card to reprint or check RAW files.',
            placement: 'bottom',
            prepare() {
                if (typeof window.closeSettingsDrawer === 'function') window.closeSettingsDrawer();
                document.getElementById('navGallery')?.click();
            }
        },
        {
            selector: '.studio-lib-toolbar',
            title: 'Templates Library & Zoom View',
            text: 'Switch between Standard and Zoomed card previews, or click any template image below to inspect its artwork full-size.',
            placement: 'bottom',
            prepare() {
                if (typeof window.closeSettingsDrawer === 'function') window.closeSettingsDrawer();
                document.getElementById('navStudio')?.click();
            }
        },
        {
            selector: '#settingsCameraCard',
            title: 'Camera & Microphone Setup',
            text: 'Pick the active webcam (like Iriun Webcam), click Refresh if reconnecting, toggle Mirror ON/OFF, or select the RAW video mic.',
            placement: 'left',
            prepare() {
                if (typeof window.openSettingsDrawer === 'function') window.openSettingsDrawer('audio');
            }
        },
        {
            selector: '#settingsAudioCard',
            title: 'Sound & Volume Levels',
            text: 'Adjust Voice Guide, Background Music, and Sound Effects sliders with live Test, Play, Snap, and Beep previews, or click Mute All.',
            placement: 'left',
            prepare() {
                if (typeof window.openSettingsDrawer === 'function') window.openSettingsDrawer('audio');
            }
        },
        {
            selector: '#settingsTourCard',
            title: 'Disable Startup Guided Tour',
            text: 'Switch this toggle off when you no longer need the guided tour on every reload. You can also click Replay Guided Tour anytime.',
            placement: 'left',
            prepare() {
                if (typeof window.openSettingsDrawer === 'function') window.openSettingsDrawer('audio');
            }
        },
        {
            selector: '#settings-pane-music > .drawer-section',
            title: 'Background Music & Player',
            text: 'Search approved event tracks, switch between Songs and Playlists, and control playback, shuffle, repeat, and music volume.',
            placement: 'left',
            prepare() {
                if (typeof window.openSettingsDrawer === 'function') window.openSettingsDrawer('music');
            }
        },
        {
            selector: '#settings-pane-sync > .drawer-section',
            title: 'Saving Options & Cloud Sync',
            text: 'Toggle Local autosave or Cloud saving (Google Sheets & Drive) here. Guests can scan the matching QR code on both screens. Private webhook links stay locked for Staff.',
            placement: 'left',
            prepare() {
                if (typeof window.openSettingsDrawer === 'function') window.openSettingsDrawer('sync');
            }
        },
        {
            selector: '.sidebar-staff-footer',
            title: 'Protected PSSC Staff Mode',
            text: 'Scripts, cloud settings, and deletions stay protected during events. Ask the PSSC Lead Admin to unlock with the Admin PIN if needed.',
            placement: 'right',
            prepare() {
                if (typeof window.closeSettingsDrawer === 'function') window.closeSettingsDrawer();
                document.getElementById('navBooth')?.click();
                const sidebar = document.getElementById('appSidebar');
                if (sidebar && sidebar.classList.contains('is-collapsed')) {
                    document.getElementById('btnToggleSidebar')?.click();
                }
            }
        },
        {
            centered: true,
            kind: 'outro',
            title: 'Did ya get it?',
            text: "If you did, click the Okay button. If you don't get it, click the Replay button to learn about the PhotoBooth again.",
            prepare() {
                resetToBooth(true);
            }
        }
    ];

    let overlay = null;
    let backdrop = null;
    let spotlight = null;
    let beacon = null;
    let arrowSvg = null;
    let arrowPath = null;
    let popover = null;
    let progressFill = null;
    let stepBadge = null;
    let stepTitle = null;
    let stepText = null;
    let btnSkip = null;
    let btnPrev = null;
    let btnReplay = null;
    let btnNext = null;

    let currentIdx = 0;
    let isActive = false;
    let settleTimer = null;

    function isAutoTourDisabled() {
        try {
            return localStorage.getItem(STORAGE_KEY) === 'true';
        } catch {
            return false;
        }
    }

    function ensureOverlay() {
        if (overlay) return;

        overlay = document.createElement('div');
        overlay.id = 'staffTourOverlay';
        overlay.className = 'tour-overlay hidden';
        overlay.setAttribute('aria-live', 'polite');

        overlay.innerHTML = `
            <div class="tour-backdrop-click"></div>
            <div class="tour-spotlight" aria-hidden="true"></div>
            <div class="tour-beacon" aria-hidden="true">
                <span class="tour-beacon-ring"></span>
                <span class="tour-beacon-core"></span>
            </div>
            <svg class="tour-arrow-svg" aria-hidden="true">
                <defs>
                    <marker id="tourArrowHead" markerWidth="10" markerHeight="10" refX="7" refY="5" orient="auto" markerUnits="strokeWidth">
                        <path d="M1,1 L9,5 L1,9 L3.2,5 Z" class="tour-arrow-head-fill"></path>
                    </marker>
                </defs>
                <path class="tour-arrow-glow" d=""></path>
                <path class="tour-arrow-path" d="" marker-end="url(#tourArrowHead)"></path>
            </svg>
            <div class="tour-popover" role="dialog" aria-modal="true" aria-labelledby="tourStepTitle">
                <div class="tour-progress-track"><div class="tour-progress-fill"></div></div>
                <div class="tour-popover-head">
                    <span class="tour-step-pill" id="tourStepBadge">Step 1 of ${STEPS.length}</span>
                    <button type="button" class="tour-close-x" id="btnTourClose" aria-label="Close guided tour" title="Close">
                        <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg>
                    </button>
                </div>
                <h3 class="tour-popover-title" id="tourStepTitle"></h3>
                <p class="tour-popover-text" id="tourStepText"></p>
                <div class="tour-popover-actions">
                    <button type="button" class="btn btn-secondary btn-sm tour-skip-btn" id="btnTourSkip">Skip</button>
                    <div class="tour-nav-group">
                        <button type="button" class="btn btn-secondary btn-sm" id="btnTourBack">Back</button>
                        <button type="button" class="btn btn-secondary btn-sm tour-replay-btn hidden" id="btnTourReplay">Replay</button>
                        <button type="button" class="btn studio-import-btn tour-next-btn" id="btnTourNext">Next</button>
                    </div>
                </div>
            </div>
        `;

        document.body.appendChild(overlay);

        backdrop = overlay.querySelector('.tour-backdrop-click');
        spotlight = overlay.querySelector('.tour-spotlight');
        beacon = overlay.querySelector('.tour-beacon');
        arrowSvg = overlay.querySelector('.tour-arrow-svg');
        arrowPath = overlay.querySelector('.tour-arrow-path');
        popover = overlay.querySelector('.tour-popover');
        progressFill = overlay.querySelector('.tour-progress-fill');
        stepBadge = overlay.querySelector('#tourStepBadge');
        stepTitle = overlay.querySelector('#tourStepTitle');
        stepText = overlay.querySelector('#tourStepText');
        btnSkip = overlay.querySelector('#btnTourSkip');
        btnPrev = overlay.querySelector('#btnTourBack');
        btnReplay = overlay.querySelector('#btnTourReplay');
        btnNext = overlay.querySelector('#btnTourNext');

        overlay.querySelector('#btnTourClose').addEventListener('click', stopTour);
        btnSkip.addEventListener('click', stopTour);
        btnPrev.addEventListener('click', () => goToStep(currentIdx - 1));
        btnReplay.addEventListener('click', () => goToStep(1));
        btnNext.addEventListener('click', () => {
            if (currentIdx >= STEPS.length - 1) {
                stopTour();
            } else {
                goToStep(currentIdx + 1);
            }
        });
    }

    function computeRectWithPadding(el, pad = 7) {
        const r = el.getBoundingClientRect();
        const vw = window.innerWidth;
        const vh = window.innerHeight;
        const left = Math.max(4, r.left - pad);
        const top = Math.max(4, r.top - pad);
        const right = Math.min(vw - 4, r.right + pad);
        const bottom = Math.min(vh - 4, r.bottom + pad);
        return {
            left,
            top,
            right,
            bottom,
            width: Math.max(24, right - left),
            height: Math.max(24, bottom - top),
            cx: (left + right) / 2,
            cy: (top + bottom) / 2
        };
    }

    function placePopoverAndArrow(spot, preferred) {
        const vw = window.innerWidth;
        const vh = window.innerHeight;
        const popW = Math.min(308, vw - 24);
        popover.style.width = `${popW}px`;
        const popH = popover.offsetHeight || 195;
        const gap = 46;
        const margin = 14;

        const candidates = [preferred, 'right', 'left', 'bottom', 'top'].filter((v, i, a) => v && a.indexOf(v) === i);
        let chosenSide = candidates[0];
        let x = null;
        let y = null;

        for (const side of candidates) {
            if (side === 'right' && spot.right + gap + popW <= vw - margin) {
                chosenSide = 'right';
                x = spot.right + gap;
                y = Math.min(Math.max(margin, spot.cy - popH / 2), vh - popH - margin);
                break;
            }
            if (side === 'left' && spot.left - gap - popW >= margin) {
                chosenSide = 'left';
                x = spot.left - gap - popW;
                y = Math.min(Math.max(margin, spot.cy - popH / 2), vh - popH - margin);
                break;
            }
            if (side === 'bottom' && spot.bottom + gap + popH <= vh - margin) {
                chosenSide = 'bottom';
                x = Math.min(Math.max(margin, spot.cx - popW / 2), vw - popW - margin);
                y = spot.bottom + gap;
                break;
            }
            if (side === 'top' && spot.top - gap - popH >= margin) {
                chosenSide = 'top';
                x = Math.min(Math.max(margin, spot.cx - popW / 2), vw - popW - margin);
                y = spot.top - gap - popH;
                break;
            }
        }

        if (x === null || y === null) {
            x = Math.min(Math.max(margin, vw - popW - 28), vw - popW - margin);
            y = Math.min(Math.max(margin, vh - popH - 28), vh - popH - margin);
            chosenSide = spot.cx < x ? 'right' : 'left';
        }

        popover.style.left = `${Math.round(x)}px`;
        popover.style.top = `${Math.round(y)}px`;

        const pr = {
            left: x,
            top: y,
            right: x + popW,
            bottom: y + popH,
            cx: x + popW / 2,
            cy: y + popH / 2
        };

        let sx, sy, tx, ty, cx1, cy1;
        if (chosenSide === 'right') {
            sx = pr.left;
            sy = Math.min(Math.max(pr.top + 24, spot.cy), pr.bottom - 24);
            tx = spot.right + 5;
            ty = Math.min(Math.max(spot.top + 16, sy), spot.bottom - 16);
            cx1 = (sx + tx) / 2;
            cy1 = sy - 26;
        } else if (chosenSide === 'left') {
            sx = pr.right;
            sy = Math.min(Math.max(pr.top + 24, spot.cy), pr.bottom - 24);
            tx = spot.left - 5;
            ty = Math.min(Math.max(spot.top + 16, sy), spot.bottom - 16);
            cx1 = (sx + tx) / 2;
            cy1 = sy - 26;
        } else if (chosenSide === 'bottom') {
            sx = Math.min(Math.max(pr.left + 28, spot.cx), pr.right - 28);
            sy = pr.top;
            tx = spot.cx;
            ty = spot.bottom + 5;
            cx1 = sx + 26;
            cy1 = (sy + ty) / 2;
        } else {
            sx = Math.min(Math.max(pr.left + 28, spot.cx), pr.right - 28);
            sy = pr.bottom;
            tx = spot.cx;
            ty = spot.top - 5;
            cx1 = sx - 26;
            cy1 = (sy + ty) / 2;
        }

        const d = `M ${Math.round(sx)} ${Math.round(sy)} Q ${Math.round(cx1)} ${Math.round(cy1)} ${Math.round(tx)} ${Math.round(ty)}`;
        arrowSvg.setAttribute('viewBox', `0 0 ${vw} ${vh}`);
        arrowPath.setAttribute('d', d);
        overlay.querySelector('.tour-arrow-glow').setAttribute('d', d);

        beacon.style.left = `${Math.round(tx)}px`;
        beacon.style.top = `${Math.round(ty)}px`;
    }

    function positionCurrentStep() {
        if (!isActive) return;
        const step = STEPS[currentIdx];

        if (step.centered) {
            const vw = window.innerWidth;
            const vh = window.innerHeight;
            const popW = Math.min(360, vw - 24);
            popover.style.width = `${popW}px`;
            const popH = popover.offsetHeight || 200;
            popover.style.left = `${Math.round((vw - popW) / 2)}px`;
            popover.style.top = `${Math.round((vh - popH) / 2)}px`;
            return;
        }

        const target = document.querySelector(step.selector);
        if (!target) return;

        target.scrollIntoView({ block: 'nearest', inline: 'nearest' });

        const rect = target.getBoundingClientRect();
        if (rect.width === 0 || rect.height === 0) return;

        const spot = computeRectWithPadding(target, 7);
        spotlight.style.left = `${Math.round(spot.left)}px`;
        spotlight.style.top = `${Math.round(spot.top)}px`;
        spotlight.style.width = `${Math.round(spot.width)}px`;
        spotlight.style.height = `${Math.round(spot.height)}px`;

        placePopoverAndArrow(spot, step.placement);
    }

    function goToStep(idx) {
        if (!isActive) return;
        clearTimeout(settleTimer);
        currentIdx = Math.max(0, Math.min(STEPS.length - 1, idx));
        const step = STEPS[currentIdx];
        const isWelcome = step.kind === 'welcome';
        const isOutro = step.kind === 'outro';
        const totalTutorialSteps = STEPS.length - 1;

        if (typeof step.prepare === 'function') {
            step.prepare();
        }

        overlay.classList.toggle('is-centered-step', Boolean(step.centered));
        stepBadge.textContent = isWelcome ? (step.badge || 'Welcome') : `Step ${currentIdx} of ${totalTutorialSteps}`;
        stepTitle.textContent = step.title;
        stepText.textContent = step.text;
        progressFill.style.width = isWelcome ? '0%' : `${Math.round((currentIdx / totalTutorialSteps) * 100)}%`;
        btnPrev.classList.toggle('hidden', isWelcome);
        btnPrev.disabled = currentIdx <= 1;
        btnSkip.classList.toggle('hidden', isOutro);
        btnSkip.textContent = isWelcome ? 'No, thanks' : 'Skip';
        btnReplay.classList.toggle('hidden', !isOutro);
        btnNext.textContent = isWelcome ? 'Start Tutorial' : (isOutro ? 'Okay' : 'Next');

        requestAnimationFrame(() => {
            positionCurrentStep();
            settleTimer = setTimeout(positionCurrentStep, 280);
        });
    }

    function startTour(startIndex = 0) {
        ensureOverlay();
        isActive = true;
        overlay.classList.remove('hidden');
        goToStep(startIndex);
    }

    function stopTour() {
        if (!overlay || !isActive) return;
        clearTimeout(settleTimer);
        isActive = false;
        overlay.classList.add('hidden');
    }

    window.startStaffTour = startTour;
    window.stopStaffTour = stopTour;

    document.addEventListener('DOMContentLoaded', () => {
        const autoToggle = document.getElementById('toggleAutoTourOnVisit');
        if (autoToggle) {
            autoToggle.checked = !isAutoTourDisabled();
            autoToggle.addEventListener('change', () => {
                try {
                    localStorage.setItem(STORAGE_KEY, String(!autoToggle.checked));
                } catch {}
            });
        }

        document.getElementById('btnReplayTourInSettings')?.addEventListener('click', () => {
            startTour(1);
        });

        window.addEventListener('resize', () => {
            if (isActive) positionCurrentStep();
        });

        document.addEventListener('keydown', (e) => {
            if (!isActive) return;
            if (e.key === 'Escape') {
                e.preventDefault();
                stopTour();
            } else if (e.key === 'ArrowRight') {
                e.preventDefault();
                if (currentIdx >= STEPS.length - 1) stopTour();
                else goToStep(currentIdx + 1);
            } else if (e.key === 'ArrowLeft') {
                e.preventDefault();
                if (currentIdx > 1) goToStep(currentIdx - 1);
            }
        });

        if (!isAutoTourDisabled()) {
            setTimeout(() => startTour(0), 500);
        }
    });
})();
