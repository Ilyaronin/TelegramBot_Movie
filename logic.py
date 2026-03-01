import sqlite3


class DatabaseManager:
    def __init__(self, db_path: str):
        self.db_path = db_path
    
    def get_connection(self):
        return sqlite3.connect(self.db_path)
    
    def init_db(self):
        #Инициализация базы данных и создание таблицы избранного
        with self.get_connection() as con:
            cur = con.cursor()
            cur.execute('''
                CREATE TABLE IF NOT EXISTS favorites (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    movie_id INTEGER NOT NULL,
                    added_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE(user_id, movie_id)
                )
            ''')
            con.commit()
    
    def add_to_favorites(self, user_id, movie_id):
        #Добавление фильма в избранное
        try:
            with self.get_connection() as con:
                cur = con.cursor()
                cur.execute(
                    "INSERT INTO favorites (user_id, movie_id) VALUES (?, ?)", 
                    (user_id, movie_id)
                )
                con.commit()
            return "added"
        except sqlite3.IntegrityError:
            return "exists"
    
    def get_user_favorites(self, user_id):
        #Получение списка избранных фильмов пользователя
        with self.get_connection() as con:
            cur = con.cursor()
            cur.execute('''
                SELECT m.* FROM movies m
                JOIN favorites f ON m.id = f.movie_id
                WHERE f.user_id = ?
                ORDER BY f.added_date DESC
            ''', (user_id,))
            
            favorites = cur.fetchall()
            
        return [self._movie_to_dict(movie) for movie in favorites]
    
    def get_random_movie(self):
        #Получение случайного фильма
        with self.get_connection() as con:
            cur = con.cursor()
            cur.execute("SELECT * FROM movies ORDER BY RANDOM() LIMIT 1")
            movie = cur.fetchone()
            
        return self._movie_to_dict(movie) 
    
    def search_movie_by_title(self, title):
        #Поиск фильма по названию
        with self.get_connection() as con:
            cur = con.cursor()
            cur.execute(
                "SELECT * FROM movies WHERE LOWER(title) = ?", 
                (title.lower(),)
            )
            movie = cur.fetchone()
            
        return self._movie_to_dict(movie) 
    
    def get_stats(self):
        #Получение статистики
        with self.get_connection() as con:
            cur = con.cursor()
            
            # Общее количество фильмов
            cur.execute("SELECT COUNT(*) FROM movies")
            total_movies = cur.fetchone()[0]

            cur.execute("SELECT COUNT(*) FROM genres")
            total_genres = cur.fetchone()[0]

            cur.execute("SELECT COUNT(*) FROM movies WHERE vote_average > 5")
            rating1 = cur.fetchone()[0]
    
        return {
            'total_movies': total_movies,
            'total_genres' : total_genres,
            'movie>5' : rating1
            }
    
    def _movie_to_dict(self, movie_row: tuple):
        
        if not movie_row:
            return None
        
        # Обработка overview (индекс 8) - может быть None
        overview = movie_row[8]
        if overview is None:
            overview_text = "Описание отсутствует"
        elif len(overview) > 100:
            overview_text = overview[:100] + "..."
        else:
            overview_text = overview
        
        return {
            'id': movie_row[0],
            'title': movie_row[1] if movie_row[1] else "Без названия",
            'year': movie_row[4] if movie_row[4] else "Неизвестно",
            'rating': movie_row[5] if movie_row[5] else "Нет рейтинга",
            'overview': overview_text
        }


class MovieBot:
    #Класс для логики бота
    
    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager
    
    def add_to_favorites(self, user_id, movie_id):
        return self.db.add_to_favorites(user_id, movie_id)
    
    def get_user_favorites(self, user_id):
        return self.db.get_user_favorites(user_id)
    
    def get_random_movie(self):
        return self.db.get_random_movie()
    
    def search_movie_by_title(self, title):
        return self.db.search_movie_by_title(title)
    
    def get_stats(self):
        return self.db.get_stats()
