import sqlite3
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from mlxtend.frequent_patterns import apriori, association_rules
from mlxtend.preprocessing import TransactionEncoder
import warnings
warnings.filterwarnings('ignore')

import os

# ============================================================================
# Create folder for results
# ============================================================================
output_folder = "mining_results"
os.makedirs(output_folder, exist_ok=True)

print("=" * 80)
print("LIBRARY DATA WAREHOUSE - DATA MINING")
print("=" * 80)

# ============================================================================
# Connect to the correct database
# ============================================================================
db_path = os.path.join("library_db", "library_warehouse.db")
conn = sqlite3.connect(db_path)

# ============================================================================
# 1. ASSOCIATION RULE MINING - Which book categories are borrowed together?
# ============================================================================
print("\n" + "=" * 80)
print("1. ASSOCIATION RULE MINING - Book Categories Borrowed Together")
print("=" * 80)

query_transactions = """
SELECT 
    m.member_id,
    GROUP_CONCAT(b.category) as categories
FROM circulation_fact c
JOIN books_dim b ON c.book_id = b.book_id
JOIN members_dim m ON c.member_id = m.member_id
GROUP BY m.member_id
HAVING COUNT(DISTINCT c.circulation_id) >= 2
"""

df_trans = pd.read_sql_query(query_transactions, conn)

transactions = []
for categories in df_trans['categories']:
    transactions.append(list(set(categories.split(','))))

te = TransactionEncoder()
te_ary = te.fit(transactions).transform(transactions)
df_encoded = pd.DataFrame(te_ary, columns=te.columns_)

print("\nFinding frequent itemsets...")
frequent_itemsets = apriori(df_encoded, min_support=0.1, use_colnames=True)

if len(frequent_itemsets) > 0:
    print(f"Found {len(frequent_itemsets)} frequent itemsets")
    if len(frequent_itemsets[frequent_itemsets['support'] >= 0.1]) > 1:
        rules = association_rules(frequent_itemsets, metric="confidence", min_threshold=0.3)
        if len(rules) > 0:
            print("\n📊 TOP ASSOCIATION RULES:")
            print("-" * 80)
            rules_sorted = rules.sort_values('lift', ascending=False).head(10)
            for idx, row in rules_sorted.iterrows():
                antecedents = ', '.join(list(row['antecedents']))
                consequents = ', '.join(list(row['consequents']))
                print(f"\nRule: {antecedents} → {consequents}")
                print(f"  Support: {row['support']:.3f} | Confidence: {row['confidence']:.3f} | Lift: {row['lift']:.3f}")
            rules.to_csv(os.path.join(output_folder, 'mining_1_association_rules.csv'), index=False)
            print("\n✅ Association rules saved to CSV")
        else:
            print("No strong association rules found with current thresholds")
    else:
        print("Not enough frequent itemsets to generate rules")
else:
    print("No frequent itemsets found")

# ============================================================================
# 2. CLASSIFICATION - Predict Late Returns
# ============================================================================
print("\n" + "=" * 80)
print("2. CLASSIFICATION - Predict Late Returns")
print("=" * 80)

query_classification = """
SELECT 
    c.circulation_id,
    b.category,
    b.publication_year,
    m.age_group,
    m.membership_type,
    m.location,
    d.month,
    d.quarter,
    d.day_of_week,
    d.is_weekend,
    c.renewal_count,
    c.is_late
FROM circulation_fact c
JOIN books_dim b ON c.book_id = b.book_id
JOIN members_dim m ON c.member_id = m.member_id
JOIN date_dim d ON c.date_id = d.date_id
"""

df_class = pd.read_sql_query(query_classification, conn)
df_class_encoded = pd.get_dummies(df_class, columns=[
    'category', 'age_group', 'membership_type', 'location', 'day_of_week'
], drop_first=True)

X = df_class_encoded.drop(['circulation_id', 'is_late'], axis=1)
y = df_class_encoded['is_late']

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, random_state=42)

print(f"\nDataset split:")
print(f"  Training samples: {len(X_train)}")
print(f"  Testing samples: {len(X_test)}")
print(f"  Late returns in training: {y_train.sum()} ({y_train.sum()/len(y_train)*100:.1f}%)")

print("\n🌳 Training Decision Tree Classifier...")
dt_model = DecisionTreeClassifier(max_depth=5, random_state=42)
dt_model.fit(X_train, y_train)
dt_pred = dt_model.predict(X_test)
dt_accuracy = accuracy_score(y_test, dt_pred)

print(f"\n✅ Decision Tree Accuracy: {dt_accuracy*100:.2f}%")
print("\nClassification Report:")
print(classification_report(y_test, dt_pred, target_names=['On Time', 'Late']))

print("\n🌲 Training Random Forest Classifier...")
rf_model = RandomForestClassifier(n_estimators=100, max_depth=5, random_state=42)
rf_model.fit(X_train, y_train)
rf_pred = rf_model.predict(X_test)
rf_accuracy = accuracy_score(y_test, rf_pred)

print(f"\n✅ Random Forest Accuracy: {rf_accuracy*100:.2f}%")
print("\nClassification Report:")
print(classification_report(y_test, rf_pred, target_names=['On Time', 'Late']))

print("\n📊 TOP 10 IMPORTANT FEATURES (Random Forest):")
print("-" * 80)
feature_importance = pd.DataFrame({
    'feature': X.columns,
    'importance': rf_model.feature_importances_
}).sort_values('importance', ascending=False).head(10)
for idx, row in feature_importance.iterrows():
    print(f"{row['feature']}: {row['importance']:.4f}")

