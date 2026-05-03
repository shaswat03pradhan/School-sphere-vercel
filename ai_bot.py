import os
from google import genai
from models import get_db
from werkzeug.security import generate_password_hash

def get_or_create_bot_user():
    db = get_db()
    cursor = db.conn.cursor()
    
    email = "ai@schoolsphere.edu"
    cursor.execute("SELECT id FROM users WHERE email = %s", (email,))
    user = cursor.fetchone()
    
    if user:
        bot_id = user[0]
    else:
        cursor.execute(
            """
            INSERT INTO users (name, email, password_hash, role, avatar_color)
            VALUES (%s, %s, %s, %s, %s)
            RETURNING id
            """,
            ("SchoolSphere AI", email, generate_password_hash("botpassword"), "teacher", "#3B82F6")
        )
        bot_id = cursor.fetchone()[0]
        db.commit()
        
    cursor.close()
    db.close()
    return bot_id

def answer_unanswered_doubts():
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("No GEMINI_API_KEY found, skipping AI bot check.")
        return

    try:
        client = genai.Client(api_key=api_key)
    except Exception as e:
        print(f"Failed to init Gemini client: {e}")
        return

    try:
        bot_id = get_or_create_bot_user()
    except Exception as e:
        print(f"Failed to get/create AI bot user: {e}")
        return
    
    db = get_db()
    cursor = db.conn.cursor()
    
    # Query for doubts older than 1 hour with no answers
    cursor.execute("""
        SELECT d.id, d.title, d.content, d.subject 
        FROM doubts d
        LEFT JOIN doubt_answers da ON d.id = da.doubt_id
        WHERE d.created_at < NOW() - INTERVAL '1 hour'
        AND da.id IS NULL
    """)
    doubts = cursor.fetchall()
    
    for doubt in doubts:
        doubt_id = doubt[0]
        title = doubt[1]
        content = doubt[2]
        subject = doubt[3]
        
        prompt = f"You are a helpful and encouraging school teacher named 'SchoolSphere AI'. A student asked a question in the '{subject}' subject forum.\n\nTitle: {title}\nQuestion: {content}\n\nPlease provide a clear, educational, and helpful answer. Keep it school-friendly, concise, and format it in plain text or simple markdown."
        
        try:
            response = client.models.generate_content(
                model='gemini-2.5-flash',
                contents=prompt,
            )
            answer_text = response.text
            
            # Insert answer
            cursor.execute(
                "INSERT INTO doubt_answers (doubt_id, user_id, content) VALUES (%s, %s, %s)",
                (doubt_id, bot_id, answer_text)
            )
            db.commit()
            print(f"AI bot answered doubt #{doubt_id}")
            
        except Exception as e:
            print(f"Failed to generate answer for doubt #{doubt_id}: {e}")
            db.conn.rollback()
            
    cursor.close()
    db.close()

def start_bot_scheduler():
    from apscheduler.schedulers.background import BackgroundScheduler
    scheduler = BackgroundScheduler()
    # Run every 5 minutes to check for doubts
    scheduler.add_job(answer_unanswered_doubts, 'interval', minutes=5)
    scheduler.start()
    print("AI Bot scheduler started!")
