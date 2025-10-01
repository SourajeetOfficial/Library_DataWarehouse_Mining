import sqlite3
import pandas as pd
import os

print("Creating Library Data Warehouse...")

# === Create output folder for database ===
db_folder = "library_db"
os.makedirs(db_folder, exist_ok=True)

# Path for SQLite DB file
db_path = os.path.join(db_folder, "library_warehouse.db")

# Connect to SQLite database (creates if doesn't exist)
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

print("\n1. Creating Star Schema Tables...")

# Drop tables if they exist (for clean setup)
cursor.execute("DROP TABLE IF EXISTS circulation_fact")
cursor.execute("DROP TABLE IF EXISTS books_dim")
cursor.execute("DROP TABLE IF EXISTS members_dim")
cursor.execute("DROP TABLE IF EXISTS librarians_dim")
cursor.execute("DROP TABLE IF EXISTS date_dim")

# Create Books Dimension Table
print("   - Creating books_dim table...")
cursor.execute('''
CREATE TABLE books_dim (
    book_id INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    author TEXT NOT NULL,
    category TEXT NOT NULL,
    publication_year INTEGER,
    isbn TEXT,
    total_copies INTEGER
)
''')

# Create Members Dimension Table
print("   - Creating members_dim table...")
cursor.execute('''
CREATE TABLE members_dim (
    member_id INTEGER PRIMARY KEY,
    member_name TEXT NOT NULL,
    age_group TEXT,
    membership_type TEXT,
    location TEXT,
    registration_date DATE
)
''')

# Create Librarians Dimension Table
print("   - Creating librarians_dim table...")
cursor.execute('''
CREATE TABLE librarians_dim (
    librarian_id INTEGER PRIMARY KEY,
    librarian_name TEXT NOT NULL,
    shift TEXT,
    experience_years INTEGER
)
''')

# Create Date Dimension Table
print("   - Creating date_dim table...")
cursor.execute('''
CREATE TABLE date_dim (
    date_id INTEGER PRIMARY KEY,
    full_date DATE NOT NULL,
    day INTEGER,
    month INTEGER,
    month_name TEXT,
    quarter INTEGER,
    year INTEGER,
    day_of_week TEXT,
    is_weekend INTEGER
)
''')

# Create Circulation Fact Table
print("   - Creating circulation_fact table...")
cursor.execute('''
CREATE TABLE circulation_fact (
    circulation_id INTEGER PRIMARY KEY,
    book_id INTEGER,
    member_id INTEGER,
    librarian_id INTEGER,
    borrow_date DATE,
    due_date DATE,
    return_date DATE,
    date_id INTEGER,
    days_borrowed INTEGER,
    renewal_count INTEGER,
    is_late INTEGER,
    late_days INTEGER,
    late_fees REAL,
    FOREIGN KEY (book_id) REFERENCES books_dim(book_id),
    FOREIGN KEY (member_id) REFERENCES members_dim(member_id),
    FOREIGN KEY (librarian_id) REFERENCES librarians_dim(librarian_id),
    FOREIGN KEY (date_id) REFERENCES date_dim(date_id)
)
''')

print("\n2. Loading data from CSV files into tables...")

# === Assuming your CSVs are in a folder called 'library_data' ===
csv_folder = "library_data"

# Load Books
print("   - Loading books...")
df_books = pd.read_csv(os.path.join(csv_folder, 'books_dim.csv'))
df_books.to_sql('books_dim', conn, if_exists='append', index=False)

# Load Members
print("   - Loading members...")
df_members = pd.read_csv(os.path.join(csv_folder, 'members_dim.csv'))
df_members.to_sql('members_dim', conn, if_exists='append', index=False)

# Load Librarians
print("   - Loading librarians...")
df_librarians = pd.read_csv(os.path.join(csv_folder, 'librarians_dim.csv'))
df_librarians.to_sql('librarians_dim', conn, if_exists='append', index=False)

# Load Dates
print("   - Loading dates...")
df_dates = pd.read_csv(os.path.join(csv_folder, 'date_dim.csv'))
df_dates.to_sql('date_dim', conn, if_exists='append', index=False)

# Load Circulation
print("   - Loading circulation records...")
df_circulation = pd.read_csv(os.path.join(csv_folder, 'circulation_fact.csv'))
df_circulation.to_sql('circulation_fact', conn, if_exists='append', index=False)

print("\n3. Creating indexes for better query performance...")
cursor.execute("CREATE INDEX idx_circulation_book ON circulation_fact(book_id)")
cursor.execute("CREATE INDEX idx_circulation_member ON circulation_fact(member_id)")
cursor.execute("CREATE INDEX idx_circulation_date ON circulation_fact(date_id)")
cursor.execute("CREATE INDEX idx_books_category ON books_dim(category)")

conn.commit()

# Verify data loaded
print("\n4. Verifying data load...")
cursor.execute("SELECT COUNT(*) FROM books_dim")
books_count = cursor.fetchone()[0]

cursor.execute("SELECT COUNT(*) FROM members_dim")
members_count = cursor.fetchone()[0]

cursor.execute("SELECT COUNT(*) FROM librarians_dim")
librarians_count = cursor.fetchone()[0]

cursor.execute("SELECT COUNT(*) FROM date_dim")
dates_count = cursor.fetchone()[0]

cursor.execute("SELECT COUNT(*) FROM circulation_fact")
circulation_count = cursor.fetchone()[0]

print(f"\n✅ Data Warehouse Created Successfully!")
print(f"\n📊 Records in Database:")
print(f"   - Books: {books_count}")
print(f"   - Members: {members_count}")
print(f"   - Librarians: {librarians_count}")
print(f"   - Dates: {dates_count}")
print(f"   - Circulation: {circulation_count}")

print(f"\n📁 Database file created: {db_path}")
print(f"\n🎯 Star Schema Structure:")
print(f"   FACT TABLE: circulation_fact")
print(f"   DIMENSIONS: books_dim, members_dim, librarians_dim, date_dim")

conn.close()
