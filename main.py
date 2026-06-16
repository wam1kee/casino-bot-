import asyncio
import random
import json
import os
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

BOT_TOKEN = "8740650201:AAEfS2MZQoYWK0bVIwaCQhlSxDlbgJ1PGcY"
ADMIN_ID = 8492086832
ADMIN_ID2 = 914664289
ADMIN_ID3 = 5049662929
CRYPTO_BOT_LINK = "https://t.me/send?start=IV6XlBGzjjcg"
CHANNEL_BETS = "https://t.me/+uSnFlf-Z3WZiZTBi"
CHANNEL_NEWS = "https://t.me/dollaradapter"
SUPPORT = "@TgFidel"

CRYSTAL_PRICE = 0.01
MIN_PURCHASE = 10

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

users_data = {}
promocodes = {}

if os.path.exists("users.json"):
    with open("users.json", "r") as f:
        try:
            users_data = json.load(f)
        except:
            users_data = {}
if os.path.exists("promos.json"):
    with open("promos.json", "r") as f:
        try:
            promocodes = json.load(f)
        except:
            promocodes = {}

def save_users():
    with open("users.json", "w") as f:
        json.dump(users_data, f, indent=4)

def save_promos():
    with open("promos.json", "w") as f:
        json.dump(promocodes, f, indent=4)

def is_admin(user_id):
    return user_id == ADMIN_ID or user_id == ADMIN_ID2 or user_id == ADMIN_ID3

def get_balance(user_id):
    user_id = str(user_id)
    if is_admin(int(user_id)):
        return float('inf')
    if user_id not in users_data:
        users_data[user_id] = {"balance": 0, "promo_used": []}
        save_users()
    return users_data[user_id]["balance"]

def add_balance(user_id, amount):
    user_id = str(user_id)
    if is_admin(int(user_id)):
        return
    if user_id not in users_data:
        users_data[user_id] = {"balance": 0, "promo_used": []}
    users_data[user_id]["balance"] += amount
    save_users()

def remove_balance(user_id, amount):
    user_id = str(user_id)
    if is_admin(int(user_id)):
        return True
    if get_balance(user_id) >= amount:
        users_data[user_id]["balance"] -= amount
        save_users()
        return True
    return False

GAMES = {
    "кубик": {"emoji": "🎲", "min_bet": 10, "max_win": 6},
    "дартс": {"emoji": "🎯", "min_bet": 10, "max_win": 10},
    "баскетбол": {"emoji": "🏀", "min_bet": 10, "max_win": 8},
    "футбол": {"emoji": "⚽", "min_bet": 10, "max_win": 7}
}

user_states = {}

def main_menu(user_id):
    balance = get_balance(user_id)
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🎮 Играть", callback_data="play")],
        [InlineKeyboardButton(text="🎁 Промокод", callback_data="promo")],
        [InlineKeyboardButton(text="💰 Пополнить", callback_data="deposit")],
        [InlineKeyboardButton(text="💳 Вывод", callback_data="withdraw")],
        [InlineKeyboardButton(text="📊 Профиль", callback_data="profile")],
    ])
    if is_admin(user_id):
        kb.inline_keyboard.append([InlineKeyboardButton(text="👑 Админ", callback_data="admin")])
    return kb

async def safe_edit_message(message, text, reply_markup=None, parse_mode=None):
    """Безопасное редактирование сообщения (избегает ошибки 'message is not modified')"""
    try:
        await message.edit_text(text, reply_markup=reply_markup, parse_mode=parse_mode)
    except Exception as e:
        if "message is not modified" in str(e):
            # Если сообщение не изменилось - просто игнорируем
            pass
        else:
            # Если другая ошибка - пробуем отправить новое сообщение
            try:
                await message.answer(text, reply_markup=reply_markup, parse_mode=parse_mode)
            except:
                pass

async def safe_answer_callback(callback, text=None, show_alert=False):
    """Безопасный ответ на callback"""
    try:
        if text:
            await callback.answer(text, show_alert=show_alert)
        else:
            await callback.answer()
    except Exception as e:
        # Если callback устарел - просто игнорируем
        pass

