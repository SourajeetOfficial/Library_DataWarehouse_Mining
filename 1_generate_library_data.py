import pandas as pd
import numpy as np
from faker import Faker
from datetime import datetime, timedelta
import random

fake = Faker()
random.seed(42)
np.random.seed(42)

print("Generating Library Data Warehouse Sample Data...")

# 1. Generate Books Dimension
print("\n1. Generating Books...")
categories = ['Fiction', 'Science', 'History', 'Technology', 'Children', 'Mystery']
books_data = []

for i in range(1, 51):
    books_data.append({
        'book_id': i,
        'title': fake.catch_phrase(),
        'author': fake.name(),
        'category': random.choice(categories),
        'publication_year': random.randint(2000, 2024),
        'isbn': fake.isbn13(),
        'total_copies': random.randint(2, 5)
    })

df_books = pd.DataFrame(books_data)

# 2. Generate Members Dimension
print("2. Generating Members...")
age_groups = ['Child (5-12)', 'Teen (13-17)', 'Adult (18-35)', 'Middle Age (36-55)', 'Senior (56+)']
membership_types = ['Basic', 'Premium', 'Student', 'Senior']
locations = ['Downtown', 'Suburb North', 'Suburb South', 'Suburb East', 'Suburb West']

members_data = []
for i in range(1, 101):
    members_data.append({
        'member_id': i,
        'member_name': fake.name(),
        'age_group': random.choice(age_groups),
        'membership_type': random.choice(membership_types),
        'location': random.choice(locations),
        'registration_date': fake.date_between(start_date='-5y', end_date='today')
    })

df_members = pd.DataFrame(members_data)

# 3. Generate Librarians Dimension
print("3. Generating Librarians...")
shifts = ['Morning', 'Afternoon', 'Evening']
librarians_data = []

for i in range(1, 11):
    librarians_data.append({
        'librarian_id': i,
        'librarian_name': fake.name(),
        'shift': random.choice(shifts),
        'experience_years': random.randint(1, 15)
    })

df_librarians = pd.DataFrame(librarians_data)

# 4. Generate Date Dimension
print("4. Generating Date Dimension...")
start_date = datetime(2023, 1, 1)
end_date = datetime(2024, 12, 31)
date_range = pd.date_range(start=start_date, end=end_date, freq='D')

dates_data = []
for date in date_range:
    dates_data.append({
        'date_id': int(date.strftime('%Y%m%d')),
        'full_date': date,
        'day': date.day,
        'month': date.month,
        'month_name': date.strftime('%B'),
        'quarter': (date.month - 1) // 3 + 1,
        'year': date.year,
        'day_of_week': date.strftime('%A'),
        'is_weekend': 1 if date.weekday() >= 5 else 0
    })

df_dates = pd.DataFrame(dates_data)

# 5. Generate Circulation Fact Table
print("5. Generating Circulation Records...")
circulation_data = []

for i in range(1, 501):
    borrow_date = fake.date_between(start_date='-2y', end_date='today')
    days_borrowed = random.randint(1, 45)
    return_date = borrow_date + timedelta(days=days_borrowed)
    
    # Due date is typically 14 days
    due_date = borrow_date + timedelta(days=14)
    is_late = 1 if days_borrowed > 14 else 0
    late_days = max(0, days_borrowed - 14)
    late_fees = late_days * 0.5  # $0.50 per day
    
    circulation_data.append({
        'circulation_id': i,
        'book_id': random.randint(1, 50),
        'member_id': random.randint(1, 100),
        'librarian_id': random.randint(1, 10),
        'borrow_date': borrow_date,
        'due_date': due_date,
        'return_date': return_date,
        'date_id': int(borrow_date.strftime('%Y%m%d')),
        'days_borrowed': days_borrowed,
        'renewal_count': random.randint(0, 2),
        'is_late': is_late,
        'late_days': late_days,
        'late_fees': round(late_fees, 2)
    })

df_circulation = pd.DataFrame(circulation_data)

import os

# 6. Save all data to CSV files
print("\n6. Saving data to CSV files...")

# Create a folder for outputs
output_folder = "library_data"
os.makedirs(output_folder, exist_ok=True)

# Save CSVs inside the folder
df_books.to_csv(os.path.join(output_folder, 'books_dim.csv'), index=False)
df_members.to_csv(os.path.join(output_folder, 'members_dim.csv'), index=False)
df_librarians.to_csv(os.path.join(output_folder, 'librarians_dim.csv'), index=False)
df_dates.to_csv(os.path.join(output_folder, 'date_dim.csv'), index=False)
df_circulation.to_csv(os.path.join(output_folder, 'circulation_fact.csv'), index=False)

print("\n✅ Data generation complete!")
print(f"\n📊 Summary:")
print(f"   - Books: {len(df_books)} records")
print(f"   - Members: {len(df_members)} records")
print(f"   - Librarians: {len(df_librarians)} records")
print(f"   - Dates: {len(df_dates)} records")
print(f"   - Circulation: {len(df_circulation)} records")
print(f"\n📁 Files created in '{output_folder}/':")
print("   - books_dim.csv")
print("   - members_dim.csv")
print("   - librarians_dim.csv")
print("   - date_dim.csv")
print("   - circulation_fact.csv")
