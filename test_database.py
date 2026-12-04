
from database import *

init_db()

# 24-36 ATT guruhiga talaba biriktirish
save_user_group(123456789, "24-36 ATT")

# Talabaning guruhini tekshirish
group = get_user_group(123456789)

print("Talaba guruhi:", group)

# Ikkala guruhni tekshirish
print("Birinchi guruh:", GROUPS[0])
print("Ikkinchi guruh:", GROUPS[1])

# Jadval hozircha bo'sh
lessons = get_week_schedule("24-36 ATT")
print("Darslar soni:", len(lessons))