import random
import telebot
from telebot import types
from collections import defaultdict
import time
from my_token import token

bot = telebot.TeleBot(token)

users_data = defaultdict(dict)  # хранилище данных пользователя

class GenshinPray:
    def __init__(self, user_id):
        self.user_id = user_id
        self.pray_count = 0
        self.pity_5 = 0
        self.pity_4 = 0
        self.guaranteed_5 = False
        self.inventory = {
            '5_star_chars': defaultdict(int),
            '4_star_chars': defaultdict(int),
            'weapons': defaultdict(int)
        }
        self.current_banner = "Нефер"

        if user_id in users_data:
          self.load_data()

    def save_data(self):
        users_data[self.user_id] = {
            'pray_count': self.pray_count,
            'pity_5': self.pity_5,
            'pity_4': self.pity_4,
            'guaranteed_5': self.guaranteed_5,
            'inventory': {
                '5_star_chars': dict(self.inventory['5_star_chars']),
                '4_star_chars': dict(self.inventory['4_star_chars']),
                'weapons': dict(self.inventory['weapons'])
            },
            'current_banner': self.current_banner
        }

    def load_data(self):
        data = users_data[self.user_id]
        self.pray_count = data['pray_count']
        self.pity_5 = data['pity_5']
        self.pity_4 = data['pity_4']
        self.guaranteed_5 = data['guaranteed_5']
        self.inventory['5_star_chars'] = defaultdict(int, data['inventory']['5_star_chars'])
        self.inventory['4_star_chars'] = defaultdict(int, data['inventory']['4_star_chars'])
        self.inventory['weapons'] = defaultdict(int, data['inventory']['weapons'])
        self.current_banner = data['current_banner']

    def add_to_inventory(self, result):
        if result["rarity"] == "5_star":
            self.inventory["5_star_chars"][result["item"]] += 1
        elif result["rarity"] == "4_star":
            self.inventory["4_star_chars"][result["item"]] += 1
        elif result["rarity"] == "4_star_weapon":
            self.inventory["weapons"][result["item"]] += 1

    def five_star_chances(self):
        if self.pity_5 >= 74:
            increase_chance = 0.006 + (self.pity_5 - 73) * 0.06
            if random.random() < increase_chance:
                return True
        if self.pity_5 >= 89:
            return True
        return random.random() < 0.006

    def four_star_chances(self):
        if self.pity_4 >= 9:
            return True
        return random.random() < 0.051

    def pull_5_star(self):
        standard_5 = ["Дилюк", "Джинн", "Кэ Цин", "Мона", "Ци Ци", "Дэхья", "Тигнари", "Мидузки"]
        if self.guaranteed_5:
            self.guaranteed_5 = False
            char = self.current_banner
            return {"rarity": "5_star", "item": char, "won": True, "is_featured": True}
        else:
            if random.random() < 0.5:
                char = self.current_banner
                return {"rarity": "5_star", "item": char, "won": True, "is_featured": True}
            else:
                self.guaranteed_5 = True
                char = random.choice(standard_5)
                return {"rarity": "5_star", "item": char, "won": False, "is_featured": False}

    def pull_4_star(self):
        featured_4 = ["Яо Яо", "Син цю", "Коллеи"]
        standard_4 = ["Беннет", "Фишль", "Сян Лин", "Ноэлль", "Диона", "Рэйзор", "Барбара", "Бэй Доу", "Нин Гуан",
                      "Чунь Юнь", "Юнь Цзинь", "Далия", "Ка мин", "Сара"]
        weapons_4 = ["Меч Фавония", "Боевой лук Фавония", "Копье Фавония", "Кодекс Фавония", "Церемониальный лук",
                     "Око сознания", "Бесструнный"]
        if random.random() < 0.5:
            char = random.choice(featured_4)
            return {"rarity": "4_star", "item": char, "is_featured": True}
        else:
            if random.random() < 0.5:
                char = random.choice(standard_4)
                return {"rarity": "4_star", "item": char, "is_featured": False}
            else:
                weapon = random.choice(weapons_4)
                return {"rarity": "4_star_weapon", "item": weapon, "is_featured": False}

    def pray_single(self):
        self.pray_count += 1
        self.pity_5 += 1
        self.pity_4 += 1
        result = None
        result_text = ""
        if self.five_star_chances():
            self.pity_5 = 0
            self.pity_4 = 0
            result = self.pull_5_star()
            if result["won"]:
                result_text = f" ⭐️⭐️⭐️⭐️⭐️ {result['item']}"
            else:
                result_text = f" ⭐️⭐️⭐️⭐️⭐️ {result['item']}"
        elif self.four_star_chances():
            self.pity_4 = 0
            result = self.pull_4_star()
            if result["rarity"] == "4_star":
                if result["is_featured"]:
                    result_text = f"🟣 {result['item']}"
                else:
                    result_text = f"🟣 {result['item']} "
            else:
                result_text = f"🟣 {result['item']}"
        # 3* оружие
        else:
            weapons_3 = ["Дубина переговоров", "Меч небесного всадника", "Холодное лезвие", "Предвестник зари"]
            weapon = random.choice(weapons_3)
            result_text = f"★★★ {weapon}"
            result = {"rarity": "3_star", "item": weapon}

        if result and result["rarity"] in ["5_star", "4_star", "4_star_weapon"]:
            self.add_to_inventory(result)
        self.save_data()
        response = f" {result_text}"
        return response

    def pray_10(self):
        results = []
        for i in range(10):
            result = self.pray_single()
            results.append(result)
        return results

    def switch_banner(self, banner_name):
        available_banners = ["Нефер", "Фурина"]
        if banner_name in available_banners:
            self.current_banner = banner_name
            self.save_data()
            return f"✅ Баннер изменен на: {banner_name}"
        else:
            return "❌ Неверное название баннера. Доступные: " + ", ".join(available_banners)

    def help_1(self):
        return f"""
Доступные команды:
/banner - Сменить баннер
/pray10 - Помолиться 10 раз
/pray - Помолиться 1 раз
/inventory - Посмотреть инвентарь
/pity - Статистика круток
/help - Узнать список команд\
/reset - Обновить прогресс
 Нынешний баннер - {self.current_banner}"""

