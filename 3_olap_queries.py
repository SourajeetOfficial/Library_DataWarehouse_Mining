import sqlite3
import pandas as pd
import os

print("=" * 80)
print("LIBRARY DATA WAREHOUSE - OLAP OPERATIONS")
print("=" * 80)

# === Create results folder ===
results_folder = "olap_results"
os.makedirs(results_folder, exist_ok=True)

# Connect to database (kept in library_db/)
db_path = os.path.join("library_db", "library_warehouse.db")
conn = sqlite3.connect(db_path)

# ============================================================================ 
# 1. SLICE Operation - Single dimension fixed 
# ============================================================================ 
print("\n" + "=" * 80)
print("1. SLICE OPERATION - View data for 'Fiction' category only")
print("=" * 80)

query_slice = """
SELECT 
    b.category,
    COUNT(c.circulation_id) as total_circulations,
    SUM(c.days_borrowed) as total_days,
    AVG(c.days_borrowed) as avg_days_borrowed,
    SUM(c.late_fees) as total_late_fees
FROM circulation_fact c
JOIN books_dim b ON c.book_id = b.book_id
WHERE b.category = 'Fiction'
GROUP BY b.category
"""
df_slice = pd.read_sql_query(query_slice, conn)
print(df_slice.to_string(index=False))

# ============================================================================ 
# 2. DICE Operation - Multiple dimensions fixed 
# ============================================================================ 
print("\n" + "=" * 80)
print("2. DICE OPERATION - Fiction books borrowed by Adult members in 2024")
print("=" * 80)

query_dice = """
SELECT 
    b.category,
    m.age_group,
    d.year,
    COUNT(c.circulation_id) as total_circulations,
    AVG(c.days_borrowed) as avg_days_borrowed,
    SUM(c.late_fees) as total_late_fees
FROM circulation_fact c
JOIN books_dim b ON c.book_id = b.book_id
JOIN members_dim m ON c.member_id = m.member_id
JOIN date_dim d ON c.date_id = d.date_id
WHERE b.category = 'Fiction' 
    AND m.age_group = 'Adult (18-35)'
    AND d.year = 2024
GROUP BY b.category, m.age_group, d.year
"""
df_dice = pd.read_sql_query(query_dice, conn)
print(df_dice.to_string(index=False))

# ============================================================================ 
# 3. ROLL-UP Operation 
# ============================================================================ 
print("\n" + "=" * 80)
print("3. ROLL-UP OPERATION - From Month to Quarter to Year")
print("=" * 80)

query_rollup = """
SELECT 
    d.year,
    d.quarter,
    d.month_name,
    COUNT(c.circulation_id) as total_circulations,
    SUM(c.late_fees) as total_late_fees
FROM circulation_fact c
JOIN date_dim d ON c.date_id = d.date_id
GROUP BY d.year, d.quarter, d.month_name

UNION ALL

SELECT 
    d.year,
    d.quarter,
    'QUARTER TOTAL' as month_name,
    COUNT(c.circulation_id) as total_circulations,
    SUM(c.late_fees) as total_late_fees
FROM circulation_fact c
JOIN date_dim d ON c.date_id = d.date_id
GROUP BY d.year, d.quarter

UNION ALL

SELECT 
    d.year,
    NULL as quarter,
    'YEAR TOTAL' as month_name,
    COUNT(c.circulation_id) as total_circulations,
    SUM(c.late_fees) as total_late_fees
FROM circulation_fact c
JOIN date_dim d ON c.date_id = d.date_id
GROUP BY d.year

ORDER BY 1, 2, 3
"""
df_rollup = pd.read_sql_query(query_rollup, conn)
print(df_rollup.head(20).to_string(index=False))
print("\n... (showing first 20 rows)")

# ============================================================================ 
# 4. DRILL-DOWN Operation 
# ============================================================================ 
print("\n" + "=" * 80)
print("4. DRILL-DOWN OPERATION - Category → Books → Individual Circulations")
print("=" * 80)

print("\nLevel 1: BY CATEGORY")
query_drilldown_1 = """
SELECT 
    b.category,
    COUNT(c.circulation_id) as total_circulations,
    ROUND(AVG(c.days_borrowed), 2) as avg_days_borrowed
FROM circulation_fact c
JOIN books_dim b ON c.book_id = b.book_id
GROUP BY b.category
ORDER BY total_circulations DESC
"""
df_dd1 = pd.read_sql_query(query_drilldown_1, conn)
print(df_dd1.to_string(index=False))

print("\nLevel 2: DRILL-DOWN INTO 'Fiction' - By Individual Books")
query_drilldown_2 = """
SELECT 
    b.title,
    b.author,
    COUNT(c.circulation_id) as times_borrowed,
    ROUND(AVG(c.days_borrowed), 2) as avg_days
FROM circulation_fact c
JOIN books_dim b ON c.book_id = b.book_id
WHERE b.category = 'Fiction'
GROUP BY b.book_id, b.title, b.author
ORDER BY times_borrowed DESC
LIMIT 10
"""
df_dd2 = pd.read_sql_query(query_drilldown_2, conn)
print(df_dd2.to_string(index=False))

