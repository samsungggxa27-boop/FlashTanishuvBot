import asyncio
import logging
import os
import time
from aiogram import Bot, Dispatcher, F, types
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardMarkup,
    ReplyKeyboardRemove,
)
from aiohttp import web

TOKEN = os.getenv("BOT_TOKEN", "9141454652:AAG6o3xgj278WGzLDATcoYkYT452aOmraiw")

REQUIRED_CHATS = ["@gaplawam1za", "@vewnc"]
CHAT_BOY = "@gaplawam1za"
CHAT_GIRL = "@vewnc"

logging.basicConfig(level=logging.INFO)
bot = Bot(token=TOKEN)
dp = Dispatcher(storage=MemoryStorage())

users_db = {}
waiting_queue = []
active_chats = {}


class Registration(StatesGroup):
    gender = State()
    age = State()


def get_user(user_id):
    if user_id not in users_db:
        users_db[user_id] = {
            "gender": None,
            "age": None,
            "balance": 0,
            "last_bonus_time": 0,
            "is_premium": False,
        }
    return users_db[user_id]


async def check_subscriptions(user_id: int) -> bool:
    for chat in REQUIRED_CHATS:
        try:
            member = await bot.get_chat_member(chat_id=chat, user_id=user_id)
            if member.status in ["left", "kicked"]:
                return False
        except Exception as e:
            logging.error(f"Tekshirishda xato {chat}: {e}")
            return False
    return True


def sub_keyboard():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="1-chatga obuna bolish", url="https://t.me/gaplawam1za")],
            [InlineKeyboardButton(text="2-chatga obuna bolish", url="https://t.me/vewnc")],
            [InlineKeyboardButton(text="Tasdiqlash", callback_data="check_sub")],
        ]
    )


def main_menu_keyboard():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Suhbatni boshlash")],
            [KeyboardButton(text="Ogil izlash"), KeyboardButton(text="Qiz izlash")],
            [KeyboardButton(text="Tekin Premimum"), KeyboardButton(text="Pul ishlash")],
        ],
        resize_keyboard=True,
    )


def gender_keyboard():
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="Ogil bola"), KeyboardButton(text="Qiz bola")]],
        resize_keyboard=True,
        one_time_keyboard=True,
    )


def chat_control_keyboard():
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="Suhbatni toxtatish")]],
        resize_keyboard=True,
    )


@dp.message(CommandStart())
async def cmd_start(message: types.Message, state: FSMContext):
    await state.clear()
    user_id = message.from_user.id
    get_user(user_id)

    is_sub = await check_subscriptions(user_id)
    if not is_sub:
        text = (
            "Quyidagi chatlarga obuna boling:\n\n"
            "@gaplawam1za\n"
            "@vewnc\n\n"
            "Obuna bolib bolgach Tasdiqlash tugmasini bosing."
        )
        await message.answer(text, reply_markup=sub_keyboard())
    else:
        user = get_user(user_id)
        if not user["gender"] or not user["age"]:
            await message.answer(
                "Jinsingizni tanlang:", reply_markup=gender_keyboard()
            )
            await state.set_state(Registration.gender)
        else:
            await message.answer("Asosiy menyu:", reply_markup=main_menu_keyboard())


@dp.callback_query(F.data == "check_sub")
async def callback_check_sub(callback: types.CallbackQuery, state: FSMContext):
    user_id = callback.from_user.id
    is_sub = await check_subscriptions(user_id)

    if is_sub:
        await callback.message.delete()
        user = get_user(user_id)
        if not user["gender"] or not user["age"]:
            await callback.message.answer(
                "Obuna tasdiqlandi. Jinsingizni tanlang:", reply_markup=gender_keyboard()
            )
            await state.set_state(Registration.gender)
        else:
            await callback.message.answer(
                "Obuna tasdiqlandi. Asosiy menyu:", reply_markup=main_menu_keyboard()
            )
    else:
        await callback.answer(
            "Siz hali barcha chatlarga obuna bolmadingiz.", show_alert=True
        )


@dp.message(Registration.gender)
async def process_gender(message: types.Message, state: FSMContext):
    if message.text not in ["Ogil bola", "Qiz bola"]:
        await message.answer(
            "Iltimos tugmalardan birini tanlang:", reply_markup=gender_keyboard()
        )
        return

    user = get_user(message.from_user.id)
    user["gender"] = message.text
    await message.answer(
        "Yoshingizni kiriting (masalan: 18):", reply_markup=ReplyKeyboardRemove()
    )
    await state.set_state(Registration.age)


@dp.message(Registration.age)
async def process_age(message: types.Message, state: FSMContext):
    if not message.text.isdigit() or not (10 <= int(message.text) <= 99):
        await message.answer("Iltimos yoshingizni togri raqamda kiriting:")
        return

    user = get_user(message.from_user.id)
    user["age"] = int(message.text)
    await state.clear()
    await message.answer(
        "Malumotlaringiz saqlandi. Asosiy menyu:", reply_markup=main_menu_keyboard()
    )


@dp.message(F.text == "Ogil izlash")
async def search_boy(message: types.Message):
    share_url = "https://t.me/share/url?url=https://t.me/gaplawam1za&text=Siz%20ham%20ushbu%20chatga%20qoshiling"
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Odam qoshish", url=share_url)],
            [InlineKeyboardButton(text="Orqaga qaytish", callback_data="back_to_menu")],
        ]
    )
    text = (
        "Sizda premimium faol emas.\n"
        "Faolashtirish uchun\n\n"
        f"{CHAT_BOY}\n\n"
        "shu chatga 5 ta odam qoshing."
    )
    await message.answer(text, reply_markup=kb)


