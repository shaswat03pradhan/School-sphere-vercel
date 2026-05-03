from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from models import get_db, init_db
from moderation import check_content
from functools import wraps
import random
import os
from ai_bot import start_bot_scheduler

app = Flask(__name__)
app.secret_key = 'schoolsphere-hackathon-secret-2024'

# Ensure database is initialized even when running via gunicorn
init_db()

if not app.debug or os.environ.get('WERKZEUG_RUN_MAIN') == 'true':
    start_bot_scheduler()

UPLOAD_FOLDER = '/tmp/uploads'
try:
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
except OSError:
    pass
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024 # 16MB max size

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

AVATAR_COLORS = ['#8B5CF6', '#F472B6', '#34D399', '#FBBF24', '#EF4444', '#3B82F6', '#EC4899']

# ─── Auth Decorator ───
def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in first.', 'error')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated

def teacher_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session or session.get('role') != 'teacher':
            return jsonify({"error": "Teacher access required"}), 403
        return f(*args, **kwargs)
    return decorated

# ─── Context Processor ───
@app.context_processor
def inject_user():
    if 'user_id' in session:
        return {
            'current_user': {
                'id': session['user_id'],
                'name': session['name'],
                'role': session['role'],
                'avatar_color': session.get('avatar_color', '#8B5CF6')
            }
        }
    return {'current_user': None}


# ═══════════════════════════════
# AUTH ROUTES
# ═══════════════════════════════

