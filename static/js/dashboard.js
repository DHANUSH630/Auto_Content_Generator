/**
 * Auto Content Generator — Dashboard JavaScript
 * Handles all UI interactions, API calls, and chart rendering
 */

// ═══════════════════════════════════════════
//  Constants & State
// ═══════════════════════════════════════════
const API = '';
let currentPost = null;
let timelineChart = null;
let platformChart = null;

// Gradient colors for visual chips
const GRADIENTS = {
    sunset:     'linear-gradient(135deg, #ff5e4d, #ff9a00)',
    ocean:      'linear-gradient(135deg, #00529c, #00babc)',
    forest:     'linear-gradient(135deg, #116430, #50b450)',
    neon:       'linear-gradient(135deg, #833ab4, #fd1d1d)',
    midnight:   'linear-gradient(135deg, #0f0c29, #302b63)',
    lavender:   'linear-gradient(135deg, #9664dc, #dc96ff)',
    fire:       'linear-gradient(135deg, #ff4136, #ffaf00)',
    arctic:     'linear-gradient(135deg, #3c91e6, #b4e6ff)',
    rose:       'linear-gradient(135deg, #be2864, #ff82aa)',
    gold:       'linear-gradient(135deg, #b48214, #ffd250)',
    deep_space: 'linear-gradient(135deg, #0a0a28, #321450)',
    emerald:    'linear-gradient(135deg, #007850, #00dc82)',
};


// ═══════════════════════════════════════════
//  Utility Functions
// ═══════════════════════════════════════════

async function api(path, options = {}) {
    try {
        const res = await fetch(`${API}${path}`, {
            headers: { 'Content-Type': 'application/json', ...options.headers },
            ...options,
        });
        if (!res.ok) {
            const err = await res.json().catch(() => ({}));
            throw new Error(err.detail || `HTTP ${res.status}`);
        }
        return await res.json();
    } catch (e) {
        console.error(`API Error: ${path}`, e);
        throw e;
    }
}

function showToast(message, type = 'info') {
    const container = document.getElementById('toastContainer');
    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    const icons = { success: '✅', error: '❌', info: 'ℹ️' };
    toast.innerHTML = `<span>${icons[type] || 'ℹ️'}</span> ${message}`;
    container.appendChild(toast);
    setTimeout(() => toast.remove(), 4000);
}

function truncate(text, len = 60) {
    if (!text) return '';
    return text.length > len ? text.substring(0, len) + '...' : text;
}

