from aiogram import Bot, Dispatcher
from aiogram.filters import Command
from aiogram.types import Message
import asyncio
import random
from aiogram.types import (
    Message,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    CallbackQuery
)

from config import *
from keyboards import main_menu


def is_owner(user_id: int):
    return user_id == OWNER_ID

from database import (
    get_user,
    get_profile,
    add_money,
    upgrade_factory,
    collect_income,
    daily_bonus,
    get_top
)

bot = Bot(token=TOKEN)
dp = Dispatcher()

ADMIN_PASSWORD = "eliots"
admins = set()
admin_menu = InlineKeyboardMarkup(
    inline_keyboard=[
        [
            InlineKeyboardButton(
                text="📊 Статистика",
                callback_data="admin_stats"
            )
        ],
        [
            InlineKeyboardButton(
                text="💵 Выдать деньги",
                callback_data="admin_money"
            )
        ],
        [
            InlineKeyboardButton(
                text="🎫 Промокоды",
                callback_data="admin_promo"
            )
        ],
        [
            InlineKeyboardButton(
                text="📢 Рассылка",
                callback_data="admin_send"
            )
        ],
        [
            InlineKeyboardButton(
                text="👥 Пользователи",
                callback_data="admin_users"
            )
        ],
        [
            InlineKeyboardButton(
                text="⚙️ Настройки",
                callback_data="admin_settings"
            )
        ]
    ]
)
@dp.message(Command("start"))
async def start(message: Message):
    get_user(
        message.from_user.id,
        message.from_user.username
    )

    await message.answer(
        "🏭 Добро пожаловать в Economy Bot!\n\n"
        "💸 Зарабатывай деньги\n"
        "🏭 Улучшай завод\n"
        "🎰 Играй в казино\n"
        "🎁 Забирай бонусы\n\n"
        "👇 Выбери действие:",
        reply_markup=main_menu
    )


@dp.message()
async def commands(message: Message):

    if message.text is None:
        return

    text = message.text.lower().strip()

    get_user(
        message.from_user.id,
        message.from_user.username
    )

    # ===== АДМИН ПАНЕЛЬ =====
    if text == "админ":

        if message.from_user.id != OWNER_ID:
            await message.answer("❌ Нет доступа.")
            return

        await message.answer(
            "👑 Админ-панель",
            reply_markup=admin_menu
        )
        return   
     
    # Профиль
    if text == "👤 профиль":
        money, factory = get_profile(message.from_user.id)

        income = 100 * (factory ** 2)

        await message.answer(
            f"👤 Игрок: {message.from_user.first_name}\n\n"
            f"💰 Баланс: {money}$\n"
            f"🏭 Завод: {factory}/15\n"
            f"💵 Доход: {income}$/мин"
        )

    # Баланс
     # Завод
    elif text == "🏭 завод":
        money, factory = get_profile(message.from_user.id)

        if factory == 0:
            await message.answer(
                "🏭 У вас ещё нет завода.\n\n"
                "💰 Цена первого завода: 5000$\n\n"
                "Напишите:\n"
                "построить завод"
            )
            return

        income = 100 * (factory ** 2)
        cost = factory * 10000

        if factory >= 15:
            text_cost = "МАКСИМУМ"
        else:
            text_cost = f"{cost}$"

        await message.answer(
            f"🏭 Завод {factory}/15\n\n"
            f"💵 Доход: {income}$/мин\n"
            f"⬆️ Цена улучшения: {text_cost}"
        )
    elif text == "построить завод":
        money, factory = get_profile(message.from_user.id)

        if factory > 0:
            await message.answer("🏭 У вас уже есть завод.")
            return

        if money < 5000:
            await message.answer("❌ Нужно 5000$.")
            return

        add_money(message.from_user.id, -5000)
        create_factory(message.from_user.id)

        await message.answer(
            "🎉 Поздравляем!\n"
            "🏭 Вы построили свой первый завод!"
        )
# Улучшить завод
    
    elif text == "улучшить завод":

        success, cost = upgrade_factory(
            message.from_user.id
        )

        if success:

            money, factory = get_profile(
                message.from_user.id
            )

            await message.answer(
                f"🎉 Завод улучшен!\n"
                f"Теперь уровень: {factory}/15"
            )

        else:

            if cost == "MAX":
                await message.answer(
                    "🏆 У вас уже максимальный уровень!"
                )
            else:
                await message.answer(
                    f"❌ Нужно {cost}$"
                )

    # Собрать доход
    elif text == "💵 собрать":
        money, factory = get_profile(message.from_user.id)

        if factory == 0:
            await message.answer(
                "🏭 У вас ещё нет завода.\n\n"
                "Постройте первый завод, чтобы начать зарабатывать."
            )
            return

        income = collect_income(message.from_user.id)

        if income <= 0:
            await message.answer("⌛ Пока нечего собирать.")
        else:
            await message.answer(
                f"💵 Вы собрали {income}$"
            )
    if factory == 0:
        await message.answer(
            "🏭 У вас ещё нет завода.\n\n"
            "Постройте первый завод, чтобы начать зарабатывать."
        )
        return

    income = collect_income(message.from_user.id)

    if income <= 0:
        await message.answer(
            "⌛ Пока нечего собирать."
        )
    else:
        await message.answer(
            f"💵 Вы собрали {income}$"
        )    
    # Ежедневный бонус
    elif text == "🎁 бонус":

        if daily_bonus(message.from_user.id):
            await message.answer(
                "🎁 Вы получили ежедневный бонус 500$!"
            )
    else:
            await message.answer(
                "⏳ Бонус уже получен.\nПопробуйте позже."
            )

    # Топ игроков
    elif text == "🏆 топ":

        top = get_top()

        msg = "🏆 ТОП ИГРОКОВ\n\n"

        for i, user in enumerate(top, start=1):
            name = user[0] or "Без имени"
            money = user[1]

            msg += f"{i}. {name} — {money}$\n"

        await message.answer(msg)

@dp.callback_query()
async def admin_callbacks(callback: CallbackQuery):

    if callback.from_user.id != OWNER_ID:
        await callback.answer(
            "Нет доступа",
            show_alert=True
        )
        return

    if callback.data == "admin_stats":

        top = get_top()

        await callback.message.edit_text(
            f"📊 Статистика\n\n"
            f"👥 Пользователей: {len(top)}",
            reply_markup=admin_menu
        )

    elif callback.data == "admin_money":

        await callback.answer()

        await callback.message.answer(
            "Введите:\n"
            "выдать ID СУММА"
        )

    elif callback.data == "admin_promo":

        await callback.answer()

        await callback.message.answer(
            "Введите:\n"
            "создатьпромо КОД СУММА АКТИВАЦИИ"
        )

    elif callback.data == "admin_send":

        await callback.answer()

        await callback.message.answer(
            "Введите:\n"
            "рассылка ТЕКСТ"
        )

    elif callback.data == "admin_users":

        top = get_top()

        await callback.message.answer(
            f"👥 Всего пользователей: {len(top)}"
        )

    elif callback.data == "admin_settings":

        await callback.message.answer(
            "⚙️ Настройки скоро появятся."
        )

    await callback.answer()

async def main():
    print("✅ Бот запущен!")

    await dp.start_polling(bot)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("🛑 Бот остановлен")