@dp.message(Command("start"))
async def start(msg: types.Message):
    balance = get_balance(msg.from_user.id)
    await msg.answer(f"👋 Добро пожаловать!\n💰 Баланс: {balance if balance != float('inf') else '∞'} 💎\n💎 1 кристалл = 0.01$", reply_markup=main_menu(msg.from_user.id))

@dp.callback_query(lambda c: c.data == "deposit")
async def deposit(callback: types.CallbackQuery):
    user_states[callback.from_user.id] = "waiting_deposit"
    await safe_edit_message(
        callback.message,
        "💰 Введи количество кристаллов (от 10, кратно 10):\nПример: 100"
    )
    await safe_answer_callback(callback)

@dp.callback_query(lambda c: c.data == "withdraw")
async def withdraw(callback: types.CallbackQuery):
    balance = get_balance(callback.from_user.id)
    if balance == 0 or balance == float('inf'):
        await callback.message.answer("❌ У тебя нет кристаллов для вывода!")
        await safe_answer_callback(callback)
        return
    
    dollars = balance * CRYSTAL_PRICE
    await callback.message.answer(
        f"💳 **Вывод средств**\n\n"
        f"💰 Твой баланс: {balance} 💎\n"
        f"💵 Это: {dollars}$\n\n"
        f"📌 Для вывода напиши @TgFidel и отправь скриншот баланса\n"
        f"❗ Минимальная сумма вывода: 100 💎 (1$)\n\n"
        f"📱 Напиши админу: @TgFidel",
        parse_mode="Markdown"
    )
    await safe_answer_callback(callback)

@dp.callback_query(lambda c: c.data == "play")
async def play(callback: types.CallbackQuery):
    balance = get_balance(callback.from_user.id)
    if balance == 0 or (balance != float('inf') and balance < 10):
        await callback.message.answer("❌ Недостаточно средств!")
        await safe_answer_callback(callback)
        return
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🎲 Кубик", callback_data="game_кубик")],
        [InlineKeyboardButton(text="🎯 Дартс", callback_data="game_дартс")],
        [InlineKeyboardButton(text="🏀 Баскетбол", callback_data="game_баскетбол")],
        [InlineKeyboardButton(text="⚽ Футбол", callback_data="game_футбол")],
        [InlineKeyboardButton(text="🔙 Назад", callback_data="back")]
    ])
    await safe_edit_message(callback.message, "Выбери игру:", reply_markup=kb)
    await safe_answer_callback(callback)

@dp.callback_query(lambda c: c.data.startswith("game_"))
async def select_game(callback: types.CallbackQuery):
    game = callback.data.split("_")[1]
    user_states[callback.from_user.id] = f"bet_{game}"
    await callback.message.answer(f"Игра {game.upper()}\nВведи ставку (от 10, кратно 10):")
    await safe_answer_callback(callback)

@dp.callback_query(lambda c: c.data == "promo")
async def promo(callback: types.CallbackQuery):
    user_states[callback.from_user.id] = "waiting_promo"
    await safe_edit_message(callback.message, "Введи промокод:")
    await safe_answer_callback(callback)

@dp.callback_query(lambda c: c.data == "profile")
async def profile(callback: types.CallbackQuery):
    balance = get_balance(callback.from_user.id)
    await safe_edit_message(
        callback.message,
        f"📊 Профиль\n💰 Баланс: {balance if balance != float('inf') else '∞'} 💎\n🆔 ID: {callback.from_user.id}"
    )
    await safe_answer_callback(callback)

@dp.callback_query(lambda c: c.data == "admin")
async def admin(callback: types.CallbackQuery):
    if not is_admin(callback.from_user.id):
        await safe_answer_callback(callback, "Нет доступа!", True)
        return
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="👤 Баланс пользователя", callback_data="admin_balance")],
        [InlineKeyboardButton(text="➕ Добавить кристаллы", callback_data="admin_add_crystals")],
        [InlineKeyboardButton(text="➖ Забрать кристаллы", callback_data="admin_remove_crystals")],
        [InlineKeyboardButton(text="🎁 Добавить промокод", callback_data="add_promo")],
        [InlineKeyboardButton(text="📊 Список промокодов", callback_data="list_promo")],
        [InlineKeyboardButton(text="📈 Статистика", callback_data="stats")],
        [InlineKeyboardButton(text="🔙 Назад", callback_data="back")]
    ])
    await safe_edit_message(callback.message, "👑 **Админ панель**", reply_markup=kb, parse_mode="Markdown")
    await safe_answer_callback(callback)

