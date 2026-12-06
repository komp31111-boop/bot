import os
import re
import asyncio
import logging
from dotenv import load_dotenv
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import (
    Message,
    ReplyKeyboardMarkup,
    KeyboardButton
)
from sklearn.pipeline import make_pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

from database import (
    init_db,
    seed_all_schedules,
    GROUPS,
    DAYS,
    save_user_group,
    get_user_group,
    get_today_schedule,
    get_week_schedule,
    format_schedule
)

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")

if not BOT_TOKEN:
    raise RuntimeError("BOT_TOKEN topilmadi! .env faylini tekshiring.")

logging.basicConfig(level=logging.INFO)

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


# NLP savol-javob toifalari (tugmalar bilan birga matnli murojaatlarga ham javob berish uchun)
NLP_TOIFALAR = {
    "jadval": {
        "tavsiya": (
            "Dars jadvali va vaqtlari bo'yicha: guruhingizni tanlang va "
            "«Bugungi darslarim» yoki «Haftalik jadval» tugmasini bosing."
        ),
        "misollar": [
            "bugun nechta para dars bor",
            "dars qachon boshlanadi",
            "haftalik dars jadvalini kormoqchiman",
            "qaysi xonada dars boladi",
            "bugungi darslarimni korsat",
            "ikkinchi para vaqti necha",
        ],
    },
    "guruh": {
        "tavsiya": (
            "Guruhni o'zgartirish uchun «Guruhni almashtirish» tugmasini bosing "
            "va o'zingizga mos guruhni tanlang."
        ),
        "misollar": [
            "guruhimni almashtirmoqchiman",
            "boshqa guruhni tanlash kerak",
            "guruh notogri tanlangan",
            "guruhni qanday ozgartiraman",
            "yangi guruh qoshildimi",
            "guruhni saqlay olmayapman",
        ],
    },
    "yordam": {
        "tavsiya": (
            "Kerakli menyu tugmasini tanlang yoki savolingizni aniqroq yozib qoldiring. "
            "Imtihonlar, eslatmalar va AI yordamchi bo'limlari ham menyuda mavjud."
        ),
        "misollar": [
            "ai yordamchi qanday ishlaydi",
            "imtihonlar qachon boladi",
            "eslatmalar bolimi bormi",
            "nazorat ishi haqida malumot kerak",
            "botga qanday murojaat qilaman",
            "savolimga javob topa olmadim",
        ],
    },
}


def _normallash(matn: str) -> str:
    matn = re.sub(r"[`ʻʼ‘’]", "'", (matn or "").lower().strip())
    return re.sub(r"\s+", " ", matn)


def _klassifikator_yarat():
    namunalar = [(m, t) for t, d in NLP_TOIFALAR.items() for m in d["misollar"]]
    matnlar = [m for m, _ in namunalar]
    toifalar = [t for _, t in namunalar]
    model = make_pipeline(
        TfidfVectorizer(preprocessor=_normallash, analyzer="char_wb", ngram_range=(2, 4)),
        LogisticRegression(max_iter=1000, class_weight="balanced"),
    )
    model.fit(matnlar, toifalar)
    return model


_klassifikator = _klassifikator_yarat()


def nlp_javob_ber(matn: str, chegara: float = 0.43, farq_min: float = 0.06) -> str:
    toza = _normallash(matn)
    if not toza:
        return "Iltimos, savolingizni matn ko'rinishida yozing yoki menyudagi tugmalardan foydalaning."

    eht = _klassifikator.predict_proba([toza])[0]
    tartib = eht.argsort()[::-1]
    kod = str(_klassifikator.classes_[tartib[0]])
    eng = float(eht[tartib[0]])
    farq = float(eht[tartib[0]] - eht[tartib[1]])

    if eng < chegara or farq < farq_min:
        return (
            "Savolingiz bo'yicha aniq toifa topilmadi. "
            "Iltimos, savolni aniqroq yozing yoki menyudagi tugmalardan foydalaning."
        )

    return NLP_TOIFALAR[kod]["tavsiya"]


# Guruh tanlash tugmalari
def group_keyboard():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=GROUPS[0])],
            [KeyboardButton(text=GROUPS[1])]
        ],
        resize_keyboard=True
    )


