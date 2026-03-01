import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton
import config
from logic import *

bot = telebot.TeleBot(config.TOKEN)
db_manager = DatabaseManager("movie.db")
movie_bot = MovieBot(db_manager)

# Инициализация базы данных
db_manager.init_db()

def main_markup():
    markup = ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add(KeyboardButton('/random'))
    markup.add(KeyboardButton('/about'))
    markup.add(KeyboardButton('/favorites'))
    markup.add(KeyboardButton('/stats'))
    return markup

@bot.callback_query_handler(func=lambda call: True)
def callback_query(call):
    if call.data.startswith("favorite_"):
        movie_id = int(call.data.split("_")[1])
        user_id = call.from_user.id
        
        result = movie_bot.add_to_favorites(user_id, movie_id)
        if result == "added":
            bot.answer_callback_query(call.id, "✅ Фильм добавлен в избранное!")
        elif result == "exists":
            bot.answer_callback_query(call.id, "⚠️ Этот фильм уже в избранном!")

@bot.message_handler(commands=['start'])
def send_welcome(message):
    bot.send_message(
        message.chat.id, 
        "🎬 Привет! Я бот, который поможет выбрать фильм для просмотра!", 
        reply_markup=main_markup()
    )

@bot.message_handler(commands=['random'])
def random_movie(message):
    movie = movie_bot.get_random_movie()
    if movie:
        send_movie_info(message, movie)
    else:
        bot.send_message(message.chat.id, "😕 В базе нет фильмов")

@bot.message_handler(commands=['about'])
def about(message):
    about_text = '''
ℹ️ О боте:

Этот бот помогает выбирать фильмы из базы данных.

База данных содержит информацию о фильмах:
• Название
• Год выпуска
• Обзор
• Рейтинг

Доступные команды:
/random - случайный фильм
/favorites - мои избранные фильмы
/about - информация о боте
/stats - статистика'''
    bot.send_message(message.chat.id, about_text)

@bot.message_handler(commands=['favorites'])
def show_favorites(message):
    user_id = message.from_user.id
    favorites = movie_bot.get_user_favorites(user_id)
    
    if not favorites:
        bot.send_message(message.chat.id, "📭 У вас пока нет избранных фильмов.")
        return
    
    count_text = f"📚 Ваши избранные фильмы ({len(favorites)}):\n"
    bot.send_message(message.chat.id, count_text)
    
    for movie in favorites:
        send_movie_info(message, movie, show_favorite_button=False)

@bot.message_handler(commands=['stats'])
def show_stats(message):
    stats = movie_bot.get_stats()
    
    stats_text = f"""
📊 Статистика бота:

🎬 Всего фильмов: {stats['total_movies']}
🏆 Всего жанров: {stats['total_genres']}
✨ Фильмов с рейтингом выше 5: {stats['movie>5']}
"""

    
    bot.send_message(message.chat.id, stats_text)

@bot.message_handler(func=lambda message: True)
def echo_message(message):
    movie = movie_bot.search_movie_by_title(message.text)
    if movie:
        bot.send_message(message.chat.id, "Конечно! Я знаю этот фильм😌")
        send_movie_info(message, movie)
    else:
        bot.send_message(message.chat.id, "Я не знаю этого фильма ")

def send_movie_info(message, movie, show_favorite_button=True):
    info = f"""
• Title of movie:   {movie['title']}
• Year:             {movie['year']}
• Overview:         {movie['overview']}
• Rating IMDB:      {movie['rating']}
"""
    if show_favorite_button:
        bot.send_message(
            message.chat.id, 
            info, 
            reply_markup=add_to_favorite_button(movie['id'])
        )
    else:
        bot.send_message(message.chat.id, info)

def add_to_favorite_button(movie_id):
    markup = InlineKeyboardMarkup()
    markup.row_width = 1
    markup.add(InlineKeyboardButton(
        "Добавить фильм в избранное 🌟", 
        callback_data=f'favorite_{movie_id}'
    ))
    return markup

if __name__ == "__main__":
    bot.infinity_polling()
