import os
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

from database import (
    init_db,
    GROUPS,
    save_user_group,
    get_user_group
)

# ВСТАВЬ СЮДА СВОЙ ТОКЕН ОТ BOTFATHER
load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")

if not BOT_TOKEN:
    raise RuntimeError("BOT_TOKEN topilmadi! .env faylini tekshiring.")

logging.basicConfig(level=logging.INFO)

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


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

    await message.answer(
        f"Guruh: {group}\n"
        "Hozircha dars jadvali bazaga kiritilmagan."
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

    await message.answer(
        f"Guruh: {group}\n"
        "Haftalik jadval hozircha kiritilmagan."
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


# Boshqa xabarlar
@dp.message()
async def other_messages(message: Message):

    await message.answer(
        "Iltimos, menyudagi tugmalardan birini tanlang.",
        reply_markup=main_keyboard()
    )


# Botni ishga tushirish
async def main():

    init_db()

    print("EduAI bot ishga tushdi!")

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