# создаем клавиатуру для бота


def create_main_keyboard():
    keyboard = types.ReplyKeyboardMarkup(row_width=2)
    btn_pray = types.KeyboardButton('🙏 Молитва х1')
    btn_pray10 = types.KeyboardButton('🙏🙏 Молитва х10')
    btn_inventory = types.KeyboardButton('🎒 Инвентарь')
    btn_pity = types.KeyboardButton('📊 Статистика')
    btn_banner = types.KeyboardButton('🎪 Сменить баннер')
    btn_help = types.KeyboardButton('❓ Помощь')
    btn_reset = types.KeyboardButton('🔄 Сбросить прогресс')
    keyboard.add(btn_pray, btn_pray10)
    keyboard.add(btn_inventory, btn_pity)
    keyboard.add(btn_banner, btn_help)
    keyboard.add(btn_reset)
    return keyboard


# команды для клавиатуры

@bot.message_handler(func=lambda message: message.text == '❓ Помощь')
def help_button(message):
    user_id = message.from_user.id
    user_banner = GenshinPray(user_id)
    result = user_banner.help_1()
    bot.send_message(message.chat.id, result)

@bot.message_handler(func=lambda message: message.text == '🙏 Молитва х1')
def pray_button(message):
        user_id = message.from_user.id
        user_pray = GenshinPray(user_id)
        result = user_pray.pray_single()
        bot.send_message(message.chat.id, result)

@bot.message_handler(func=lambda message: message.text == '🙏🙏 Молитва х10')
def pray10_button(message):
        user_id = message.from_user.id
        user_pray = GenshinPray(user_id)
        results = user_pray.pray_10()
        all_results = "Результаты 10 молитв:\n\n" + "\n".join(results)
        bot.send_message(message.chat.id, all_results)

@bot.message_handler(func=lambda message: message.text == '🎒 Инвентарь')
def inventory_button(message):
    user_id = message.from_user.id
    user_pray = GenshinPray(user_id)
    inv = user_pray.inventory

    def format_inventory_section(items_dict, section_name):
        if not items_dict:
            return f"{section_name}:\nПока нет\n"
        result = f"{section_name}:\n"
        for item, count in items_dict.items():
            result += item
            if count > 1:
                result += f" x{count}"
            result += "\n"
        return result

    response = f""" Инвентарь пользователя:
{format_inventory_section(inv['5_star_chars'], '5⭐ персонажи')}
{format_inventory_section(inv['4_star_chars'], '4⭐ персонажи')}
{format_inventory_section(inv['weapons'], 'Оружие')}"""
    bot.send_message(message.chat.id, response)

