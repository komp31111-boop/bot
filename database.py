
import sqlite3
from datetime import datetime
from zoneinfo import ZoneInfo

DB_NAME = "eduai.db"

GROUPS = ["24-36 ATT", "24-35 TJA"]

DAYS = {
    0: "Dushanba",
    1: "Seshanba",
    2: "Chorshanba",
    3: "Payshanba",
    4: "Juma",
    5: "Shanba",
    6: "Yakshanba"
}


def get_connection():
    return sqlite3.connect(DB_NAME)


def init_db():
    """Bazadagi jadvallarni yaratadi."""
    with get_connection() as conn:
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                telegram_id INTEGER PRIMARY KEY,
                group_name TEXT NOT NULL
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS timetable (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                group_name TEXT NOT NULL,
                weekday INTEGER NOT NULL,
                lesson_number INTEGER NOT NULL,
                start_time TEXT NOT NULL,
                end_time TEXT NOT NULL,
                subject TEXT NOT NULL,
                teacher TEXT DEFAULT '',
                room TEXT DEFAULT ''
            )
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_timetable_group_day
            ON timetable (group_name, weekday)
        """)

        conn.commit()


def save_user_group(telegram_id, group_name):
    """Talabaning guruhini saqlaydi."""
    if group_name not in GROUPS:
        raise ValueError("Bunday guruh mavjud emas.")

    with get_connection() as conn:
        conn.execute("""
            INSERT INTO users (telegram_id, group_name)
            VALUES (?, ?)
            ON CONFLICT(telegram_id)
            DO UPDATE SET group_name = excluded.group_name
        """, (telegram_id, group_name))

        conn.commit()


def get_user_group(telegram_id):
    """Talabaning guruhini qaytaradi."""
    with get_connection() as conn:
        cursor = conn.execute("""
            SELECT group_name
            FROM users
            WHERE telegram_id = ?
        """, (telegram_id,))

        result = cursor.fetchone()
        return result[0] if result else None


def add_lesson(
    group_name,
    weekday,
    lesson_number,
    start_time,
    end_time,
    subject,
    teacher="",
    room=""
):
    """Bitta darsni jadvalga qo'shadi."""
    if group_name not in GROUPS:
        raise ValueError("Guruh nomi noto'g'ri.")

    if weekday not in DAYS:
        raise ValueError("Hafta kuni 0 dan 6 gacha bo'lishi kerak.")

    with get_connection() as conn:
        conn.execute("""
            INSERT INTO timetable (
                group_name,
                weekday,
                lesson_number,
                start_time,
                end_time,
                subject,
                teacher,
                room
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            group_name,
            weekday,
            lesson_number,
            start_time,
            end_time,
            subject,
            teacher,
            room
        ))

        conn.commit()


def get_today_schedule(group_name):
    """Guruhning bugungi darslarini qaytaradi."""
    today = datetime.now(
        ZoneInfo("Asia/Tashkent")
    ).weekday()

    return get_schedule_by_day(group_name, today)


def get_schedule_by_day(group_name, weekday):
    """Tanlangan kun uchun darslarni qaytaradi."""
    with get_connection() as conn:
        cursor = conn.execute("""
            SELECT
                lesson_number,
                start_time,
                end_time,
                subject,
                teacher,
                room
            FROM timetable
            WHERE group_name = ? AND weekday = ?
            ORDER BY lesson_number
        """, (group_name, weekday))

        return cursor.fetchall()


def get_week_schedule(group_name):
    """Guruhning haftalik jadvalini qaytaradi."""
    with get_connection() as conn:
        cursor = conn.execute("""
            SELECT
                weekday,
                lesson_number,
                start_time,
                end_time,
                subject,
                teacher,
                room
            FROM timetable
            WHERE group_name = ?
            ORDER BY weekday, lesson_number
        """, (group_name,))

        return cursor.fetchall()


def format_schedule(lessons):
    """Darslarni matn ko'rinishida chiqaradi."""
    if not lessons:
        return "Bugun darslar mavjud emas."

    result = []

    for lesson in lessons:
        number, start, end, subject, teacher, room = lesson

        line = (
            f"{number}-para | {start}-{end}\n"
            f"Fan: {subject}"
        )

        if teacher:
            line += f"\nO'qituvchi: {teacher}"

        if room:
            line += f"\nXona: {room}"

        result.append(line)

    return "\n\n".join(result)


if __name__ == "__main__":
    init_db()
    print("EduAI bazasi muvaffaqiyatli yaratildi!")
    print("Guruhlar:", ", ".join(GROUPS))