# Asosiy menyu
def main_keyboard():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Bugungi darslarim")],
            [KeyboardButton(text="Haftalik jadval")],
            [KeyboardButton(text="AI yordamchi")],
            [KeyboardButton(text="Imtihonlar va nazorat ishlari")],
            [KeyboardButton(text="Eslatmalar")],
            [KeyboardButton(text="Guruhni almashtirish")]
        ],
        resize_keyboard=True
    )


def format_week_schedule(lessons):
    """Haftalik darslarni kunlar bo'yicha tartiblab chiqaradi."""
    if not lessons:
        return "Haftalik jadval hozircha kiritilmagan."

    grouped_by_day = {}
    for weekday, number, start, end, subject, teacher, room in lessons:
        grouped_by_day.setdefault(weekday, []).append(
            (number, start, end, subject, teacher, room)
        )

    blocks = []
    for weekday in sorted(grouped_by_day):
        day_name = DAYS.get(weekday, f"{weekday}-kun")
        day_text = format_schedule(grouped_by_day[weekday])
        blocks.append(f"📅 {day_name}\n{day_text}")

    return "\n\n━━━━━━━━━━━━━━\n\n".join(blocks)


# Botni ishga tushirish
@dp.message(CommandStart())
async def start(message: Message):
    telegram_id = message.from_user.id
    group = get_user_group(telegram_id)

    if group:
        await message.answer(
            f"Assalomu alaykum!\n"
            f"Sizning guruhingiz: {group}\n\n"
            f"EduAI yordamga tayyor!",
            reply_markup=main_keyboard()
        )
    else:
        await message.answer(
            "Assalomu alaykum! EduAI botiga xush kelibsiz.\n\n"
            "Iltimos, guruhingizni tanlang:",
            reply_markup=group_keyboard()
        )


# Guruhni tanlash va bazaga saqlash
@dp.message(F.text.in_(GROUPS))
async def select_group(message: Message):
    telegram_id = message.from_user.id
    group = message.text

    save_user_group(telegram_id, group)

    await message.answer(
        f"Guruhingiz muvaffaqiyatli saqlandi: {group}\n\n"
        "Endi EduAI xizmatlaridan foydalanishingiz mumkin!",
        reply_markup=main_keyboard()
    )


# Guruhni almashtirish
@dp.message(F.text == "Guruhni almashtirish")
async def change_group(message: Message):
    await message.answer(
        "Yangi guruhingizni tanlang:",
        reply_markup=group_keyboard()
    )


# Bugungi darslar
@dp.message(F.text == "Bugungi darslarim")
async def today_schedule(message: Message):
    group = get_user_group(message.from_user.id)

    if not group:
        await message.answer(
            "Avval guruhingizni tanlang.",
            reply_markup=group_keyboard()
        )
        return

    lessons = get_today_schedule(group)
    schedule_text = format_schedule(lessons)

    await message.answer(
        f"Guruh: {group}\n\n{schedule_text}"
    )


# Haftalik jadval
@dp.message(F.text == "Haftalik jadval")
async def week_schedule(message: Message):
    group = get_user_group(message.from_user.id)

    if not group:
        await message.answer(
            "Avval guruhingizni tanlang.",
            reply_markup=group_keyboard()
        )
        return

    lessons = get_week_schedule(group)
    schedule_text = format_week_schedule(lessons)

    await message.answer(
        f"Guruh: {group}\n\n{schedule_text}"
    )


# AI yordamchi
@dp.message(F.text == "AI yordamchi")
async def ai_assistant(message: Message):
    await message.answer(
        "AI yordamchi hozircha ishlab chiqilmoqda."
    )


# Imtihonlar va nazorat ishlari
@dp.message(F.text == "Imtihonlar va nazorat ishlari")
async def exams(message: Message):
    await message.answer(
        "Imtihonlar va nazorat ishlari bo'limi hozircha tayyorlanmoqda."
    )


# Eslatmalar
@dp.message(F.text == "Eslatmalar")
async def reminders(message: Message):
    await message.answer(
        "Eslatmalar bo'limi hozircha ishlab chiqilmoqda."
    )


# Boshqa xabarlar (NLP klassifikator orqali javob qaytarish)
@dp.message()
async def other_messages(message: Message):
    javob = nlp_javob_ber(message.text or "")
    await message.answer(
        javob,
        reply_markup=main_keyboard()
    )


# Botni ishga tushirish
async def main():
    init_db()
    seed_all_schedules()

    print("EduAI bot ishga tushdi!")

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())