import json
import os
import csv

# File where all data is saved
DATA_FILE = "bookboxd_data.json"
CSV_FILE = "ratings.csv"

# Represents a book in the system
class Book:
    def __init__(self, title, author, added_by):
        self.title = title
        self.author = author
        self.added_by = added_by

    def to_dict(self):
        return {
            "title": self.title,
            "author": self.author,
            "added_by": self.added_by
        }

# Represents a review made by a user
class Review:
    def __init__(self, book_title, rating, text):
        self.book_title = book_title
        self.rating = rating
        self.text = text

    def to_dict(self):
        return {
            "book_title": self.book_title,
            "rating": self.rating,
            "text": self.text
        }

# Represents a user
class User:
    def __init__(self, username):
        self.username = username
        self.reviews = []

    def add_review(self, review):
        self.reviews.append(review)

    def to_dict(self):
        return {
            "username": self.username,
            "reviews": [r.to_dict() for r in self.reviews]
        }

# Main app
class BookBoxd:
    def __init__(self):
        self.users = {}
        self.books = {}
        self.load_data()

    # Load saved data from JSON
    def load_data(self):
        if not os.path.exists(DATA_FILE):
            return
        with open(DATA_FILE, "r") as file:
            data = json.load(file)
        for title, book_data in data.get("books", {}).items():
            self.books[title] = Book(
                book_data["title"],
                book_data["author"],
                book_data["added_by"]
            )
        for username, user_data in data.get("users", {}).items():
            user = User(username)
            for r in user_data["reviews"]:
                review = Review(r["book_title"], r["rating"], r["text"])
                user.add_review(review)
            self.users[username] = user

    # Save data to JSON
    def save_data(self):
        data = {
            "books": {title: book.to_dict() for title, book in self.books.items()},
            "users": {username: user.to_dict() for username, user in self.users.items()}
        }
        with open(DATA_FILE, "w") as file:
            json.dump(data, file, indent=4)

    # Create a new user
    def create_user(self):
        username = input("Enter username: ")
        if username in self.users:
            print("User already exists.")
            return
        self.users[username] = User(username)
        self.save_data()
        print("User created.")

    # Add a book
    def add_book(self):
        username = input("Enter your username: ")
        if username not in self.users:
            print("User not found. Make a user first.")
            return
        title = input("Book title: ")
        if title in self.books:
            print("Book already exists.")
            return
        author = input("Author: ")
        self.books[title] = Book(title, author, username)
        self.save_data()
        print("Book added.")

    # Add a review
    def review_book(self):
        username = input("Username: ")
        if username not in self.users:
            print("User not found.")
            return
        title = input("Book title: ")
        if title not in self.books:
            print("Book not found.")
            return
        try:
            rating = float(input("Rating (0–5): "))
            if rating < 0 or rating > 5:
                raise ValueError
        except ValueError:
            print("Invalid rating.")
            return
        text = input("Write your review: ")
        review = Review(title, rating, text)
        self.users[username].add_review(review)
        self.save_data()
        print("Review added.")

        # Append to CSV for analysis
        file_exists = os.path.isfile(CSV_FILE)
        with open(CSV_FILE, "a", newline="") as f:
            writer = csv.writer(f)
            if not file_exists:
                writer.writerow(["user_id", "book_id", "rating"])
            writer.writerow([username, title, rating])

    # View a user's profile
    def view_profile(self):
        username = input("Username: ")
        if username not in self.users:
            print("User not found.")
            return
        user = self.users[username]
        print(f"\n📖 {username}'s Profile")
        print("-" * 30)
        if not user.reviews:
            print("No reviews yet.")
            return
        for r in user.reviews:
            print(f"{r.book_title} — {r.rating}/5")
            print(f"  \"{r.text}\"")

    # Main menu
    def menu(self):
        while True:
            print("\n📚 Welcome to Bookboxd")
            print("1. Create user")
            print("2. Add book")
            print("3. Review book")
            print("4. View profile")
            print("5. Exit")
            choice = input("Choose an option: ")
            if choice == "1":
                self.create_user()
            elif choice == "2":
                self.add_book()
            elif choice == "3":
                self.review_book()
            elif choice == "4":
                self.view_profile()
            elif choice == "5":
                print("Goodbye!")
                break
            else:
                print("Invalid choice.")

# Run the app
if __name__ == "__main__":
    app = BookBoxd()
    app.menu()