results_df = pd.DataFrame({
    'Model': ['Decision Tree', 'Random Forest'],
    'Accuracy': [dt_accuracy, rf_accuracy]
})
results_df.to_csv(os.path.join(output_folder, 'mining_2_classification_results.csv'), index=False)
feature_importance.to_csv(os.path.join(output_folder, 'mining_2_feature_importance.csv'), index=False)

cm_rf = confusion_matrix(y_test, rf_pred)
print("\n📈 Confusion Matrix (Random Forest):")
print(f"True Negatives: {cm_rf[0,0]} | False Positives: {cm_rf[0,1]}")
print(f"False Negatives: {cm_rf[1,0]} | True Positives: {cm_rf[1,1]}")

# ============================================================================
# 3. CLUSTERING - Member Segmentation
# ============================================================================
print("\n" + "=" * 80)
print("3. CLUSTERING - Member Segmentation by Reading Patterns")
print("=" * 80)

query_clustering = """
SELECT 
    m.member_id,
    m.member_name,
    m.age_group,
    m.membership_type,
    COUNT(c.circulation_id) as total_borrows,
    AVG(c.days_borrowed) as avg_days_borrowed,
    SUM(c.is_late) as late_count,
    SUM(c.late_fees) as total_late_fees,
    AVG(c.renewal_count) as avg_renewals
FROM members_dim m
LEFT JOIN circulation_fact c ON m.member_id = c.member_id
GROUP BY m.member_id
HAVING total_borrows > 0
"""

df_cluster = pd.read_sql_query(query_clustering, conn)
cluster_features = ['total_borrows', 'avg_days_borrowed', 'late_count', 'total_late_fees', 'avg_renewals']
X_cluster = df_cluster[cluster_features]

scaler = StandardScaler()
X_scaled = scaler.fit_transform(X_cluster)

print("\n🎯 Applying K-Means Clustering (k=4)...")
kmeans = KMeans(n_clusters=4, random_state=42, n_init=10)
df_cluster['cluster'] = kmeans.fit_predict(X_scaled)

print("\n📊 CLUSTER ANALYSIS:")
print("=" * 80)
for cluster_id in sorted(df_cluster['cluster'].unique()):
    cluster_data = df_cluster[df_cluster['cluster'] == cluster_id]
    print(f"\n🔹 CLUSTER {cluster_id} ({len(cluster_data)} members)")
    print("-" * 80)
    print(f"  Avg Books Borrowed: {cluster_data['total_borrows'].mean():.1f}")
    print(f"  Avg Days Kept: {cluster_data['avg_days_borrowed'].mean():.1f}")
    print(f"  Avg Late Returns: {cluster_data['late_count'].mean():.1f}")
    print(f"  Avg Late Fees: ${cluster_data['total_late_fees'].mean():.2f}")
    print(f"  Avg Renewals: {cluster_data['avg_renewals'].mean():.2f}")
    print(f"  Most Common Age Group: {cluster_data['age_group'].mode().values[0]}")
    print(f"  Most Common Membership: {cluster_data['membership_type'].mode().values[0]}")

df_cluster.to_csv(os.path.join(output_folder, 'mining_3_member_clusters.csv'), index=False)
cluster_summary = df_cluster.groupby('cluster').agg({
    'total_borrows': 'mean',
    'avg_days_borrowed': 'mean',
    'late_count': 'mean',
    'total_late_fees': 'mean',
    'avg_renewals': 'mean'
}).round(2)
cluster_summary.to_csv(os.path.join(output_folder, 'mining_3_cluster_summary.csv'))

print("\n✅ Clustering results saved to CSV")

# ============================================================================
# 4. TIME SERIES ANALYSIS - Borrowing Trends
# ============================================================================
print("\n" + "=" * 80)
print("4. TIME SERIES ANALYSIS - Monthly Borrowing Trends")
print("=" * 80)

query_timeseries = """
SELECT 
    d.year,
    d.month,
    d.month_name,
    COUNT(c.circulation_id) as total_circulations,
    SUM(c.is_late) as late_returns,
    SUM(c.late_fees) as total_fees
FROM circulation_fact c
JOIN date_dim d ON c.date_id = d.date_id
GROUP BY d.year, d.month, d.month_name
ORDER BY d.year, d.month
"""

df_ts = pd.read_sql_query(query_timeseries, conn)
df_ts['year_month'] = df_ts['year'].astype(str) + '-' + df_ts['month'].astype(str).str.zfill(2)

print("\n📈 MONTHLY CIRCULATION TRENDS:")
print("-" * 80)
print(df_ts[['year_month', 'total_circulations', 'late_returns', 'total_fees']].to_string(index=False))

df_ts['moving_avg_3month'] = df_ts['total_circulations'].rolling(window=3).mean()
df_ts.to_csv(os.path.join(output_folder, 'mining_4_timeseries.csv'), index=False)

print("\n✅ Time series analysis saved to CSV")

# ============================================================================
# SUMMARY
# ============================================================================
print("\n" + "=" * 80)
print("DATA MINING SUMMARY")
print("=" * 80)

print("\n✅ Completed Mining Tasks:")
print("  1. Association Rule Mining - Book category combinations")
print("  2. Classification - Late return prediction")
print(f"     • Decision Tree Accuracy: {dt_accuracy*100:.2f}%")
print(f"     • Random Forest Accuracy: {rf_accuracy*100:.2f}%")
print("  3. Clustering - Member segmentation (4 clusters)")
print("  4. Time Series Analysis - Monthly trends")

print("\n📁 Files Created:")
print("  - mining_1_association_rules.csv (if rules found)")
print("  - mining_2_classification_results.csv")
print("  - mining_2_feature_importance.csv")
print("  - mining_3_member_clusters.csv")
print("  - mining_3_cluster_summary.csv")
print("  - mining_4_timeseries.csv")

conn.close()
