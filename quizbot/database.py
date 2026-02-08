import aiosqlite
import json
from datetime import date

DB_PATH = "quizbot.db"  # yoki sizning DB manzilingiz
db = None


# --- DB INIT ---
async def init_db():
    global db
    db = await aiosqlite.connect(DB_PATH)

    # scores jadvali
    await db.execute("""
    CREATE TABLE IF NOT EXISTS scores (
        user_id INTEGER,
        name TEXT,
        points INTEGER,
        date TEXT
    )
    """)

    # words jadvali
    await db.execute("""
    CREATE TABLE IF NOT EXISTS words (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        word TEXT,
        translation TEXT
    )
    """)

    # questions jadvali
    await db.execute("""
    CREATE TABLE IF NOT EXISTS questions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        question TEXT,
        answer TEXT,
        options TEXT
    )
    """)

    await db.commit()


# --- WORDS ---
async def import_words(words_list=None):
    """words_list = [('hello','salom'), ('world','dunyo')]"""
    if words_list is None:
        words_list = []  # Agar siz CSV yoki JSONdan import qilmoqchi bo'lsangiz shu yerda
    for w, t in words_list:
        await db.execute(
            "INSERT INTO words (word, translation) VALUES (?, ?)",
            (w, t)
        )
    await db.commit()


async def get_random_words(n=10):
    cursor = await db.execute(
        "SELECT word, translation FROM words ORDER BY RANDOM() LIMIT ?",
        (n,)
    )
    return await cursor.fetchall()


# --- QUESTIONS ---
async def import_questions(questions_list=None):
    """
    questions_list = [
        ('Savol matni', 'javob', ['option1', 'option2', 'javob', 'option4']),
    ]
    """
    if questions_list is None:
        questions_list = []
    for q, ans, opts in questions_list:
        opts_json = json.dumps(opts)
        await db.execute(
            "INSERT INTO questions (question, answer, options) VALUES (?, ?, ?)",
            (q, ans, opts_json)
        )
    await db.commit()


async def get_random_questions(n=5):
    cursor = await db.execute(
        "SELECT question, answer, options FROM questions ORDER BY RANDOM() LIMIT ?",
        (n,)
    )
    return await cursor.fetchall()


# --- SCORES ---
async def add_point(user_id, name):
    today = date.today().isoformat()
    await db.execute(
        "INSERT INTO scores (user_id, name, points, date) VALUES (?, ?, 1, ?)",
        (user_id, name, today)
    )
    await db.commit()


async def get_scores(period="daily"):
    today = date.today().isoformat()
    cursor = await db.execute(
        "SELECT user_id, name, points FROM scores WHERE date=?",
        (today,)
    )
    rows = await cursor.fetchall()
    scores = {str(row[0]): {"name": row[1], "points": row[2]} for row in rows}
    return scores
