// ═══════════════════════════════
// SchoolSphere - Frontend JavaScript
// ═══════════════════════════════

// Global error handler for debugging
window.onerror = function(msg, url, lineNo, columnNo, error) {
    const errorMsg = `Error: ${msg}\nLine: ${lineNo}`;
    console.error(errorMsg, error);
    if (typeof showToast === 'function') {
        showToast('JS Error: ' + msg, 'error');
    }
    return false;
};

// Helper: Make API calls
async function api(url, method = 'GET', body = null) {
    console.log(`[API CALL] ${method} ${url}`, body);
    try {
        const options = {
            method,
            headers: { 'Content-Type': 'application/json' },
        };
        if (body) options.body = JSON.stringify(body);

        const res = await fetch(url, options);
        console.log(`[API Response Status] ${res.status}`);
        
        // Handle non-JSON or error responses
        if (!res.ok) {
            let errorMsg = `HTTP ${res.status}`;
            try {
                const errorData = await res.json();
                errorMsg = errorData.error || errorMsg;
            } catch (e) {
                // If it's not JSON, try text
                const text = await res.text().catch(() => '');
                if (text && text.length < 100) errorMsg = text;
            }
            throw new Error(errorMsg);
        }

        const data = await res.json();
        console.log(`[API Response Data]`, data);
        return data;
    } catch (err) {
        console.error(`[API FAIL] ${url}:`, err);
        return { success: false, error: err.message };
    }
}

// Helper: Show toast notification
function showToast(message, type = 'success') {
    const toast = document.createElement('div');
    toast.className = `toast fixed top-4 right-4 z-[100] px-6 py-3 rounded-lg border-2 border-[#1E293B] font-bold text-sm
        ${type === 'error' ? 'bg-[#f74b6d] text-[#1E293B]' : 'bg-[#34D399] text-[#1E293B]'}`;
    toast.style.boxShadow = '4px 4px 0px 0px #1E293B';
    toast.textContent = message;
    document.body.appendChild(toast);
    setTimeout(() => {
        toast.style.opacity = '0';
        toast.style.transform = 'translateY(-20px)';
        toast.style.transition = 'all 0.5s ease';
        setTimeout(() => toast.remove(), 500);
    }, 4000); // 4 seconds
}

// ─── Post Functions ───

async function createPost(clubId = null) {
    const textarea = document.getElementById('post-content');
    const imageInput = document.getElementById('post-image');
    const content = textarea ? textarea.value.trim() : '';
    const file = imageInput ? imageInput.files[0] : null;

    if (!content && !file) {
        showToast('Please write something or add an image first!', 'error');
        return;
    }

    const formData = new FormData();
    formData.append('content', content);
    if (clubId) formData.append('club_id', clubId);
    if (file) formData.append('image', file);

    try {
        const res = await fetch('/api/posts', {
            method: 'POST',
            body: formData
        });

        const result = await res.json();
        if (result.success) {
            showToast(result.message);
            setTimeout(() => location.reload(), 500);
        } else {
            showToast(result.error, 'error');
        }
    } catch (err) {
        showToast('Network error while posting', 'error');
    }
}

async function deletePost(postId) {
    if (!confirm('Are you sure you want to delete this post?')) return;
    const result = await api(`/api/posts/${postId}`, 'DELETE');
    if (result.success) {
        const postEl = document.getElementById(`post-${postId}`);
        if (postEl) {
            postEl.style.opacity = '0';
            setTimeout(() => postEl.remove(), 300);
        }
        showToast('Post deleted.');
    } else {
        showToast(result.error, 'error');
    }
}

// ─── Comment Functions ───

async function addComment(postId) {
    const input = document.getElementById(`comment-input-${postId}`);
    const content = input ? input.value.trim() : '';
    if (!content) return;
    const result = await api(`/api/posts/${postId}/comments`, 'POST', { content });
    if (result.success) {
        input.value = '';
        showToast('Comment added!');
        setTimeout(() => location.reload(), 500);
    } else {
        showToast(result.error, 'error');
    }
}

async function deleteComment(commentId, postId) {
    if (!confirm('Delete this comment?')) return;
    const result = await api(`/api/comments/${commentId}`, 'DELETE');
    if (result.success) {
        showToast('Comment deleted.');
        setTimeout(() => location.reload(), 500);
    } else {
        showToast(result.error, 'error');
    }
}

function toggleComments(postId) {
    const el = document.getElementById(`comments-${postId}`);
    if (el) el.classList.toggle('hidden');
}

// ─── Like Functions ───