@dp.callback_query(lambda c: c.data == "admin_balance")
async def admin_balance_menu(callback: types.CallbackQuery):
    if not is_admin(callback.from_user.id):
        await safe_answer_callback(callback, "Нет доступа!", True)
        return
    user_states[callback.from_user.id] = "admin_waiting_balance"
    await callback.message.answer("👤 **Проверка баланса**\n\nВведи ID пользователя:\nПример: `5049662929`", parse_mode="Markdown")
    await safe_answer_callback(callback)

@dp.callback_query(lambda c: c.data == "admin_add_crystals")
async def admin_add_crystals_menu(callback: types.CallbackQuery):
    if not is_admin(callback.from_user.id):
        await safe_answer_callback(callback, "Нет доступа!", True)
        return
    user_states[callback.from_user.id] = "admin_waiting_add"
    await callback.message.answer("➕ **Добавление кристаллов**\n\nВведи ID пользователя и сумму через пробел:\nПример: `5049662929 100`", parse_mode="Markdown")
    await safe_answer_callback(callback)

@dp.callback_query(lambda c: c.data == "admin_remove_crystals")
async def admin_remove_crystals_menu(callback: types.CallbackQuery):
    if not is_admin(callback.from_user.id):
        await safe_answer_callback(callback, "Нет доступа!", True)
        return
    user_states[callback.from_user.id] = "admin_waiting_remove"
    await callback.message.answer("➖ **Забрать кристаллы**\n\nВведи ID пользователя и сумму через пробел:\nПример: `5049662929 50`", parse_mode="Markdown")
    await safe_answer_callback(callback)

@dp.callback_query(lambda c: c.data == "add_promo")
async def add_promo(callback: types.CallbackQuery):
    if not is_admin(callback.from_user.id):
        await safe_answer_callback(callback, "Нет доступа!", True)
        return
    user_states[callback.from_user.id] = "adding_promo"
    await safe_edit_message(callback.message, "Введи промокод|сумма|лимит\nПример: TEST|100|5")
    await safe_answer_callback(callback)

@dp.callback_query(lambda c: c.data == "list_promo")
async def list_promo(callback: types.CallbackQuery):
    if not is_admin(callback.from_user.id):
        await safe_answer_callback(callback, "Нет доступа!", True)
        return
    if not promocodes:
        await callback.message.answer("❌ Нет промокодов")
    else:
        text = "🎁 **Промокоды:**\n\n"
        for code, data in promocodes.items():
            text += f"📌 {code}: +{data['reward']}💎 | {data['used']}/{data['max_uses']}\n"
        await callback.message.answer(text)
    await safe_answer_callback(callback)

@dp.callback_query(lambda c: c.data == "stats")
async def stats(callback: types.CallbackQuery):
    if not is_admin(callback.from_user.id):
        await safe_answer_callback(callback, "Нет доступа!", True)
        return
    
    total_users = len(users_data)
    total_balance = sum(u.get("balance", 0) for u in users_data.values())
    
    await safe_edit_message(
        callback.message,
        f"📊 **Статистика:**\n\n"
        f"👥 Пользователей: {total_users}\n"
        f"💰 Общий баланс: {total_balance} 💎\n"
        f"💵 В деньгах: {total_balance * CRYSTAL_PRICE}$",
        parse_mode="Markdown"
    )
    await safe_answer_callback(callback)

@dp.callback_query(lambda c: c.data == "back")
async def back(callback: types.CallbackQuery):
    balance = get_balance(callback.from_user.id)
    await safe_edit_message(
        callback.message,
        f"👋 Главное меню\n💰 Баланс: {balance if balance != float('inf') else '∞'} 💎",
        reply_markup=main_menu(callback.from_user.id)
    )
    await safe_answer_callback(callback)

