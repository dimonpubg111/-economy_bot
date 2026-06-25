import sqlite3
import time

db = sqlite3.connect("economy.db", check_same_thread=False)
cursor = db.cursor()

# Пользователи
cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY,
    username TEXT,
    money INTEGER DEFAULT 1000,
    factory_level INTEGER DEFAULT 1,
    last_collect INTEGER DEFAULT 0,
    last_bonus INTEGER DEFAULT 0,
    wins INTEGER DEFAULT 0,
    loses INTEGER DEFAULT 0
    money = 1000
factory = 0
last_collect = int(time.time())
)
""")

# Промокоды
cursor.execute("""
CREATE TABLE IF NOT EXISTS promocodes (
    code TEXT PRIMARY KEY,
    reward INTEGER,
    activations INTEGER
)
""")

# Использованные промокоды
cursor.execute("""
CREATE TABLE IF NOT EXISTS promo_used (
    user_id INTEGER,
    code TEXT,
    PRIMARY KEY(user_id, code)
)
""")

db.commit()


def get_user(user_id, username=""):
    cursor.execute(
        "SELECT * FROM users WHERE user_id=?",
        (user_id,)
    )

    user = cursor.fetchone()

    if not user:
        cursor.execute(
            """
            INSERT INTO users
            (user_id, username)
            VALUES (?, ?)
            """,
            (user_id, username)
        )
        db.commit()

    return True


def get_profile(user_id):
    cursor.execute(
        """
        SELECT money, factory_level
        FROM users
        WHERE user_id=?
        """,
        (user_id,)
    )
    return cursor.fetchone()


def add_money(user_id, amount):
    cursor.execute(
        """
        UPDATE users
        SET money = money + ?
        WHERE user_id=?
        """,
        (amount, user_id)
    )
    db.commit()


def get_balance(user_id):
    cursor.execute(
        "SELECT money FROM users WHERE user_id=?",
        (user_id,)
    )
    return cursor.fetchone()[0]


def upgrade_factory(user_id):

    cursor.execute(
        """
        SELECT money,factory_level
        FROM users
        WHERE user_id=?
        """,
        (user_id,)
    )

    money, level = cursor.fetchone()

    if level >= 15:
        return False, "MAX"

    cost = level * 10000

    if money < cost:
        return False, cost

    cursor.execute(
        """
        UPDATE users
        SET
        money=?,
        factory_level=?
        WHERE user_id=?
        """,
        (
            money-cost,
            level+1,
            user_id
        )
    )

    db.commit()

    return True, cost


def collect_income(user_id):

    cursor.execute(
        """
        SELECT
        factory_level,
        last_collect
        FROM users
        WHERE user_id=?
        """,
        (user_id,)
    )

    level, last = cursor.fetchone()

    now = int(time.time())

    minutes = (now-last)//60

    if minutes <= 0:
        return 0

    income = minutes * (100 * level * level)

    cursor.execute(
        """
        UPDATE users
        SET
        money = money + ?,
        last_collect = ?
        WHERE user_id=?
        """,
        (
            income,
            now,
            user_id
        )
    )

    db.commit()

    return income


def daily_bonus(user_id):

    cursor.execute(
        """
        SELECT last_bonus
        FROM users
        WHERE user_id=?
        """,
        (user_id,)
    )

    last = cursor.fetchone()[0]

    now = int(time.time())

    if now-last < 86400:
        return False

    cursor.execute(
        """
        UPDATE users
        SET
        money = money + 500,
        last_bonus = ?
        WHERE user_id=?
        """,
        (
            now,
            user_id
        )
    )

    db.commit()

    return True


def get_top():

    cursor.execute(
        """
        SELECT
        username,
        money
        FROM users
        ORDER BY money DESC
        LIMIT 10
        """
    )

    return cursor.fetchall()