function formatDate(isoStr) {
    if (!isoStr) return '—';
    const d = new Date(isoStr);
    return d.toLocaleDateString('en-US', { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' });
}

function statusBadge(status) {
    const map = {
        posted:    'badge-success',
        draft:     'badge-info',
        scheduled: 'badge-warning',
        failed:    'badge-danger',
    };
    return `<span class="badge ${map[status] || 'badge-info'}">${status}</span>`;
}

function platformBadge(platform) {
    if (!platform) return '';
    return `<span class="platform-tag platform-${platform}">${platform}</span>`;
}


// ═══════════════════════════════════════════
//  Tab Navigation
// ═══════════════════════════════════════════

document.getElementById('mainNav').addEventListener('click', (e) => {
    const tab = e.target.closest('.nav-tab');
    if (!tab) return;

    // Deactivate all
    document.querySelectorAll('.nav-tab').forEach(t => t.classList.remove('active'));
    document.querySelectorAll('.tab-content').forEach(t => t.classList.remove('active'));

    // Activate selected
    tab.classList.add('active');
    const tabId = tab.dataset.tab;
    document.getElementById(`tab-${tabId}`).classList.add('active');

    // Load tab data
    if (tabId === 'dashboard') loadDashboard();
    if (tabId === 'history') loadHistory();
    if (tabId === 'schedules') loadSchedules();
    if (tabId === 'images') loadGallery();
});


// ═══════════════════════════════════════════
//  Dashboard Tab
// ═══════════════════════════════════════════

async function loadDashboard() {
    try {
        const data = await api('/api/analytics/overview');

        document.getElementById('statTotal').textContent = data.total_posts;
        document.getElementById('statPosted').textContent = data.posted;
        document.getElementById('statSchedules').textContent = data.active_schedules;
        document.getElementById('statWeekly').textContent = data.weekly_posts;

        const growth = data.weekly_growth;
        const growthEl = document.getElementById('statWeeklyGrowth');
        if (growth > 0) {
            growthEl.className = 'stat-change positive';
            growthEl.textContent = `↑ ${growth}% vs last week`;
        } else if (growth < 0) {
            growthEl.className = 'stat-change negative';
            growthEl.textContent = `↓ ${Math.abs(growth)}% vs last week`;
        } else {
            growthEl.textContent = 'Same as last week';
        }

        // Top Topics
        const topicsEl = document.getElementById('topTopics');
        if (Object.keys(data.top_topics).length > 0) {
            topicsEl.innerHTML = Object.entries(data.top_topics)
                .map(([topic, count]) =>
                    `<span class="badge badge-purple" style="font-size:0.8rem; padding: 6px 14px; cursor:default;">
                        ${topic} <small style="opacity:0.6">(${count})</small>
                    </span>`
                ).join(' ');
            topicsEl.className = 'gradient-chips';
            topicsEl.style.padding = '0';
        }

        // Load charts
        loadTimelineChart();
        loadPlatformChart(data.platforms);

    } catch (e) {
        console.error('Dashboard load failed:', e);
    }
}

async function loadTimelineChart() {
    try {
        const data = await api('/api/analytics/timeline?days=30');
        const labels = data.timeline.map(t => t.date);
        const values = data.timeline.map(t => t.count);

        const ctx = document.getElementById('timelineChart').getContext('2d');
        if (timelineChart) timelineChart.destroy();

        timelineChart = new Chart(ctx, {
            type: 'line',
            data: {
                labels,
                datasets: [{
                    label: 'Posts',
                    data: values,
                    borderColor: '#8b5cf6',
                    backgroundColor: 'rgba(139, 92, 246, 0.1)',
                    fill: true,
                    tension: 0.4,
                    pointBackgroundColor: '#8b5cf6',
                    pointBorderColor: '#8b5cf6',
                    pointRadius: 4,
                    pointHoverRadius: 6,
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { display: false },
                },
                scales: {
                    x: {
                        grid: { color: 'rgba(255,255,255,0.05)' },
                        ticks: { color: '#5a5a6e', maxTicksLimit: 8 },
                    },
                    y: {
                        grid: { color: 'rgba(255,255,255,0.05)' },
                        ticks: { color: '#5a5a6e', stepSize: 1 },
                        beginAtZero: true,
                    }
                }
            }
        });
    } catch (e) {
        console.error('Timeline chart failed:', e);
    }
}

function loadPlatformChart(platforms) {
    const labels = Object.keys(platforms || {});
    const values = Object.values(platforms || {});
    const colors = ['#e1306c', '#1da1f2', '#e60023', '#8b5cf6'];

    if (labels.length === 0) {
        labels.push('No data');
        values.push(1);
    }

    const ctx = document.getElementById('platformChart').getContext('2d');
    if (platformChart) platformChart.destroy();

    platformChart = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels,
            datasets: [{
                data: values,
                backgroundColor: colors.slice(0, labels.length),
                borderWidth: 0,
                hoverOffset: 8,
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            cutout: '65%',
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: {
                        color: '#8e8ea0',
                        padding: 16,
                        usePointStyle: true,
                        pointStyleWidth: 10,
                    }
                }
            }
        }
    });
}


// ═══════════════════════════════════════════
//  Content Generation Tab
// ═══════════════════════════════════════════

// Load topic suggestions
async function loadTopicSuggestions() {
    try {
        const data = await api('/api/content/topics');
        const container = document.getElementById('topicSuggestions');
        const topics = [...data.suggestions.slice(0, 8)];
        container.innerHTML = topics.map(t =>
            `<button class="btn btn-sm btn-secondary" onclick="document.getElementById('genTopic').value='${t}'"
                     style="font-size:0.75rem; padding:4px 10px;">${t}</button>`
        ).join('');
    } catch (e) {
        console.error('Topic suggestions failed:', e);
    }
}

