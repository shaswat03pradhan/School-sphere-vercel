# 🌐 SchoolSphere

### *Your School's Digital Pulse*

SchoolSphere is a vibrant, **Neo-Brutalist** social and management platform designed specifically for students and teachers to connect, organize clubs, and stay updated with campus events. This project prioritizes a bold aesthetic, real-time safety through advanced moderation, and seamless event management.

---

## 🚀 Features

- **Dynamic Feed**: Share thoughts, images, and updates with the school community.
- **Advanced Moderation**: A server-side security layer with 250+ categorized banned words and regex-based harassment detection to keep the environment student-friendly.
- **Events Calendar**: A centralized hub for school events with category-based filtering (Academics, Clubs, Social, General).
- **Club Management**: Join and participate in specialized school clubs with dedicated feeds.
- **Neo-Brutalist Design**: High-contrast, bold typography, and distinctive shadow offsets that make the UI pop.
- **Role-Based Access**: Specialized permissions for Students and Teachers.

---

## 🛠️ Tech Stack

- **Backend**: Python / [Flask](https://flask.palletsprojects.com/)
- **Frontend**: [Tailwind CSS](https://tailwindcss.com/) (using custom Neo-Brutalist tokens) & Vanilla JavaScript
- **Database**: SQLite
- **Templating**: Jinja2

---

## 📦 Installation & Setup

1. **Clone the repository:**
   ```bash
   git clone https://github.com/shaswat03pradhan/School-sphere.git
   cd School-sphere
   ```

2. **Create a virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install flask
   ```

4. **Run the application:**
   ```bash
   python app.py
   ```
   Open `http://127.0.0.1:5000` in your browser.

---

## 🛡️ Moderation System

SchoolSphere features a custom `moderation.py` engine that scans all posts and comments before they reach the database. It blocks:
- Profanity & Toxic language
- Harassment & Bullying patterns
- Topics unsuitable for a school environment (Hate speech, Violence, etc.)

---

## 🎨 Design Philosophy

Inspired by the **Neo-Brutalist** movement, the platform uses:
- **Bold 2px Borders** on interactive elements.
- **Hard Shadows** (`8x8px` offset) for a physical depth effect.
- **Vibrant Color Palettes** (e.g., `#8B5CF6` Purple, `#F472B6` Pink) set against a "paper" textured background.

---

## 📄 License

This project was built for the SchoolSphere Hackathon. All rights reserved.
