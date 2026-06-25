from aiogram.types import (
    ReplyKeyboardMarkup,
    KeyboardButton
)

main_menu = ReplyKeyboardMarkup(
    keyboard=[
        [
            KeyboardButton(text="👤 Профиль"),
            KeyboardButton(text="💰 Баланс")
        ],
        [
            KeyboardButton(text="🏭 Завод"),
            KeyboardButton(text="💵 Собрать")
        ],
        [
            KeyboardButton(text="🎁 Бонус"),
            KeyboardButton(text="🏆 Топ")
        ],
        [
            KeyboardButton(text="🎰 Казино"),
            KeyboardButton(text="💣 Мины")
        ],
        [
            KeyboardButton(text="🎫 Промокод"),
            KeyboardButton(text="ℹ️ Помощь")
        ]
    ],
    resize_keyboard=True
)