// Generate content
document.getElementById('generateBtn').addEventListener('click', async () => {
    const topic = document.getElementById('genTopic').value.trim();
    if (!topic) {
        showToast('Please enter a topic', 'error');
        return;
    }

    const btn = document.getElementById('generateBtn');
    btn.disabled = true;
    btn.innerHTML = '<span class="spinner"></span> Generating...';

    try {
        const payload = {
            topic,
            content_type: document.getElementById('genType').value,
            platform: document.getElementById('genPlatform').value,
            tone: document.getElementById('genTone').value || null,
            style: document.getElementById('genStyle').value || null,
            auto_vary: !document.getElementById('genTone').value,
        };

        const data = await api('/api/content/generate', {
            method: 'POST',
            body: JSON.stringify(payload),
        });

        currentPost = data;

        // Update preview
        const preview = document.getElementById('contentPreview');
        preview.className = 'preview-box has-content';
        preview.innerHTML = `
            ${data.content_text}
            <div class="preview-meta">
                ${data.tone} · ${data.style} · ${data.source}
                ${data.is_duplicate ? ' · ⚠️ Similar content exists' : ''}
            </div>
        `;

        // Enable action buttons
        document.getElementById('copyContentBtn').disabled = false;
        document.getElementById('createImageBtn').disabled = false;
        document.getElementById('postNowBtn').disabled = false;
        document.getElementById('regenerateBtn').disabled = false;
        document.getElementById('getHashtagsBtn').disabled = false;

        // Populate image tab text
        document.getElementById('imgText').value = data.content_text;
        // Populate hashtag topic
        document.getElementById('hashTopic').value = topic;

        showToast('Content generated successfully!', 'success');
    } catch (e) {
        showToast(`Generation failed: ${e.message}`, 'error');
    } finally {
        btn.disabled = false;
        btn.innerHTML = '✨ Generate Content';
    }
});

// Get Hashtags (from Generate tab quick actions)
document.getElementById('getHashtagsBtn').addEventListener('click', async () => {
    const topic = document.getElementById('genTopic').value.trim();
    const platform = document.getElementById('genPlatform').value;
    if (!topic) { showToast('Please enter a topic first', 'error'); return; }
    try {
        const data = await api(`/api/hashtags/generate?topic=${encodeURIComponent(topic)}&platform=${platform}`);
        const card = document.getElementById('hashtagResultCard');
        const display = document.getElementById('hashtagDisplay');
        card.style.display = 'block';
        display.innerHTML = data.hashtags.map(h =>
            `<span style="display:inline-block;margin:2px 4px;padding:2px 8px;background:rgba(139,92,246,0.15);border-radius:4px;">${h}</span>`
        ).join('');
        // Store for copy
        card.dataset.raw = data.hashtags.join(' ');
    } catch (e) { showToast(`Hashtags failed: ${e.message}`, 'error'); }
});

// Copy hashtags (Generate tab inline)
document.getElementById('copyHashtagsBtn').addEventListener('click', () => {
    const raw = document.getElementById('hashtagResultCard').dataset.raw || '';
    if (raw) { navigator.clipboard.writeText(raw); showToast('Hashtags copied!', 'success'); }
});

// Copy content
document.getElementById('copyContentBtn').addEventListener('click', () => {
    if (currentPost) {
        navigator.clipboard.writeText(currentPost.content_text);
        showToast('Content copied to clipboard!', 'success');
    }
});

// Create image from generated content
document.getElementById('createImageBtn').addEventListener('click', () => {
    if (currentPost) {
        document.getElementById('imgText').value = currentPost.content_text;
        // Switch to images tab
        document.querySelector('[data-tab="images"]').click();
    }
});