@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return render_template('landing.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')

        db = get_db()
        user = db.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        db.close()

        if user and check_password_hash(user['password_hash'], password):
            session['user_id'] = user['id']
            session['name'] = user['name']
            session['role'] = user['role']
            session['avatar_color'] = user['avatar_color']
            flash(f'Welcome back, {user["name"]}! 🎉', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid email or password.', 'error')

    return render_template('login.html')


@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        role = request.form.get('role', 'student')

        if not name or not email or not password:
            flash('All fields are required.', 'error')
            return render_template('signup.html')

        if role not in ('student', 'teacher'):
            role = 'student'

        db = get_db()
        existing = db.execute("SELECT id FROM users WHERE email = ?", (email,)).fetchone()
        if existing:
            db.close()
            flash('An account with this email already exists.', 'error')
            return render_template('signup.html')

        avatar_color = random.choice(AVATAR_COLORS)
        password_hash = generate_password_hash(password)

        db.execute(
            "INSERT INTO users (name, email, password_hash, role, avatar_color) VALUES (?, ?, ?, ?, ?)",
            (name, email, password_hash, role, avatar_color)
        )
        db.commit()

        user = db.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        db.close()

        session['user_id'] = user['id']
        session['name'] = user['name']
        session['role'] = user['role']
        session['avatar_color'] = user['avatar_color']

        flash(f'Welcome to SchoolSphere, {name}! 🚀', 'success')
        return redirect(url_for('dashboard'))

    return render_template('signup.html')


@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out successfully.', 'success')
    return redirect(url_for('login'))


# ═══════════════════════════════
# PAGE ROUTES
# ═══════════════════════════════

@app.route('/dashboard')
@login_required
def dashboard():
    db = get_db()
    # Get recent posts
    posts = db.execute('''
        SELECT p.*, u.name as author_name, u.role as author_role, u.avatar_color,
               (SELECT COUNT(*) FROM likes WHERE post_id = p.id) as like_count,
               (SELECT COUNT(*) FROM comments WHERE post_id = p.id) as comment_count,
               (SELECT COUNT(*) FROM likes WHERE post_id = p.id AND user_id = ?) as user_liked
        FROM posts p JOIN users u ON p.user_id = u.id
        WHERE p.club_id IS NULL
        ORDER BY p.created_at DESC LIMIT 5
    ''', (session['user_id'],)).fetchall()

    # Get clubs the user is in
    my_clubs = db.execute('''
        SELECT c.*, cm.role as member_role,
               (SELECT COUNT(*) FROM club_members WHERE club_id = c.id) as member_count
        FROM clubs c JOIN club_members cm ON c.id = cm.club_id
        WHERE cm.user_id = ?
    ''', (session['user_id'],)).fetchall()

    # Get upcoming events
    events = db.execute('''
        SELECT e.*, u.name as creator_name
        FROM events e JOIN users u ON e.created_by = u.id
        ORDER BY e.event_date ASC LIMIT 5
    ''').fetchall()

    db.close()
    return render_template('dashboard.html', posts=posts, my_clubs=my_clubs, events=events)


@app.route('/feed')
@login_required
def feed():
    db = get_db()
    posts = db.execute('''
        SELECT p.*, u.name as author_name, u.role as author_role, u.avatar_color,
               (SELECT COUNT(*) FROM likes WHERE post_id = p.id) as like_count,
               (SELECT COUNT(*) FROM comments WHERE post_id = p.id) as comment_count,
               (SELECT COUNT(*) FROM likes WHERE post_id = p.id AND user_id = ?) as user_liked
        FROM posts p JOIN users u ON p.user_id = u.id
        WHERE p.club_id IS NULL
        ORDER BY p.created_at DESC
    ''', (session['user_id'],)).fetchall()

    # Load comments for each post
    posts_with_comments = []
    for post in posts:
        comments = db.execute('''
            SELECT c.*, u.name as author_name, u.role as author_role, u.avatar_color
            FROM comments c JOIN users u ON c.user_id = u.id
            WHERE c.post_id = ?
            ORDER BY c.created_at ASC
        ''', (post['id'],)).fetchall()
        posts_with_comments.append({'post': post, 'comments': comments})

    # Trending topics
    trending = db.execute('''
        SELECT p.content, COUNT(l.id) as likes
        FROM posts p LEFT JOIN likes l ON p.id = l.post_id
        WHERE p.club_id IS NULL
        GROUP BY p.id
        ORDER BY likes DESC LIMIT 5
    ''').fetchall()

    # Popular clubs
    popular_clubs = db.execute('''
        SELECT c.*, (SELECT COUNT(*) FROM club_members WHERE club_id = c.id) as member_count
        FROM clubs c ORDER BY member_count DESC LIMIT 5
    ''').fetchall()

    db.close()
    return render_template('feed.html', posts=posts_with_comments, trending=trending, popular_clubs=popular_clubs)


@app.route('/clubs')
@login_required
def clubs():
    db = get_db()
    all_clubs = db.execute('''
        SELECT c.*,
               (SELECT COUNT(*) FROM club_members WHERE club_id = c.id) as member_count,
               (SELECT COUNT(*) FROM club_members WHERE club_id = c.id AND user_id = ?) as is_member
        FROM clubs c ORDER BY c.created_at DESC
    ''', (session['user_id'],)).fetchall()
    db.close()
    return render_template('clubs.html', clubs=all_clubs)


@app.route('/clubs/<int:club_id>')
@login_required
def club_detail(club_id):
    db = get_db()
    club = db.execute("SELECT * FROM clubs WHERE id = ?", (club_id,)).fetchone()
    if not club:
        flash('Club not found.', 'error')
        return redirect(url_for('clubs'))

    members = db.execute('''
        SELECT u.*, cm.role as member_role FROM users u
        JOIN club_members cm ON u.id = cm.user_id
        WHERE cm.club_id = ?
    ''', (club_id,)).fetchall()

    is_member = db.execute(
        "SELECT * FROM club_members WHERE club_id = ? AND user_id = ?",
        (club_id, session['user_id'])
    ).fetchone()

    posts = db.execute('''
        SELECT p.*, u.name as author_name, u.role as author_role, u.avatar_color,
               (SELECT COUNT(*) FROM likes WHERE post_id = p.id) as like_count,
               (SELECT COUNT(*) FROM comments WHERE post_id = p.id) as comment_count,
               (SELECT COUNT(*) FROM likes WHERE post_id = p.id AND user_id = ?) as user_liked
        FROM posts p JOIN users u ON p.user_id = u.id
        WHERE p.club_id = ?
        ORDER BY p.created_at DESC
    ''', (session['user_id'], club_id)).fetchall()

    posts_with_comments = []
    for post in posts:
        comments = db.execute('''
            SELECT c.*, u.name as author_name, u.role as author_role, u.avatar_color
            FROM comments c JOIN users u ON c.user_id = u.id
            WHERE c.post_id = ?
            ORDER BY c.created_at ASC
        ''', (post['id'],)).fetchall()
        posts_with_comments.append({'post': post, 'comments': comments})

    member_count = len(members)
    db.close()
    return render_template('club_detail.html', club=club, members=members,
                           is_member=is_member, posts=posts_with_comments,
                           member_count=member_count)


@app.route('/calendar')
@login_required
def calendar():
    db = get_db()
    events = db.execute('''
        SELECT e.*, u.name as creator_name
        FROM events e JOIN users u ON e.created_by = u.id
        ORDER BY e.event_date ASC
    ''').fetchall()
    db.close()
    
    # Convert Row objects to dicts so they can be JSON serialized in the template
    events_list = [dict(event) for event in events]
    return render_template('calendar.html', events=events_list)


@app.route('/profile')
@login_required
def profile_self():
    return redirect(url_for('profile', user_id=session['user_id']))


@app.route('/profile/<int:user_id>')
@login_required
def profile(user_id):
    db = get_db()
    user = db.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    if not user:
        db.close()
        flash('User not found.', 'error')
        return redirect(url_for('dashboard'))

    # Get user posts
    posts = db.execute('''
        SELECT p.*, u.name as author_name, u.role as author_role, u.avatar_color,
               (SELECT COUNT(*) FROM likes WHERE post_id = p.id) as like_count,
               (SELECT COUNT(*) FROM comments WHERE post_id = p.id) as comment_count,
               (SELECT COUNT(*) FROM likes WHERE post_id = p.id AND user_id = ?) as user_liked
        FROM posts p JOIN users u ON p.user_id = u.id
        WHERE p.user_id = ?
        ORDER BY p.created_at DESC
    ''', (session['user_id'], user_id)).fetchall()
    
    posts_with_comments = []
    for post in posts:
        comments = db.execute('''
            SELECT c.*, u.name as author_name, u.role as author_role, u.avatar_color
            FROM comments c JOIN users u ON c.user_id = u.id
            WHERE c.post_id = ?
            ORDER BY c.created_at ASC
        ''', (post['id'],)).fetchall()
        posts_with_comments.append({'post': post, 'comments': comments})

    # Get user clubs
    clubs = db.execute('''
        SELECT c.*, cm.role as member_role,
               (SELECT COUNT(*) FROM club_members WHERE club_id = c.id) as member_count
        FROM clubs c JOIN club_members cm ON c.id = cm.club_id
        WHERE cm.user_id = ?
    ''', (user_id,)).fetchall()

    post_count = len(posts)
    club_count = len(clubs)
    
    # Recent activity
    activities = db.execute('''
        SELECT 'post' as type, id, content, created_at, club_id FROM posts WHERE user_id = ?
        UNION ALL
        SELECT 'comment' as type, id, content, created_at, NULL as club_id FROM comments WHERE user_id = ?
        ORDER BY created_at DESC LIMIT 5
    ''', (user_id, user_id)).fetchall()

    # Fake stats and badges generated based on id
    user_data = dict(user)
    if user['role'] == 'student':
        user_data['gpa'] = f"3.{user_id % 9 + 1}"
        user_data['points'] = 1000 + (user_id * 73 % 500)
        user_data['attendance'] = 90 + (user_id * 17 % 10)
    else:
        user_data['tenure'] = f"{user_id % 15 + 1} Years"
        user_data['points'] = 5000 + (user_id * 193 % 2000)

    # Badges pool
    all_badges = [
        {"icon": "workspace_premium", "name": "Top Coder", "color": "#FBBF24", "bg": "bg-[#FBBF24] rounded-full"},
        {"icon": "speed", "name": "Sprint King", "color": "#34D399", "bg": "bg-[#34D399]"},
        {"icon": "menu_book", "name": "Book Worm", "color": "#8B5CF6", "bg": "bg-[#8B5CF6] rotate-45"},
        {"icon": "groups", "name": "Social Star", "color": "#F472B6", "bg": "bg-[#F472B6] rounded-full"},
        {"icon": "emoji_events", "name": "Champion", "color": "#3B82F6", "bg": "bg-white rounded-xl"}
    ]
    # Assign some random badges based on user_id
    user_data['badges'] = [all_badges[i % 5] for i in range(user_id, user_id + (3 if user['role'] == 'student' else 2))]
    
    db.close()
    return render_template('profile.html', profile_user=user_data, posts=posts_with_comments, clubs=clubs, activities=activities, post_count=post_count, club_count=club_count)


# ═══════════════════════════════
# API ROUTES
# ═══════════════════════════════

@app.route('/api/posts', methods=['POST'])
@login_required
def create_post():
    if request.content_type and request.content_type.startswith('multipart/form-data'):
        content = request.form.get('content', '').strip()
        club_id = request.form.get('club_id')
        if club_id == 'null' or club_id == '':
            club_id = None
        
        image_url = None
        if 'image' in request.files:
            file = request.files['image']
            if file and file.filename != '' and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                # Ensure unique filename
                import uuid
                filename = f"{uuid.uuid4().hex}_{filename}"
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                image_url = url_for('static', filename=f'uploads/{filename}')
    else:
        data = request.get_json()
        content = data.get('content', '').strip()
        club_id = data.get('club_id')
        image_url = None

    if not content and not image_url:
        return jsonify({"error": "Post content or image is required"}), 400

    if content:
        # Moderate content
        mod_result = check_content(content)
        if mod_result.get('action') == 'BLOCK':
            score = mod_result.get('score', 0.0)
            reason = mod_result.get('reason', 'Safety violation')
            return jsonify({"error": f"Content blocked by moderation. Reason: {reason} (Score: {score:.2f})", "flagged": True}), 400

    db = get_db()
    db.execute(
        "INSERT INTO posts (user_id, content, club_id, image_url) VALUES (?, ?, ?, ?)",
        (session['user_id'], content, club_id, image_url)
    )
    db.commit()
    db.close()
    return jsonify({"success": True, "message": "Post created! 🎉"})


@app.route('/api/posts/<int:post_id>', methods=['DELETE'])
@login_required
def delete_post(post_id):
    db = get_db()
    post = db.execute("SELECT * FROM posts WHERE id = ?", (post_id,)).fetchone()
    if not post:
        db.close()
        return jsonify({"error": "Post not found"}), 404

    # Author or teacher can delete
    if post['user_id'] != session['user_id'] and session.get('role') != 'teacher':
        db.close()
        return jsonify({"error": "Permission denied"}), 403

    db.execute("DELETE FROM posts WHERE id = ?", (post_id,))
    db.commit()
    db.close()
    return jsonify({"success": True})


@app.route('/api/posts/<int:post_id>/comments', methods=['POST'])
@login_required
def create_comment(post_id):
    data = request.get_json()
    content = data.get('content', '').strip()

    if not content:
        return jsonify({"error": "Comment is required"}), 400

    # Moderate content
    mod_result = check_content(content)
    if mod_result.get('action') == 'BLOCK':
        score = mod_result.get('score', 0.0)
        reason = mod_result.get('reason', 'Safety violation')
        return jsonify({"error": f"Content blocked by moderation. Reason: {reason} (Score: {score:.2f})", "flagged": True}), 400

    db = get_db()
    db.execute(
        "INSERT INTO comments (post_id, user_id, content) VALUES (?, ?, ?)",
        (post_id, session['user_id'], content)
    )
    db.commit()

    # Get the comment back with author info
    comment = db.execute('''
        SELECT c.*, u.name as author_name, u.role as author_role, u.avatar_color
        FROM comments c JOIN users u ON c.user_id = u.id
        WHERE c.post_id = ? ORDER BY c.id DESC LIMIT 1
    ''', (post_id,)).fetchone()
    db.close()

    return jsonify({
        "success": True,
        "comment": {
            "id": comment['id'],
            "content": comment['content'],
            "author_name": comment['author_name'],
            "author_role": comment['author_role'],
            "avatar_color": comment['avatar_color'],
            "is_flagged": comment['is_flagged'],
            "created_at": comment['created_at']
        }
    })


@app.route('/api/comments/<int:comment_id>', methods=['DELETE'])
@login_required
def delete_comment(comment_id):
    db = get_db()
    comment = db.execute("SELECT * FROM comments WHERE id = ?", (comment_id,)).fetchone()
    if not comment:
        db.close()
        return jsonify({"error": "Comment not found"}), 404

    # Author or teacher can delete
    if comment['user_id'] != session['user_id'] and session.get('role') != 'teacher':
        db.close()
        return jsonify({"error": "Permission denied"}), 403

    db.execute("DELETE FROM comments WHERE id = ?", (comment_id,))
    db.commit()
    db.close()
    return jsonify({"success": True})


@app.route('/api/posts/<int:post_id>/like', methods=['POST'])
@login_required
def toggle_like(post_id):
    db = get_db()
    existing = db.execute(
        "SELECT * FROM likes WHERE post_id = ? AND user_id = ?",
        (post_id, session['user_id'])
    ).fetchone()

    if existing:
        db.execute("DELETE FROM likes WHERE post_id = ? AND user_id = ?",
                   (post_id, session['user_id']))
        liked = False
    else:
        db.execute("INSERT INTO likes (post_id, user_id) VALUES (?, ?)",
                   (post_id, session['user_id']))
        liked = True

    db.commit()
    count = db.execute("SELECT COUNT(*) FROM likes WHERE post_id = ?", (post_id,)).fetchone()[0]
    db.close()
    return jsonify({"success": True, "liked": liked, "count": count})


@app.route('/api/clubs/<int:club_id>/join', methods=['POST'])
@login_required
def join_club(club_id):
    db = get_db()
    try:
        db.execute(
            "INSERT INTO club_members (club_id, user_id) VALUES (?, ?)",
            (club_id, session['user_id'])
        )
        db.commit()
    except Exception:
        db.close()
        return jsonify({"error": "Already a member"}), 400
    db.close()
    return jsonify({"success": True, "message": "Joined the club! 🎉"})


@app.route('/api/clubs/<int:club_id>/leave', methods=['POST'])
@login_required
def leave_club(club_id):
    db = get_db()
    db.execute(
        "DELETE FROM club_members WHERE club_id = ? AND user_id = ?",
        (club_id, session['user_id'])
    )
    db.commit()
    db.close()
    return jsonify({"success": True})


@app.route('/api/profile', methods=['PUT'])
@login_required
def update_profile():
    data = request.get_json()
    name = data.get('name', '').strip()
    avatar_color = data.get('avatar_color', '').strip()

    if not name or not avatar_color:
        return jsonify({"error": "Name and Avatar Color are required"}), 400

    db = get_db()
    db.execute(
        "UPDATE users SET name = ?, avatar_color = ? WHERE id = ?",
        (name, avatar_color, session['user_id'])
    )
    db.commit()
    db.close()

    session['name'] = name
    session['avatar_color'] = avatar_color

    return jsonify({"success": True, "message": "Profile updated! ✨"})


@app.route('/api/events', methods=['POST'])
@login_required
def create_event():
    if session.get('role') != 'teacher':
        return jsonify({"error": "Only teachers can create events"}), 403

    data = request.get_json()
    title = data.get('title', '').strip()
    description = data.get('description', '').strip()
    event_date = data.get('event_date', '').strip()
    event_time = data.get('event_time', '').strip()
    location = data.get('location', '').strip()
    category = data.get('category', 'general').strip()

    if not title or not event_date:
        return jsonify({"error": "Title and date are required"}), 400

    if category not in ['academic', 'club', 'social', 'general']:
        category = 'general'

    db = get_db()
    db.execute(
        "INSERT INTO events (title, description, event_date, event_time, location, category, created_by) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (title, description, event_date, event_time, location, category, session['user_id'])
    )
    db.commit()
    db.close()
    return jsonify({"success": True, "message": "Event created! 📅"})


@app.route('/api/events/<int:event_id>', methods=['DELETE'])
@login_required
def delete_event(event_id):
    if session.get('role') != 'teacher':
        return jsonify({"error": "Only teachers can delete events"}), 403

    db = get_db()
    db.execute("DELETE FROM events WHERE id = ?", (event_id,))
    db.commit()
    db.close()
    return jsonify({"success": True})


@app.route('/api/moderate', methods=['POST'])
def moderate_content():
    """Endpoint to check content moderation before posting."""
    data = request.get_json()
    content = data.get('content', '')
    result = check_content(content)
    # Adapt to expected frontend format
    safe = result.get('action') == 'ALLOW'
    reason = result.get('reason') if not safe else None
    if not safe and reason:
        reason = f"{reason} (Score: {result.get('score', 0.0):.2f})"
    return jsonify({"safe": safe, "reason": reason, "score": result.get('score', 0.0)})


# ═══════════════════════════════
# DOUBTS ROUTES
# ═══════════════════════════════

@app.route('/doubts')
@login_required
def doubts():
    subject_filter = request.args.get('subject', 'all')
    db = get_db()

    if subject_filter in ('maths', 'chemistry', 'physics', 'english'):
        doubts_list = db.execute('''
            SELECT d.*, u.name as author_name, u.role as author_role, u.avatar_color,
                   (SELECT COUNT(*) FROM doubt_answers WHERE doubt_id = d.id) as answer_count
            FROM doubts d JOIN users u ON d.user_id = u.id
            WHERE d.subject = ?
            ORDER BY d.is_resolved ASC, d.created_at DESC
        ''', (subject_filter,)).fetchall()
    else:
        doubts_list = db.execute('''
            SELECT d.*, u.name as author_name, u.role as author_role, u.avatar_color,
                   (SELECT COUNT(*) FROM doubt_answers WHERE doubt_id = d.id) as answer_count
            FROM doubts d JOIN users u ON d.user_id = u.id
            ORDER BY d.is_resolved ASC, d.created_at DESC
        ''').fetchall()

    # Load answers for each doubt
    doubts_with_answers = []
    for doubt in doubts_list:
        answers = db.execute('''
            SELECT da.*, u.name as author_name, u.role as author_role, u.avatar_color
            FROM doubt_answers da JOIN users u ON da.user_id = u.id
            WHERE da.doubt_id = ?
            ORDER BY da.is_best_answer DESC, da.created_at ASC
        ''', (doubt['id'],)).fetchall()
        doubts_with_answers.append({'doubt': dict(doubt), 'answers': [dict(a) for a in answers]})

    db.close()
    return render_template('doubts.html',
                           doubts=doubts_with_answers,
                           active_subject=subject_filter)


@app.route('/api/doubts', methods=['POST'])
@login_required
def create_doubt():
    data = request.get_json()
    title = data.get('title', '').strip()
    content = data.get('content', '').strip()
    subject = data.get('subject', '').strip().lower()

    if not title or not content or not subject:
        return jsonify({'error': 'Title, content, and subject are required'}), 400

    if subject not in ('maths', 'chemistry', 'physics', 'english'):
        return jsonify({'error': 'Invalid subject'}), 400

    mod_result = check_content(content)
    if mod_result.get('action') == 'BLOCK':
        score = mod_result.get('score', 0.0)
        reason = mod_result.get('reason', 'Safety violation')
        return jsonify({'error': f"Content blocked by moderation. Reason: {reason} (Score: {score:.2f})", 'flagged': True}), 400

    db = get_db()
    db.execute(
        'INSERT INTO doubts (user_id, subject, title, content) VALUES (?, ?, ?, ?)',
        (session['user_id'], subject, title, content)
    )
    db.commit()
    db.close()
    return jsonify({'success': True, 'message': 'Doubt posted! 🤔'})


@app.route('/api/doubts/<int:doubt_id>/answers', methods=['POST'])
@login_required
def answer_doubt(doubt_id):
    data = request.get_json()
    content = data.get('content', '').strip()

    if not content:
        return jsonify({'error': 'Answer content is required'}), 400

    mod_result = check_content(content)
    if mod_result.get('action') == 'BLOCK':
        score = mod_result.get('score', 0.0)
        reason = mod_result.get('reason', 'Safety violation')
        return jsonify({'error': f"Content blocked by moderation. Reason: {reason} (Score: {score:.2f})", 'flagged': True}), 400

    db = get_db()
    doubt = db.execute('SELECT * FROM doubts WHERE id = ?', (doubt_id,)).fetchone()
    if not doubt:
        db.close()
        return jsonify({'error': 'Doubt not found'}), 404

    db.execute(
        'INSERT INTO doubt_answers (doubt_id, user_id, content) VALUES (?, ?, ?)',
        (doubt_id, session['user_id'], content)
    )
    db.commit()

    answer = db.execute('''
        SELECT da.*, u.name as author_name, u.role as author_role, u.avatar_color
        FROM doubt_answers da JOIN users u ON da.user_id = u.id
        WHERE da.doubt_id = ? ORDER BY da.id DESC LIMIT 1
    ''', (doubt_id,)).fetchone()
    db.close()

    return jsonify({
        'success': True,
        'answer': {
            'id': answer['id'],
            'content': answer['content'],
            'author_name': answer['author_name'],
            'author_role': answer['author_role'],
            'avatar_color': answer['avatar_color'],
            'is_best_answer': answer['is_best_answer'],
            'created_at': answer['created_at']
        }
    })


@app.route('/api/doubts/<int:doubt_id>/resolve', methods=['POST'])
@login_required
def resolve_doubt(doubt_id):
    db = get_db()
    doubt = db.execute('SELECT * FROM doubts WHERE id = ?', (doubt_id,)).fetchone()
    if not doubt:
        db.close()
        return jsonify({'error': 'Doubt not found'}), 404

    # Only original author or a teacher can resolve
    if doubt['user_id'] != session['user_id'] and session.get('role') != 'teacher':
        db.close()
        return jsonify({'error': 'Permission denied'}), 403

    new_state = 0 if doubt['is_resolved'] else 1
    db.execute('UPDATE doubts SET is_resolved = ? WHERE id = ?', (new_state, doubt_id))
    db.commit()
    db.close()
    return jsonify({'success': True, 'is_resolved': bool(new_state)})


@app.route('/api/doubts/<int:doubt_id>', methods=['DELETE'])
@login_required
def delete_doubt(doubt_id):
    db = get_db()
    doubt = db.execute('SELECT * FROM doubts WHERE id = ?', (doubt_id,)).fetchone()
    if not doubt:
        db.close()
        return jsonify({'error': 'Doubt not found'}), 404

    if doubt['user_id'] != session['user_id'] and session.get('role') != 'teacher':
        db.close()
        return jsonify({'error': 'Permission denied'}), 403

    db.execute('DELETE FROM doubts WHERE id = ?', (doubt_id,))
    db.commit()
    db.close()
    return jsonify({'success': True})


if __name__ == '__main__':
    app.run(debug=True, port=5000)