# ============================================================================ 
# 5. PIVOT Operation 
# ============================================================================ 
print("\n" + "=" * 80)
print("5. PIVOT OPERATION - Circulation Count by Category and Age Group")
print("=" * 80)

query_pivot = """
SELECT 
    b.category,
    SUM(CASE WHEN m.age_group = 'Child (5-12)' THEN 1 ELSE 0 END) as Child,
    SUM(CASE WHEN m.age_group = 'Teen (13-17)' THEN 1 ELSE 0 END) as Teen,
    SUM(CASE WHEN m.age_group = 'Adult (18-35)' THEN 1 ELSE 0 END) as Adult,
    SUM(CASE WHEN m.age_group = 'Middle Age (36-55)' THEN 1 ELSE 0 END) as Middle_Age,
    SUM(CASE WHEN m.age_group = 'Senior (56+)' THEN 1 ELSE 0 END) as Senior,
    COUNT(*) as Total
FROM circulation_fact c
JOIN books_dim b ON c.book_id = b.book_id
JOIN members_dim m ON c.member_id = m.member_id
GROUP BY b.category
ORDER BY Total DESC
"""
df_pivot = pd.read_sql_query(query_pivot, conn)
print(df_pivot.to_string(index=False))

# ============================================================================ 
# 6. Additional Queries 
# ============================================================================ 
print("\n" + "=" * 80)
print("6. TOP 5 MEMBERS - Most Active Borrowers")
print("=" * 80)

query_top_members = """
SELECT 
    m.member_name,
    m.membership_type,
    m.location,
    COUNT(c.circulation_id) as books_borrowed,
    SUM(c.late_fees) as total_late_fees
FROM circulation_fact c
JOIN members_dim m ON c.member_id = m.member_id
GROUP BY c.member_id, m.member_name, m.membership_type, m.location
ORDER BY books_borrowed DESC
LIMIT 5
"""
df_top_members = pd.read_sql_query(query_top_members, conn)
print(df_top_members.to_string(index=False))

print("\n" + "=" * 80)
print("7. WEEKEND vs WEEKDAY CIRCULATION PATTERNS")
print("=" * 80)

query_weekend = """
SELECT 
    CASE WHEN d.is_weekend = 1 THEN 'Weekend' ELSE 'Weekday' END as day_type,
    COUNT(c.circulation_id) as total_circulations,
    ROUND(AVG(c.days_borrowed), 2) as avg_days_borrowed,
    SUM(c.late_fees) as total_late_fees
FROM circulation_fact c
JOIN date_dim d ON c.date_id = d.date_id
GROUP BY d.is_weekend
"""
df_weekend = pd.read_sql_query(query_weekend, conn)
print(df_weekend.to_string(index=False))

print("\n" + "=" * 80)
print("8. LATE RETURN ANALYSIS BY CATEGORY")
print("=" * 80)

query_late = """
SELECT 
    b.category,
    COUNT(c.circulation_id) as total_borrows,
    SUM(c.is_late) as late_returns,
    ROUND(100.0 * SUM(c.is_late) / COUNT(c.circulation_id), 2) as late_percentage,
    ROUND(AVG(c.late_days), 2) as avg_late_days,
    ROUND(SUM(c.late_fees), 2) as total_fees_collected
FROM circulation_fact c
JOIN books_dim b ON c.book_id = b.book_id
GROUP BY b.category
ORDER BY late_percentage DESC
"""
df_late = pd.read_sql_query(query_late, conn)
print(df_late.to_string(index=False))

# ============================================================================ 
# Save results into folder 
# ============================================================================ 
print("\n" + "=" * 80)
print("Saving OLAP results to CSV files...")
print("=" * 80)

df_slice.to_csv(os.path.join(results_folder, 'olap_1_slice.csv'), index=False)
df_dice.to_csv(os.path.join(results_folder, 'olap_2_dice.csv'), index=False)
df_rollup.to_csv(os.path.join(results_folder, 'olap_3_rollup.csv'), index=False)
df_dd1.to_csv(os.path.join(results_folder, 'olap_4_drilldown_category.csv'), index=False)
df_dd2.to_csv(os.path.join(results_folder, 'olap_4_drilldown_books.csv'), index=False)
df_pivot.to_csv(os.path.join(results_folder, 'olap_5_pivot.csv'), index=False)
df_top_members.to_csv(os.path.join(results_folder, 'olap_6_top_members.csv'), index=False)
df_weekend.to_csv(os.path.join(results_folder, 'olap_7_weekend_pattern.csv'), index=False)
df_late.to_csv(os.path.join(results_folder, 'olap_8_late_analysis.csv'), index=False)

print("\n✅ All OLAP queries executed successfully!")
print(f"📁 Results saved to folder: {results_folder}")


conn.close()