@dp.message(Command("confirm"))
async def confirm_payment(msg: types.Message):
    if not is_admin(msg.from_user.id):
        await msg.answer("❌ У тебя нет прав админа!")
        return
    
    try:
        parts = msg.text.split()
        if len(parts) != 3:
            await msg.answer("❌ Формат: `/confirm ID СУММА`\nПример: `/confirm 5049662929 100`", parse_mode="Markdown")
            return
        
        user_id = int(parts[1])
        crystals = int(parts[2])
        
        if crystals < MIN_PURCHASE:
            await msg.answer(f"❌ Минимум {MIN_PURCHASE} 💎")
            return
        
        if crystals % 10 != 0:
            await msg.answer("❌ Кратно 10")
            return
        
        old_balance = get_balance(user_id)
        add_balance(user_id, crystals)
        new_balance = get_balance(user_id)
        price = crystals * CRYSTAL_PRICE
        
        await msg.answer(
            f"✅ **Пополнение подтверждено!**\n\n"
            f"👤 Пользователь: `{user_id}`\n"
            f"💎 Начислено: {crystals} 💎\n"
            f"💰 Сумма: {price}$\n"
            f"📊 Старый баланс: {old_balance}\n"
            f"📊 Новый баланс: {new_balance}",
            parse_mode="Markdown"
        )
        
        try:
            await bot.send_message(
                user_id,
                f"✅ **Ваш баланс пополнен!**\n\n"
                f"➕ Начислено: {crystals} 💎\n"
                f"💰 Сумма: {price}$\n"
                f"💎 Новый баланс: {new_balance} 💎",
                parse_mode="Markdown"
            )
        except:
            pass
            
    except Exception as e:
        await msg.answer(f"❌ Ошибка: {e}")