@bot.message_handler(func=lambda message: message.text == '📊 Статистика')
def pity_button(message):
    user_id = message.from_user.id
    user_pray = GenshinPray(user_id)
    response = f"""📊 Статистика круток:
5⭐: {user_pray.pity_5}/90 {'(ГАРАНТ!)' if user_pray.guaranteed_5 else ''}
4⭐: {user_pray.pity_4}/10
Всего молитв: {user_pray.pray_count}
Текущий баннер: {user_pray.current_banner}"""
    bot.send_message(message.chat.id, response)


@bot.message_handler(func=lambda message: message.text == '🎪 Сменить баннер')
def banner_button(message):
    bot.send_message(message.chat.id,
                     "Доступные баннеры:\n"
                     "1. Нефер\n"
                     "2. Фурина\n\n"
                     "Используйте: /banner <название>\n\n"
                     "Например: /banner Фурина")


@bot.message_handler(func=lambda message: message.text == '🔄 Сбросить прогресс')
def reset_button(message):
    user_id = message.from_user.id
    if user_id in users_data:
        del users_data[user_id]
    bot.send_message(message.chat.id, "✅ Прогресс сброшен! Начните заново.", reply_markup=create_main_keyboard())


# команды без клавиатуры


@bot.message_handler(commands=['start'])
def start(message):
    bot.send_message(message.chat.id,
                     "🎮 Добро пожаловать в Симулятор молитв!\n\n"
                     "Используйте кнопки ниже для управления ботом:\n\n"
                     "Ты можешь сразу увидеть результат 10ти молитв с помощью кнопки на клавиатуре, а можешь"
                     " использовать комнаду /pray10, чтобы тебе приходили сообщения по одному\n\n"
                     "Нынешний баннер - Нефер",
                     reply_markup=create_main_keyboard())

@bot.message_handler(commands=['help'])
def help1(message):
    user_id = message.from_user.id
    user_banner = GenshinPray(user_id)
    result = user_banner.help_1()
    bot.send_message(message.chat.id, result)

@bot.message_handler(commands=['pray'])
def pray(message):
        user_id = message.from_user.id
        user_pray = GenshinPray(user_id)
        result = user_pray.pray_single()
        bot.send_message(message.chat.id, result)

@bot.message_handler(commands=['pray10'])
def pray10(message):
        user_id = message.from_user.id
        user_pray = GenshinPray(user_id)
        results = user_pray.pray_10()
        for i, result in enumerate(results):
          bot.send_message(message.chat.id, result)
          if i < len(results) - 1:
            import time
            time.sleep(0.5)


@bot.message_handler(commands=['banner'])
def banner(message):
        user_id = message.from_user.id
        user_pray = GenshinPray(user_id)
        command_parts = message.text.split()
        if len(command_parts) < 2:
            bot.send_message(message.chat.id,
                             " Доступные баннеры:\n"
                             "1. Нефер\n"
                             "2. Фурина\n\n"
                             "Используйте: /banner <название>")
            return
        banner_name = command_parts[1]
        result = user_pray.switch_banner(banner_name)
        bot.send_message(message.chat.id, result)


@bot.message_handler(commands=['inventory'])
def inventory_button(message):
    user_id = message.from_user.id
    user_pray = GenshinPray(user_id)
    inv = user_pray.inventory

    def format_inventory_section(items_dict, section_name):
        if not items_dict:
            return f"{section_name}:\nПока нет\n"
        result = f"{section_name}:\n"
        for item, count in items_dict.items():
            result += item
            if count > 1:
                result += f" x{count}"
            result += "\n"
        return result

@bot.message_handler(commands=['pity'])
def pity_button(message):
    user_id = message.from_user.id
    user_pray = GenshinPray(user_id)
    response = f"""📊 Статистика круток:
5⭐: {user_pray.pity_5}/90 {'(ГАРАНТ!)' if user_pray.guaranteed_5 else ''}
4⭐: {user_pray.pity_4}/10
Всего молитв: {user_pray.pray_count}
Текущий баннер: {user_pray.current_banner}"""
    bot.send_message(message.chat.id, response)

@bot.message_handler(commands=['reset'])
def reset_button(message):
    user_id = message.from_user.id
    if user_id in users_data:
        del users_data[user_id]
    bot.send_message(message.chat.id, "✅ Прогресс сброшен! Начните заново.", reply_markup=create_main_keyboard())

bot.polling(none_stop=True)