// Post now
document.getElementById('postNowBtn').addEventListener('click', async () => {
    if (!currentPost) return;

    const btn = document.getElementById('postNowBtn');
    btn.disabled = true;
    btn.innerHTML = '<span class="spinner"></span> Posting...';

    try {
        const data = await api('/api/post/now', {
            method: 'POST',
            body: JSON.stringify({
                post_id: currentPost.post_id,
                platform: document.getElementById('genPlatform').value,
                create_image: true,
            }),
        });

        showToast(`${data.message}`, data.success ? 'success' : 'error');
    } catch (e) {
        showToast(`Post failed: ${e.message}`, 'error');
    } finally {
        btn.disabled = false;
        btn.innerHTML = '📤 Post Now';
    }
});

// Regenerate
document.getElementById('regenerateBtn').addEventListener('click', () => {
    document.getElementById('generateBtn').click();
});


// ═══════════════════════════════════════════
//  Image Tab
// ═══════════════════════════════════════════

let selectedGradient = null;

function initGradientSelector() {
    const container = document.getElementById('gradientSelector');
    container.innerHTML = Object.entries(GRADIENTS).map(([name, css]) =>
        `<div class="gradient-chip" data-gradient="${name}"
              style="background: ${css};"
              title="${name}"></div>`
    ).join('');

    container.addEventListener('click', (e) => {
        const chip = e.target.closest('.gradient-chip');
        if (!chip) return;
        container.querySelectorAll('.gradient-chip').forEach(c => c.classList.remove('selected'));
        chip.classList.add('selected');
        selectedGradient = chip.dataset.gradient;
    });
}

document.getElementById('createImgBtn').addEventListener('click', async () => {
    const text = document.getElementById('imgText').value.trim();
    if (!text) {
        showToast('Please enter text for the image', 'error');
        return;
    }

    const btn = document.getElementById('createImgBtn');
    btn.disabled = true;
    btn.innerHTML = '<span class="spinner"></span> Generating...';

    try {
        const payload = {
            text,
            topic: document.getElementById('genTopic').value || 'post',
            gradient: selectedGradient,
            layout: document.getElementById('imgLayout').value,
            brand_text: document.getElementById('imgBrand').value,
            post_id: currentPost?.post_id || null,
        };

        const data = await api('/api/images/create', {
            method: 'POST',
            body: JSON.stringify(payload),
        });

        if (data.success) {
            const preview = document.getElementById('imagePreview');
            const imgUrl = `/api/images/file/${data.filename}`;
            preview.innerHTML = `<img src="${imgUrl}" alt="Generated Post Image" style="width:100%">`;
            showToast('Image created successfully!', 'success');
            loadGallery();
        }
    } catch (e) {
        showToast(`Image creation failed: ${e.message}`, 'error');
    } finally {
        btn.disabled = false;
        btn.innerHTML = '🖼️ Generate Image';
    }
});

async function loadGallery() {
    try {
        const data = await api('/api/images/gallery');
        const gallery = document.getElementById('imageGallery');

        if (data.images.length === 0) {
            gallery.innerHTML = `
                <div class="empty-state">
                    <div class="empty-icon">🖼️</div>
                    <p>No images generated yet</p>
                </div>`;
            return;
        }

        gallery.className = '';
        gallery.style.display = 'grid';
        gallery.style.gridTemplateColumns = 'repeat(auto-fill, minmax(200px, 1fr))';
        gallery.style.gap = '12px';

        gallery.innerHTML = data.images.map(img =>
            `<div style="border-radius: var(--radius-md); overflow: hidden; border: 1px solid var(--border); cursor:pointer;"
                  onclick="document.getElementById('imagePreview').innerHTML='<img src=/api/images/file/${img.filename} style=width:100%>'">
                <img src="/api/images/file/${img.filename}" alt="${img.topic}"
                     style="width:100%; aspect-ratio:1; object-fit:cover;">
                <div style="padding: 8px; font-size: 0.75rem; color: var(--text-secondary);">
                    ${img.topic} · ${formatDate(img.created_at)}
                </div>
            </div>`
        ).join('');
    } catch (e) {
        console.error('Gallery load failed:', e);
    }
}


// ═══════════════════════════════════════════
//  Schedules Tab
// ═══════════════════════════════════════════

