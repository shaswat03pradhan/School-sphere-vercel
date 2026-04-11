// ═══════════════════════════════
// SchoolSphere - Frontend JavaScript
// ═══════════════════════════════

// Helper: Make API calls
async function api(url, method = 'GET', body = null) {
    const options = {
        method,
        headers: { 'Content-Type': 'application/json' },
    };
    if (body) options.body = JSON.stringify(body);

    const res = await fetch(url, options);
    return res.json();
}

// Helper: Show toast notification
function showToast(message, type = 'success') {
    const toast = document.createElement('div');
    toast.className = `toast fixed top-4 right-4 z-[100] px-6 py-3 rounded-lg border-2 border-[#1E293B] font-bold text-sm
        ${type === 'error' ? 'bg-[#f74b6d] text-[#1E293B]' : 'bg-[#34D399] text-[#1E293B]'}`;
    toast.style.boxShadow = '2px 2px 0px 0px #1E293B';
    toast.textContent = message;
    document.body.appendChild(toast);
    setTimeout(() => toast.remove(), 3000);
}

// ─── Post Functions ───

async function createPost(clubId = null) {
    const textarea = document.getElementById('post-content');
    const imageInput = document.getElementById('post-image');
    const content = textarea ? textarea.value.trim() : '';
    const file = imageInput ? imageInput.files[0] : null;
    const warning = document.getElementById('mod-warning');

    if (!content && !file) {
        showToast('Please write something or add an image first!', 'error');
        return;
    }

    const formData = new FormData();
    formData.append('content', content);
    if (clubId) formData.append('club_id', clubId);
    if (file) formData.append('image', file);

    const res = await fetch('/api/posts', {
        method: 'POST',
        body: formData
    });

    const result = await res.json();

    if (result.success) {
        showToast(result.message);
        if (textarea) textarea.value = '';
        if (imageInput) imageInput.value = '';
        if (warning) warning.classList.add('hidden');
        setTimeout(() => location.reload(), 500);
    } else {
        if (warning) {
            warning.textContent = result.error;
            warning.classList.remove('hidden');
        }
        showToast(result.error, 'error');
    }
}

async function deletePost(postId) {
    if (!confirm('Are you sure you want to delete this post?')) return;

    const result = await api(`/api/posts/${postId}`, 'DELETE');
    if (result.success) {
        const postEl = document.getElementById(`post-${postId}`);
        if (postEl) {
            postEl.style.transition = 'all 0.3s ease';
            postEl.style.opacity = '0';
            postEl.style.transform = 'translateX(-20px)';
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
    const content = input.value.trim();

    if (!content) return;

    const result = await api(`/api/posts/${postId}/comments`, 'POST', { content });

    if (result.success) {
        input.value = '';
        const comment = result.comment;
        const commentsDiv = document.getElementById(`comments-${postId}`);
        if (commentsDiv) {
            const inputDiv = commentsDiv.querySelector('.relative.mt-3');
            const commentHtml = `
                <div class="flex gap-3" id="comment-${comment.id}">
                    <div class="w-8 h-8 rounded-full border-2 border-[#1E293B] flex items-center justify-center font-bold text-xs text-white shrink-0" style="background: ${comment.avatar_color}">
                        ${comment.author_name[0]}
                    </div>
                    <div class="bg-surface-container-low p-3 rounded-lg flex-1">
                        <div class="flex items-center gap-2 mb-1">
                            <p class="text-xs font-bold">${comment.author_name}</p>
                            <span class="text-[10px] font-bold uppercase ${comment.author_role === 'teacher' ? 'text-[#34D399]' : 'text-[#8B5CF6]'}">${comment.author_role}</span>
                        </div>
                        <p class="text-sm">${comment.content}</p>
                    </div>
                </div>
            `;
            if (inputDiv) {
                inputDiv.insertAdjacentHTML('beforebegin', commentHtml);
            } else {
                commentsDiv.insertAdjacentHTML('beforeend', commentHtml);
            }
        }
        const countEl = document.getElementById(`comment-count-${postId}`);
        if (countEl) countEl.textContent = parseInt(countEl.textContent) + 1;
    } else {
        showToast(result.error, 'error');
    }
}

async function deleteComment(commentId, postId) {
    if (!confirm('Delete this comment?')) return;

    const result = await api(`/api/comments/${commentId}`, 'DELETE');
    if (result.success) {
        const el = document.getElementById(`comment-${commentId}`);
        if (el) {
            el.style.transition = 'all 0.2s ease';
            el.style.opacity = '0';
            setTimeout(() => el.remove(), 200);
        }
        const countEl = document.getElementById(`comment-count-${postId}`);
        if (countEl) countEl.textContent = Math.max(0, parseInt(countEl.textContent) - 1);
        showToast('Comment deleted.');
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
            if (result.liked) {
                icon.style.fontVariationSettings = "'FILL' 1";
                icon.style.color = '#F472B6';
            } else {
                icon.style.fontVariationSettings = "'FILL' 0";
                icon.style.color = '';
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

async function createEvent() {
    const title = document.getElementById('event-title').value.trim();
    const date = document.getElementById('event-date').value;
    const time = document.getElementById('event-time').value;
    const eventLocation = document.getElementById('event-location').value.trim();
    const description = document.getElementById('event-description').value.trim();
    const categoryEl = document.getElementById('event-category');
    const category = categoryEl ? categoryEl.value : 'general';

    if (!title || !date) {
        showToast('Title and date are required!', 'error');
        return;
    }

    const result = await api('/api/events', 'POST', {
        title, event_date: date, event_time: time, location: eventLocation, description, category
    });

    if (result.success) {
        showToast(result.message);
        setTimeout(() => window.location.reload(), 500);
    } else {
        showToast(result.error, 'error');
    }
}

async function deleteEvent(eventId) {
    if (!confirm('Delete this event?')) return;

    const result = await api(`/api/events/${eventId}`, 'DELETE');
    if (result.success) {
        const el = document.getElementById(`event-${eventId}`);
        if (el) {
            el.style.transition = 'all 0.3s ease';
            el.style.opacity = '0';
            setTimeout(() => el.remove(), 300);
        }
        showToast('Event deleted.');
    } else {
        showToast(result.error, 'error');
    }
}

// ─── Profile Functions ───

function selectAvatarColor(color) {
    document.getElementById('edit-avatar-color').value = color;
    document.querySelectorAll('#avatar-color-picker .color-option').forEach(el => {
        if (el.dataset.color === color) {
            el.classList.add('ring-4', 'ring-offset-2', 'ring-[#1E293B]');
        } else {
            el.classList.remove('ring-4', 'ring-offset-2', 'ring-[#1E293B]');
        }
    });
}

async function saveProfile() {
    const name = document.getElementById('edit-name').value.trim();
    const avatar_color = document.getElementById('edit-avatar-color').value;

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
