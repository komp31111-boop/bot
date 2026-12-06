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
    6: "Yakshanba",
}

LESSON_TIMES = {
    1: ("08:00", "09:20"),
    2: ("09:30", "10:50"),
    3: ("11:00", "12:20"),
    4: ("13:00", "14:20"),
    5: ("14:30", "15:50"),
    6: ("16:00", "17:20"),
    7: ("17:30", "18:50"),
    8: ("19:00", "20:20"),
}

SCHEDULES = {
    "24-36 ATT": [
        # Dushanba (0)
        (0, 3, "Tanlov fan: Intellektual axborot tizimlari (m)", "TO'RAQULOV Z.S", "A.N-32, 2/302(30)M/A/L"),
        (0, 4, "Boshqarish nazariyasi (m)", "USMANOV KOMIL", "A.N-32, 2/303(24)A/L"),
        (0, 5, "Boshqarish nazariyasi (a)", "USMANOV KOMIL", "A.N-32, 2/302(30)M/A/L"),
        (0, 6, "Veb tizimlari (m)", "To'yqulov Nusrat", "A.N-32, 2/303(24)A/L"),

        # Seshanba (1)
        (1, 4, "Axborot tizimini ishlab chiqish metodologiyalari (m)", "To'yqulov Nusrat", "A.N-32, 2/301(30)M/A/L"),
        (1, 5, "Veb tizimlari (a)", "To'yqulov Nusrat", "A.N-32, 3/2 K/X(24) (B)"),
        (1, 6, "Bulutli texnologiyalar (a)", "To'yqulov Nusrat", "A.N-32, 3/2 K/X(24) (B)"),

        # Chorshanba (2)
        (2, 1, "Tanlov fan: 1. Tarmoq muhandisligi (m), 2. Aloqalash muhandisligi (a), 3. Aloqa muhandisligi (m)", "SULTONOV JAVOHIR", "M.U, 116 (48)M/A"),
        (2, 2, "Tanlov fan: 1. Tarmoq muhandisligi (m), 2. Aloqalash muhandisligi (a), 3. Aloqa muhandisligi (m)", "SULTONOV JAVOHIR", "M.U, 309 (20)A/L"),

        # Payshanba (3)
        (3, 4, "Bulutli texnologiyalar (m)", "To'yqulov Nusrat", "A.N-32, 3/2 K/X(24) (B)"),
        (3, 5, "Veb tizimlari (a)", "To'yqulov Nusrat", "A.N-32, 2/301(30)M/A/L"),
        (3, 6, "Axborot tizimini ishlab chiqish metodologiyalari (a)", "To'yqulov Nusrat", "A.N-32, 3/2 K/X(24) (A)"),

        # Juma (4)
        (4, 4, "Tanlov fan: Intellektual axborot tizimlari (a)", "TO'RAQULOV Z.S", "A.N-32, 2/302(30)M/A/L"),
        (4, 5, "Bulutli texnologiyalar (a)", "To'yqulov Nusrat", "A.N-32, 2/302(30)M/A/L"),
        (4, 6, "Axborot tizimini ishlab chiqish metodologiyalari (a)", "To'yqulov Nusrat", "A.N-32, 2/302(30)M/A/L"),
    ],
    "24-35 TJA": [
        # Dushanba (0)
        (0, 1, "Tanlov fan: 1. Sun'iy intellekt asoslari (m), 2. Intellektual axborot tizimlari (m)", "USMANOV KOMIL", "A.N-32, 2/303(24)A/L"),
        (0, 2, "Tanlov fan: 1. Sun'iy intellekt asoslari (a), 2. Intellektual axborot tizimlari (a)", "USMANOV KOMIL", "A.N-32, 2/302(30)M/A/L"),
        (0, 3, "Tanlov fan: 1. Sun'iy intellekt asoslari (a), 2. Intellektual axborot tizimlari (a) [1-guruh]", "USMANOV KOMIL", "A.N-32, 2/303(24)A/L"),

        # Seshanba (1)
        (1, 2, "Tanlov fan: 1. Jarayonlarni real vaqtda nazorat qilish (m), 2. Raqamli boshqarish tizimlari (m)", "KARABAYEV DILSHOD", "A.N-32, 1/006(20)A/L"),
        (1, 3, "Tanlov fan: 1. Jarayonlarni real vaqtda nazorat qilish (a), 2. Raqamli boshqarish tizimlari (a) [1-guruh]", "KARABAYEV DILSHOD", "A.N-32, 1/006(20)A/L"),
        (1, 3, "Tanlov fan: 1. Jarayonlarni real vaqtda nazorat qilish (a), 2. Raqamli boshqarish tizimlari (a) [2-guruh]", "KARABAYEV DILSHOD", "A.N-32, 1/006(20)A/L"),
        (1, 4, "Tanlov fan: 1. Avtomatlashtirish tizimlarining sxemotexnikasi (a), 2. Avtomatlashtirishning mikroprotsessorli vositalari (a) [2-guruh]", "Mamadov Hasan", "A.N-32, 2/301(30)M/A/L"),

        # Chorshanba (2)
        (2, 1, "Tanlov fan: 1. Tarmoq muhandisligi (m), 2. Aloqalash muhandisligi (a), 3. Aloqa muhandisligi (m)", "SULTONOV JAVOHIR", "M.U, 116 (48)M/A"),
        (2, 2, "Tanlov fan: 1. Tarmoq muhandisligi (m), 2. Aloqalash muhandisligi (a), 3. Aloqa muhandisligi (m)", "SULTONOV JAVOHIR", "M.U, 309 (20)A/L"),

        # Payshanba (3)
        (3, 1, "Avtomatik boshqarish nazariyasi 2 (m)", "USMANOV KOMIL", "A.N-32, 2/303(24)A/L"),
        (3, 2, "Avtomatik boshqarish nazariyasi 2 (a) [1-guruh]", "USMANOV KOMIL", "A.N-32, 2/301(30)M/A/L"),
        (3, 2, "Avtomatik boshqarish nazariyasi 2 (a) [2-guruh]", "USMANOV KOMIL", "A.N-32, 2/301(30)M/A/L"),
        (3, 3, "Tanlov fan: 1. Kimyoviy texnologiyaning jarayonlari va qurilmalari 2 (m), 2. Sanoatda dinamik tizimlarni modellashtirish (m)", "XOLMATOV XURSHIDJON", "A.N-32, B/202(30)L/B"),
        (3, 4, "Tanlov fan: 1. Kimyoviy texnologiyaning jarayonlari va qurilmalari 2 (a), 2. Sanoatda dinamik tizimlarni modellashtirish (a) [1-guruh]", "XOLMATOV XURSHIDJON", "A.N-32, B/202(30)L/B"),
        (3, 4, "Tanlov fan: 1. Kimyoviy texnologiyaning jarayonlari va qurilmalari 2 (a), 2. Sanoatda dinamik tizimlarni modellashtirish (a) [2-guruh]", "XOLMATOV XURSHIDJON", "A.N-32, B/202(30)L/B"),

        # Juma (4)
        (4, 4, "Tanlov fan: 1. Avtomatlashtirish tizimlarining sxemotexnikasi (m), 2. Avtomatlashtirishning mikroprotsessorli vositalari (m)", "RAXMATULLAYEV BAXTIYORXO'JA", "A.N-32, 3/2 K/X(24) (A)"),
        (4, 5, "Tanlov fan: 1. Avtomatlashtirish tizimlarining sxemotexnikasi (a), 2. Avtomatlashtirishning mikroprotsessorli vositalari (a) [1-guruh]", "Mamadov Hasan", "A.N-32, 2/301(30)M/A/L"),
        (4, 7, "Soha iqtisodiyoti va menejmenti (m)", "ESHQUVATOV AZIZJON", ""),
        (4, 8, "Soha iqtisodiyoti va menejmenti (a)", "ESHQUVATOV AZIZJON", ""),
    ],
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


def seed_group_schedule(group_name, reset_existing=False):
    """Tanlangan guruh darslarini bazaga yuklaydi."""
    if group_name not in SCHEDULES:
        raise ValueError(f"{group_name} uchun jadval topilmadi.")

    with get_connection() as conn:
        cursor = conn.cursor()

        if reset_existing:
            cursor.execute("DELETE FROM timetable WHERE group_name = ?", (group_name,))
        else:
            cursor.execute(
                "SELECT COUNT(*) FROM timetable WHERE group_name = ?",
                (group_name,)
            )
            if cursor.fetchone()[0] > 0:
                return 0

        added_count = 0
        for weekday, lesson_number, subject, teacher, room in SCHEDULES[group_name]:
            start_time, end_time = LESSON_TIMES[lesson_number]
            cursor.execute("""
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
                room,
            ))
            added_count += 1

        conn.commit()
        return added_count


def seed_all_schedules(reset_existing=False):
    """Barcha guruhlar jadvallarini bazaga yuklaydi."""
    stats = {}
    for group_name in SCHEDULES:
        stats[group_name] = seed_group_schedule(group_name, reset_existing=reset_existing)
    return stats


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
    inserted_stats = seed_all_schedules()
    print("EduAI bazasi muvaffaqiyatli yaratildi!")
    print("Guruhlar:", ", ".join(GROUPS))
    for group, count in inserted_stats.items():
        print(f"{group} uchun qo'shilgan darslar soni: {count}")