document.getElementById('createScheduleBtn').addEventListener('click', async () => {
    const name = document.getElementById('schedName').value.trim();
    const topic = document.getElementById('schedTopic').value.trim();

    if (!name || !topic) {
        showToast('Please fill in name and topic', 'error');
        return;
    }

    const btn = document.getElementById('createScheduleBtn');
    btn.disabled = true;

    try {
        const payload = {
            name,
            topic,
            frequency: document.getElementById('schedFreq').value,
            platforms: document.getElementById('schedPlatforms').value,
            tone: document.getElementById('schedTone').value,
            style: 'quote',
            post_time: document.getElementById('schedTime').value,
        };

        await api('/api/schedules/', {
            method: 'POST',
            body: JSON.stringify(payload),
        });

        showToast('Schedule created!', 'success');
        loadSchedules();

        // Clear form
        document.getElementById('schedName').value = '';
        document.getElementById('schedTopic').value = '';
    } catch (e) {
        showToast(`Failed: ${e.message}`, 'error');
    } finally {
        btn.disabled = false;
    }
});

async function loadSchedules() {
    try {
        const data = await api('/api/schedules/');
        const container = document.getElementById('schedulesList');

        if (data.schedules.length === 0) {
            container.innerHTML = `
                <div class="empty-state">
                    <div class="empty-icon">📅</div>
                    <p>No schedules yet. Create one to automate your posting!</p>
                </div>`;
            return;
        }

        container.innerHTML = data.schedules.map(s => `
            <div class="schedule-item">
                <div class="schedule-info">
                    <div class="schedule-name">${s.name}</div>
                    <div class="schedule-details">
                        <span class="schedule-detail">📝 ${s.topic}</span>
                        <span class="schedule-detail">⏰ ${s.frequency}</span>
                        <span class="schedule-detail">🎨 ${s.tone}</span>
                        <span class="schedule-detail">${s.platforms.map(p => platformBadge(p)).join(' ')}</span>
                    </div>
                    <div class="schedule-details" style="margin-top: 4px;">
                        ${s.is_active
                            ? '<span class="badge badge-success">● Active</span>'
                            : '<span class="badge badge-warning">⏸ Paused</span>'}
                        ${s.last_run ? `<span style="font-size:0.75rem; color:var(--text-muted)">Last: ${formatDate(s.last_run)}</span>` : ''}
                    </div>
                </div>
                <div class="schedule-actions">
                    <button class="btn btn-sm btn-secondary" onclick="triggerSchedule(${s.id})" title="Run now">▶️</button>
                    ${s.is_active
                        ? `<button class="btn btn-sm btn-secondary" onclick="pauseSchedule(${s.id})" title="Pause">⏸</button>`
                        : `<button class="btn btn-sm btn-success" onclick="resumeSchedule(${s.id})" title="Resume">▶</button>`
                    }
                    <button class="btn btn-sm btn-danger" onclick="deleteSchedule(${s.id})" title="Delete">🗑</button>
                </div>
            </div>
        `).join('');
    } catch (e) {
        console.error('Schedules load failed:', e);
    }
}

async function triggerSchedule(id) {
    try {
        await api(`/api/schedules/${id}/trigger`, { method: 'POST' });
        showToast('Schedule triggered! Content is being generated...', 'success');
        setTimeout(() => {
            loadDashboard();
            loadHistory();
            loadGallery();
        }, 2000);
    } catch (e) {
        showToast(`Trigger failed: ${e.message}`, 'error');
    }
}

async function pauseSchedule(id) {
    try {
        await api(`/api/schedules/${id}/pause`, { method: 'POST' });
        showToast('Schedule paused', 'info');
        loadSchedules();
    } catch (e) {
        showToast(`Failed: ${e.message}`, 'error');
    }
}

async function resumeSchedule(id) {
    try {
        await api(`/api/schedules/${id}/resume`, { method: 'POST' });
        showToast('Schedule resumed', 'success');
        loadSchedules();
    } catch (e) {
        showToast(`Failed: ${e.message}`, 'error');
    }
}

async function deleteSchedule(id) {
    if (!confirm('Delete this schedule?')) return;
    try {
        await api(`/api/schedules/${id}`, { method: 'DELETE' });
        showToast('Schedule deleted', 'info');
        loadSchedules();
    } catch (e) {
        showToast(`Failed: ${e.message}`, 'error');
    }
}