@dp.message()
async def handle_messages(msg: types.Message):
    user_id = msg.from_user.id
    text = msg.text.strip()
    
    # Админ: проверка баланса
    if user_id in user_states and user_states[user_id] == "admin_waiting_balance":
        if not is_admin(user_id):
            del user_states[user_id]
            return
        try:
            target_id = int(text)
            balance = get_balance(target_id)
            await msg.answer(f"👤 **Баланс пользователя**\n\n🆔 ID: {target_id}\n💰 Баланс: {balance} 💎\n💵 В деньгах: {balance * CRYSTAL_PRICE}$", parse_mode="Markdown")
        except:
            await msg.answer("❌ Ошибка! Введи ID пользователя (число)")
        del user_states[user_id]
    
    # Админ: добавление кристаллов
    elif user_id in user_states and user_states[user_id] == "admin_waiting_add":
        if not is_admin(user_id):
            del user_states[user_id]
            return
        try:
            target_id, amount = map(int, text.split())
            if amount < 0:
                await msg.answer("❌ Сумма должна быть положительной")
                del user_states[user_id]
                return
            old_balance = get_balance(target_id)
            add_balance(target_id, amount)
            new_balance = get_balance(target_id)
            await msg.answer(f"✅ **Добавлено {amount} 💎**\n\n👤 Пользователь: {target_id}\n💰 Старый баланс: {old_balance}\n💰 Новый баланс: {new_balance}", parse_mode="Markdown")
            try:
                await bot.send_message(target_id, f"✅ Ваш баланс пополнен на {amount} 💎!\n💰 Новый баланс: {new_balance} 💎")
            except:
                pass
        except:
            await msg.answer("❌ Ошибка! Формат: `ID СУММА`\nПример: `5049662929 100`", parse_mode="Markdown")
        del user_states[user_id]
    
    # Админ: забирание кристаллов
    elif user_id in user_states and user_states[user_id] == "admin_waiting_remove":
        if not is_admin(user_id):
            del user_states[user_id]
            return
        try:
            target_id, amount = map(int, text.split())
            if amount < 0:
                await msg.answer("❌ Сумма должна быть положительной")
                del user_states[user_id]
                return
            current_balance = get_balance(target_id)
            if current_balance < amount:
                await msg.answer(f"❌ У пользователя {target_id} всего {current_balance} 💎")
                del user_states[user_id]
                return
            remove_balance(target_id, amount)
            new_balance = get_balance(target_id)
            await msg.answer(f"➖ **Забрано {amount} 💎**\n\n👤 Пользователь: {target_id}\n💰 Старый баланс: {current_balance}\n💰 Новый баланс: {new_balance}", parse_mode="Markdown")
            try:
                await bot.send_message(target_id, f"⚠️ С вашего баланса списано {amount} 💎\n💰 Новый баланс: {new_balance} 💎")
            except:
                pass
        except:
            await msg.answer("❌ Ошибка! Формат: `ID СУММА`\nПример: `5049662929 50`", parse_mode="Markdown")
        del user_states[user_id]
    
    # Обработка депозита
    elif user_id in user_states and user_states[user_id] == "waiting_deposit":
        try:
            crystals = int(text)
            if crystals < MIN_PURCHASE:
                await msg.answer(f"❌ Минимум {MIN_PURCHASE} кристаллов")
                return
            if crystals % 10 != 0:
                await msg.answer("❌ Кратно 10")
                return
            price = crystals * CRYSTAL_PRICE
            await msg.answer(f"💎 {crystals} кристаллов = {price}$\n\nОплати и напиши админу @TgFidel с скриншотом\nТвой ID: {user_id}")
            del user_states[user_id]
        except:
            await msg.answer("❌ Введи число")
    
    # Обработка ставки
    elif user_id in user_states and user_states[user_id].startswith("bet_"):
        try:
            bet = int(text)
            game = user_states[user_id].split("_")[1]
            balance = get_balance(user_id)
            
            if bet < 10:
                await msg.answer("❌ Мин. ставка 10")
                return
            if bet % 10 != 0:
                await msg.answer("❌ Кратно 10")
                return
            if balance != float('inf') and bet > balance:
                await msg.answer(f"❌ Не хватает! Баланс: {balance}")
                return
            
            if not is_admin(user_id):
                remove_balance(user_id, bet)
            
            win = random.random() < 0.35
            
            if win:
                win_amount = bet * random.choice([1.5, 2, 2.5, 3])
                win_amount = int(win_amount)
                add_balance(user_id, win_amount)
                await msg.answer(f"✅ ПОБЕДА! +{win_amount}💎")
            else:
                await msg.answer(f"❌ ПРОИГРЫШ! -{bet}💎")
            
            await msg.answer(f"💰 Новый баланс: {get_balance(user_id)}💎", reply_markup=main_menu(user_id))
            del user_states[user_id]
        except:
            await msg.answer("❌ Введи число")
    
    # Обработка промокода
    elif user_id in user_states and user_states[user_id] == "waiting_promo":
        code = text.upper()
        if code not in promocodes:
            await msg.answer("❌ Неверный промокод")
        else:
            promo = promocodes[code]
            if promo["used"] >= promo["max_uses"]:
                await msg.answer("❌ Лимит использован")
            elif code in users_data.get(str(user_id), {}).get("promo_used", []):
                await msg.answer("❌ Уже использовал")
            else:
                add_balance(user_id, promo["reward"])
                if str(user_id) not in users_data:
                    users_data[str(user_id)] = {"balance": 0, "promo_used": []}
                users_data[str(user_id)]["promo_used"].append(code)
                promocodes[code]["used"] += 1
                save_users()
                save_promos()
                await msg.answer(f"✅ +{promo['reward']}💎! Баланс: {get_balance(user_id)}💎")
        del user_states[user_id]
    
    # Обработка добавления промокода (админ)
    elif user_id in user_states and user_states[user_id] == "adding_promo":
        if not is_admin(user_id):
            return
        try:
            code, reward, limit = text.split("|")
            promocodes[code.upper()] = {"reward": int(reward), "max_uses": int(limit), "used": 0}
            save_promos()
            await msg.answer(f"✅ Промокод {code.upper()} создан!")
        except:
            await msg.answer("❌ Формат: КОД|СУММА|ЛИМИТ")
        del user_states[user_id]

async def main():
    print("✅ Casino бот запущен")
    print(f"👑 Админы: {ADMIN_ID}, {ADMIN_ID2} и {ADMIN_ID3}")
    print(f"💎 Курс: 1 кристалл = {CRYSTAL_PRICE}$")
    print(f"💰 Мин. пополнение: {MIN_PURCHASE} 💎")
    print("🎲 Шанс победы: 35%")
    print("\n💳 КОМАНДА ДЛЯ АДМИНА:")
    print("   /confirm 123456789 100  - начислить 100 кристаллов")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