@dp.message(F.text == "Qiz izlash")
async def search_girl(message: types.Message):
    share_url = "https://t.me/share/url?url=https://t.me/vewnc&text=Siz%20ham%20ushbu%20chatga%20qoshiling"
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Odam qoshish", url=share_url)],
            [InlineKeyboardButton(text="Orqaga qaytish", callback_data="back_to_menu")],
        ]
    )
    text = (
        "Sizda premimium faol emas.\n"
        "Faolashtirish uchun\n\n"
        f"{CHAT_GIRL}\n\n"
        "shu chatga 5 ta odam qoshing."
    )
    await message.answer(text, reply_markup=kb)


@dp.message(F.text == "Tekin Premimum")
async def free_premium(message: types.Message):
    share_url = "https://t.me/share/url?url=https://t.me/gaplawam1za&text=Qoshiling"
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Odam qoshish", url=share_url)],
            [InlineKeyboardButton(text="Orqaga qaytish", callback_data="back_to_menu")],
        ]
    )
    await message.answer(
        "Tekin Premimum olish uchun @gaplawam1za va @vewnc chatlariga 5 tadan odam qoshing.",
        reply_markup=kb,
    )


@dp.message(F.text == "Pul ishlash")
async def earn_money(message: types.Message):
    user = get_user(message.from_user.id)
    now = time.time()
    two_days = 2 * 24 * 3600

    if now - user["last_bonus_time"] >= two_days:
        user["balance"] += 6000
        user["last_bonus_time"] = now

    text = (
        "Har 2 kunda\n"
        "6,000 som balansingizga qoshilib boradi.\n\n"
        f"Sizning joriy balansingiz: {user['balance']} som"
    )
    await message.answer(text, reply_markup=main_menu_keyboard())


@dp.callback_query(F.data == "back_to_menu")
async def back_to_menu(callback: types.CallbackQuery):
    await callback.message.delete()
    await callback.message.answer("Asosiy menyu:", reply_markup=main_menu_keyboard())


@dp.message(F.text == "Suhbatni boshlash")
async def start_chat(message: types.Message):
    user_id = message.from_user.id

    if user_id in active_chats:
        await message.answer("Siz allaqachon suhbatdasiz.", reply_markup=chat_control_keyboard())
        return

    if user_id in waiting_queue:
        await message.answer("Suhbatdosh qidirilmoqda, iltimos kuting.", reply_markup=chat_control_keyboard())
        return

    if waiting_queue:
        partner_id = waiting_queue.pop(0)
        if partner_id == user_id:
            waiting_queue.append(user_id)
            await message.answer("Suhbatdosh qidirilmoqda, iltimos kuting.")
            return

        active_chats[user_id] = partner_id
        active_chats[partner_id] = user_id

        await message.answer(
            "Suhbatdosh topildi. Yozishingiz, ovozli xabar yoki rasm yuborishingiz mumkin.",
            reply_markup=chat_control_keyboard(),
        )
        await bot.send_message(
            partner_id,
            "Suhbatdosh topildi. Yozishingiz, ovozli xabar yoki rasm yuborishingiz mumkin.",
            reply_markup=chat_control_keyboard(),
        )
    else:
        waiting_queue.append(user_id)
        await message.answer(
            "Suhbatdosh qidirilmoqda, iltimos kuting.",
            reply_markup=chat_control_keyboard(),
        )


@dp.message(F.text == "Suhbatni toxtatish")
async def stop_chat(message: types.Message):
    user_id = message.from_user.id

    if user_id in waiting_queue:
        waiting_queue.remove(user_id)
        await message.answer("Qidiruv toxtatildi.", reply_markup=main_menu_keyboard())
        return

    if user_id in active_chats:
        partner_id = active_chats.pop(user_id)
        active_chats.pop(partner_id, None)

        await message.answer("Suhbat toxtatildi.", reply_markup=main_menu_keyboard())
        await bot.send_message(
            partner_id, "Suhbatdosh suhbatni toxtatdi.", reply_markup=main_menu_keyboard()
        )
    else:
        await message.answer("Asosiy menyu:", reply_markup=main_menu_keyboard())


@dp.message()
async def forward_messages(message: types.Message):
    user_id = message.from_user.id
    if user_id not in active_chats:
        return

    partner_id = active_chats[user_id]
    try:
        if message.text:
            await bot.send_message(partner_id, message.text)
        elif message.voice:
            await bot.send_voice(partner_id, message.voice.file_id)
        elif message.photo:
            await bot.send_photo(partner_id, message.photo[-1].file_id, caption=message.caption)
        else:
            await message.answer("Faqat matn, ovozli xabar va rasm yuborish mumkin.")
    except Exception as e:
        logging.error(f"Xabar yuborishda xato: {e}")


async def handle(request):
    return web.Response(text="Bot ishlamoqda")


async def start_web_server():
    app = web.Application()
    app.router.add_get("/", handle)
    runner = web.AppRunner(app)
    await runner.setup()
    port = int(os.environ.get("PORT", 8080))
    site = web.TCPSite(runner, "0.0.0.0", port)
    await site.start()


async def main():
    await start_web_server()
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