document.getElementById('refreshSchedulesBtn').addEventListener('click', loadSchedules);


// ═══════════════════════════════════════════
//  History Tab
// ═══════════════════════════════════════════

async function loadHistory() {
    try {
        const data = await api('/api/content/history?limit=100');
        const tbody = document.getElementById('historyTable');

        if (data.posts.length === 0) {
            tbody.innerHTML = `
                <tr>
                    <td colspan="7" style="text-align:center; color: var(--text-muted); padding: 40px;">
                        No content generated yet. Go to the Generate tab to get started!
                    </td>
                </tr>`;
            return;
        }

        tbody.innerHTML = data.posts.map(p => `
            <tr>
                <td><strong>${p.topic}</strong></td>
                <td title="${p.content_text}">${truncate(p.content_text, 50)}</td>
                <td><span class="badge badge-info">${p.content_type}</span></td>
                <td>${p.tone || '—'}</td>
                <td>${platformBadge(p.platform)}</td>
                <td>${statusBadge(p.status)}</td>
                <td style="white-space:nowrap">${formatDate(p.created_at)}</td>
            </tr>
        `).join('');
    } catch (e) {
        console.error('History load failed:', e);
    }
}

document.getElementById('historyFilter').addEventListener('change', loadHistory);


// ═══════════════════════════════════════════
//  Global Actions
// ═══════════════════════════════════════════

document.getElementById('refreshBtn').addEventListener('click', () => {
    const activeTab = document.querySelector('.nav-tab.active').dataset.tab;
    if (activeTab === 'dashboard') loadDashboard();
    else if (activeTab === 'history') loadHistory();
    else if (activeTab === 'schedules') loadSchedules();
    else if (activeTab === 'images') loadGallery();
    showToast('Refreshed!', 'info');
});

// Seed Data
document.getElementById('seedBtn').addEventListener('click', async () => {
    const btn = document.getElementById('seedBtn');
    btn.disabled = true;
    btn.innerHTML = '<span class="spinner"></span> Seeding...';
    try {
        const data = await api('/api/seed/', { method: 'POST' });
        showToast(`✅ ${data.message}`, 'success');
        loadDashboard();
    } catch (e) {
        showToast(`Seed failed: ${e.message}`, 'error');
    } finally {
        btn.disabled = false;
        btn.innerHTML = '🌱 Seed Data';
    }
});

function closeModal() {
    document.getElementById('scheduleModal').classList.remove('active');
}


// ═══════════════════════════════════════════
//  Bulk Generate Tab
// ═══════════════════════════════════════════

document.getElementById('bulkGenerateBtn').addEventListener('click', async () => {
    const topic = document.getElementById('bulkTopic').value.trim();
    if (!topic) { showToast('Please enter a topic', 'error'); return; }

    const btn = document.getElementById('bulkGenerateBtn');
    const statusEl = document.getElementById('bulkStatus');
    const resultsEl = document.getElementById('bulkResults');
    btn.disabled = true;
    btn.innerHTML = '<span class="spinner"></span> Generating...';
    statusEl.textContent = 'Working...';
    resultsEl.innerHTML = '<div class="empty-state"><div class="spinner" style="margin:0 auto"></div><p style="margin-top:12px">Generating posts...</p></div>';

    try {
        const data = await api('/api/bulk/generate', {
            method: 'POST',
            body: JSON.stringify({
                topic,
                count: parseInt(document.getElementById('bulkCount').value),
                platform: document.getElementById('bulkPlatform').value,
                create_images: document.getElementById('bulkImages').checked,
                vary_tones: true,
                vary_styles: true,
            }),
        });

        statusEl.textContent = `${data.generated} / ${data.requested} generated`;

        resultsEl.innerHTML = data.posts.map((p, i) => `
            <div style="padding:14px;border:1px solid var(--border);border-radius:var(--radius-md);margin-bottom:10px;background:var(--bg-card)">
                <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">
                    <span class="badge badge-purple">${p.tone} · ${p.style}</span>
                    <button class="btn btn-sm btn-secondary" onclick="navigator.clipboard.writeText(this.dataset.text);showToast('Copied!','success')"
                            data-text="${p.content_text.replace(/"/g,'&quot;')}">📋</button>
                </div>
                <div style="font-size:0.875rem;line-height:1.6;color:var(--text-primary)">${p.content_text}</div>
                ${p.image_filename ? `<div style="margin-top:8px"><img src="/api/images/file/${p.image_filename}" style="max-height:80px;border-radius:4px;"></div>` : ''}
            </div>
        `).join('');

        showToast(`Generated ${data.generated} posts!`, 'success');
    } catch (e) {
        resultsEl.innerHTML = `<div class="empty-state"><p style="color:var(--danger)">${e.message}</p></div>`;
        showToast(`Bulk failed: ${e.message}`, 'error');
    } finally {
        btn.disabled = false;
        btn.innerHTML = '⚡ Generate Batch';
    }
});