async function toggleLike(postId) {
    const result = await api(`/api/posts/${postId}/like`, 'POST');
    if (result.success) {
        const countEl = document.getElementById(`like-count-${postId}`);
        if (countEl) countEl.textContent = result.count;
        const btn = document.getElementById(`like-btn-${postId}`);
        if (btn) {
            const icon = btn.querySelector('.material-symbols-outlined');
            if (icon) {
                icon.style.fontVariationSettings = result.liked ? "'FILL' 1" : "'FILL' 0";
                icon.style.color = result.liked ? '#F472B6' : '';
            }
        }
    }
}

// ─── Club Functions ───

async function joinClub(clubId) {
    const result = await api(`/api/clubs/${clubId}/join`, 'POST');
    if (result.success) {
        showToast(result.message);
        setTimeout(() => location.reload(), 500);
    } else {
        showToast(result.error, 'error');
    }
}

async function leaveClub(clubId) {
    if (!confirm('Are you sure you want to leave this club?')) return;
    const result = await api(`/api/clubs/${clubId}/leave`, 'POST');
    if (result.success) {
        showToast('You left the club.');
        setTimeout(() => location.reload(), 500);
    } else {
        showToast(result.error, 'error');
    }
}

// ─── Event Functions ───

async function executeCreateEvent() {
    console.log('[CREATE EVENT] Function triggered');
    const button = document.activeElement;
    if (button && button.innerText.includes('Create')) {
        button.disabled = true;
        button.innerText = 'Creating...';
    }

    try {
        const titleEl = document.getElementById('event-title');
        const dateEl = document.getElementById('event-date');
        const timeEl = document.getElementById('event-time');
        const locationEl = document.getElementById('event-location');
        const descriptionEl = document.getElementById('event-description');
        const categoryEl = document.getElementById('event-category');

        if (!titleEl || !dateEl) {
            console.error('[CREATE EVENT] Missing required elements!');
            showToast('Frontend Error: Form fields not found', 'error');
            return;
        }

        const title = titleEl.value.trim();
        const date = dateEl.value;
        const time = timeEl ? timeEl.value : '';
        const eventLocation = locationEl ? locationEl.value.trim() : '';
        const description = descriptionEl ? descriptionEl.value.trim() : '';
        const category = categoryEl ? categoryEl.value : 'general';

        if (!title || !date) {
            showToast('Please fill in Title and Date!', 'error');
            if (button) {
                button.disabled = false;
                button.innerText = 'Create Event';
            }
            return;
        }

        const result = await api('/api/events', 'POST', {
            title, event_date: date, event_time: time, location: eventLocation, description, category
        });

        if (result.success) {
            showToast(result.message || 'Event created successfully!');
            setTimeout(() => window.location.reload(), 1000);
        } else {
            showToast(result.error || 'Failed to create event', 'error');
            if (button) {
                button.disabled = false;
                button.innerText = 'Create Event';
            }
        }
    } catch (err) {
        console.error('[CREATE EVENT] exception:', err);
        showToast('System Error: ' + err.message, 'error');
        if (button) {
            button.disabled = false;
            button.innerText = 'Create Event';
        }
    }
}
window.executeCreateEvent = executeCreateEvent;

async function deleteEvent(eventId) {
    if (!confirm('Delete this event?')) return;
    const result = await api(`/api/events/${eventId}`, 'DELETE');
    if (result.success) {
        showToast('Event deleted.');
        setTimeout(() => location.reload(), 500);
    } else {
        showToast(result.error, 'error');
    }
}
window.deleteEvent = deleteEvent;

// ─── Profile Functions ───

function selectAvatarColor(color) {
    const elId = document.getElementById('edit-avatar-color');
    if (elId) elId.value = color;
    document.querySelectorAll('#avatar-color-picker .color-option').forEach(el => {
        if (el.dataset.color === color) {
            el.classList.add('ring-4', 'ring-offset-2', 'ring-[#1E293B]');
        } else {
            el.classList.remove('ring-4', 'ring-offset-2', 'ring-[#1E293B]');
        }
    });
}
window.selectAvatarColor = selectAvatarColor;

async function saveProfile() {
    const nameEl = document.getElementById('edit-name');
    const colorEl = document.getElementById('edit-avatar-color');
    const name = nameEl ? nameEl.value.trim() : '';
    const avatar_color = colorEl ? colorEl.value : '';

    if (!name) {
        showToast('Name cannot be empty', 'error');
        return;
    }

    const result = await api('/api/profile', 'PUT', { name, avatar_color });
    if (result.success) {
        showToast(result.message);
        setTimeout(() => location.reload(), 500);
    } else {
        showToast(result.error, 'error');
    }
}
window.saveProfile = saveProfile;
