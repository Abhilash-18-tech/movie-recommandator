import sqlite3
import hashlib
import os
import secrets
from datetime import datetime
import logging

# Configure logging for database operations
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Determine the absolute path for the SQLite database
# We'll store it in the data folder of the project root
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DATA_DIR = os.path.join(PROJECT_ROOT, "data")
DB_PATH = os.path.join(DATA_DIR, "movie_app.db")

def _get_connection():
    """
    Helper function to establish a connection to the SQLite database.
    Enables foreign keys and uses row_factory for dictionary-like row access.
    """
    try:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row  # Return rows as dictionaries
        conn.execute("PRAGMA foreign_keys = ON") # Enforce foreign key constraints
        return conn
    except sqlite3.Error as e:
        logger.error(f"Database connection error: {e}")
        raise

def _hash_password(password: str, salt: bytes = None) -> str:
    """
    Hashes a password securely using the scrypt algorithm.
    Returns a string in the format "salt_hex:hash_hex".
    """
    if salt is None:
        salt = secrets.token_bytes(16)
    
    # Use scrypt for secure password hashing (standard library in Python 3.6+)
    key = hashlib.scrypt(
        password.encode('utf-8'),
        salt=salt,
        n=16384,
        r=8,
        p=1,
        maxmem=0
    )
    # Store salt and key together
    return f"{salt.hex()}:{key.hex()}"

def _verify_password(password: str, password_hash: str) -> bool:
    """
    Verifies a plain text password against a stored secure hash.
    """
    try:
        salt_hex, key_hex = password_hash.split(':')
        salt = bytes.fromhex(salt_hex)
        key = bytes.fromhex(key_hex)
        
        # Re-hash the input password with the stored salt
        new_key = hashlib.scrypt(
            password.encode('utf-8'),
            salt=salt,
            n=16384,
            r=8,
            p=1,
            maxmem=0
        )
        # Use constant time comparison to prevent timing attacks
        return secrets.compare_digest(key, new_key)
    except Exception as e:
        logger.error(f"Password verification error: {e}")
        return False

def create_database():
    """
    Creates the required database tables if they do not exist.
    """
    # Ensure the directory exists
    os.makedirs(DATA_DIR, exist_ok=True)
    
    users_table = """
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """
    
    ratings_table = """
    CREATE TABLE IF NOT EXISTS user_ratings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        movie_id INTEGER NOT NULL,
        rating REAL NOT NULL CHECK(rating >= 0.5 AND rating <= 5.0),
        rated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE,
        UNIQUE (user_id, movie_id) -- A user can rate a specific movie only once
    );
    """
    
    favorites_table = """
    CREATE TABLE IF NOT EXISTS user_favorites (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        movie_id INTEGER NOT NULL,
        added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE,
        UNIQUE (user_id, movie_id) -- A user can favorite a specific movie only once
    );
    """
    
    try:
        with _get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(users_table)
            cursor.execute(ratings_table)
            cursor.execute(favorites_table)
            conn.commit()
            logger.info("Database and tables initialized successfully.")
    except sqlite3.Error as e:
        logger.error(f"Failed to create database tables: {e}")
        raise

def register_user(username, email, password):
    """
    Registers a new user in the database with a securely hashed password.
    Returns the user ID if successful, or None if the username/email already exists.
    """
    password_hash = _hash_password(password)
    
    try:
        with _get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)",
                (username, email, password_hash)
            )
            conn.commit()
            logger.info(f"User '{username}' registered successfully.")
            return cursor.lastrowid
    except sqlite3.IntegrityError:
        logger.warning(f"Registration failed: Username '{username}' or email '{email}' already exists.")
        return None
    except sqlite3.Error as e:
        logger.error(f"Database error during user registration: {e}")
        return None

def login_user(username, password):
    """
    Authenticates a user based on their username and password.
    Returns the user record (as dict) if successful, or None if authentication fails.
    """
    try:
        with _get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
            user = cursor.fetchone()
            
            if user and _verify_password(password, user['password_hash']):
                logger.info(f"User '{username}' logged in successfully.")
                return dict(user)
            
            logger.warning(f"Failed login attempt for username '{username}'.")
            return None
    except sqlite3.Error as e:
        logger.error(f"Database error during login: {e}")
        return None

def save_rating(user_id, movie_id, rating):
    """
    Saves a rating for a movie by a user.
    If the rating already exists, it updates the existing rating.
    """
    try:
        with _get_connection() as conn:
            cursor = conn.cursor()
            # Upsert behavior: If user_id and movie_id already exist, update the rating.
            cursor.execute(
                """
                INSERT INTO user_ratings (user_id, movie_id, rating) 
                VALUES (?, ?, ?)
                ON CONFLICT(user_id, movie_id) DO UPDATE SET 
                    rating=excluded.rating,
                    rated_at=CURRENT_TIMESTAMP
                """,
                (user_id, movie_id, rating)
            )
            conn.commit()
            logger.info(f"Rating {rating} saved for movie_id {movie_id} by user_id {user_id}.")
            return True
    except sqlite3.Error as e:
        logger.error(f"Failed to save rating: {e}")
        return False

def get_user_ratings(user_id):
    """
    Retrieves all movie ratings submitted by a specific user.
    Returns a list of dictionaries containing movie_id and rating.
    """
    try:
        with _get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT movie_id, rating, rated_at FROM user_ratings WHERE user_id = ? ORDER BY rated_at DESC", 
                (user_id,)
            )
            ratings = [dict(row) for row in cursor.fetchall()]
            return ratings
    except sqlite3.Error as e:
        logger.error(f"Failed to fetch user ratings: {e}")
        return []

def add_to_favorites(user_id, movie_id):
    """
    Adds a movie to a user's favorites list.
    If the movie is already in favorites, ignores the request.
    """
    try:
        with _get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO user_favorites (user_id, movie_id) 
                VALUES (?, ?)
                ON CONFLICT(user_id, movie_id) DO NOTHING
                """,
                (user_id, movie_id)
            )
            conn.commit()
            logger.info(f"Movie {movie_id} added to favorites for user_id {user_id}.")
            return True
    except sqlite3.Error as e:
        logger.error(f"Failed to add to favorites: {e}")
        return False

def get_user_favorites(user_id):
    """
    Retrieves all favorite movies for a specific user.
    Returns a list of movie IDs.
    """
    try:
        with _get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT movie_id, added_at FROM user_favorites WHERE user_id = ? ORDER BY added_at DESC", 
                (user_id,)
            )
            favorites = [dict(row) for row in cursor.fetchall()]
            return favorites
    except sqlite3.Error as e:
        logger.error(f"Failed to fetch user favorites: {e}")
        return []

if __name__ == "__main__":
    # Test block to verify initialization
    logger.info("Initializing database...")
    create_database()