// ═══════════════════════════════════════════
//  Hashtags Tab
// ═══════════════════════════════════════════

document.getElementById('generateHashtagsBtn').addEventListener('click', async () => {
    const topic = document.getElementById('hashTopic').value.trim();
    if (!topic) { showToast('Please enter a topic', 'error'); return; }

    const btn = document.getElementById('generateHashtagsBtn');
    btn.disabled = true;
    btn.innerHTML = '<span class="spinner"></span> Generating...';

    try {
        const platform = document.getElementById('hashPlatform').value;
        const count = document.getElementById('hashCount').value;
        let url = `/api/hashtags/generate?topic=${encodeURIComponent(topic)}&platform=${platform}`;
        if (count) url += `&count=${count}`;

        const data = await api(url);

        document.getElementById('hashtagOutput').innerHTML = data.hashtags.map(h =>
            `<span style="display:inline-block;margin:3px;padding:4px 10px;background:rgba(139,92,246,0.15);color:var(--accent);border-radius:20px;font-size:0.82rem;cursor:pointer;"
                   onclick="navigator.clipboard.writeText('${h}');showToast('${h} copied!','info')">${h}</span>`
        ).join('');

        const formatted = document.getElementById('hashtagFormatted');
        formatted.textContent = data.hashtags.join(' ');
        formatted.style.display = 'block';

        const copyBtn = document.getElementById('copyAllHashtagsBtn');
        copyBtn.disabled = false;
        copyBtn.dataset.tags = data.hashtags.join(' ');

        showToast(`${data.count} hashtags generated!`, 'success');
    } catch (e) {
        showToast(`Failed: ${e.message}`, 'error');
    } finally {
        btn.disabled = false;
        btn.innerHTML = '#️⃣ Generate Hashtags';
    }
});

document.getElementById('copyAllHashtagsBtn').addEventListener('click', function() {
    navigator.clipboard.writeText(this.dataset.tags || '');
    showToast('All hashtags copied!', 'success');
});


// ═══════════════════════════════════════════
//  Keyboard Shortcuts
// ═══════════════════════════════════════════

document.addEventListener('keydown', (e) => {
    // Ctrl+Enter — generate content
    if (e.ctrlKey && e.key === 'Enter') {
        e.preventDefault();
        const activeTab = document.querySelector('.nav-tab.active').dataset.tab;
        if (activeTab === 'generate') document.getElementById('generateBtn').click();
        if (activeTab === 'bulk') document.getElementById('bulkGenerateBtn').click();
        if (activeTab === 'hashtags') document.getElementById('generateHashtagsBtn').click();
        if (activeTab === 'images') document.getElementById('createImgBtn').click();
    }
    // R — refresh (when not typing)
    if (e.key === 'r' && !e.ctrlKey && !e.metaKey &&
        !['INPUT','TEXTAREA','SELECT'].includes(document.activeElement.tagName)) {
        document.getElementById('refreshBtn').click();
    }
});


// ═══════════════════════════════════════════
//  Initialization
// ═══════════════════════════════════════════

document.addEventListener('DOMContentLoaded', () => {
    loadDashboard();
    loadTopicSuggestions();
    initGradientSelector();
});
