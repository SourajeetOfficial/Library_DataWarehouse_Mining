import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import os

# Set style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 6)

print("=" * 80)
print("CREATING VISUALIZATIONS FOR DATA WAREHOUSE & MINING")
print("=" * 80)

# ============================================================================
# Create output directory for visualizations
# ============================================================================
viz_folder = "visualizations"
os.makedirs(viz_folder, exist_ok=True)

# ============================================================================
# Connect to database
# ============================================================================
db_path = os.path.join("library_db", "library_warehouse.db")
conn = sqlite3.connect(db_path)

# ============================================================================
# 1. OLAP Visualizations
# ============================================================================
print("\n1. Creating OLAP visualizations...")

# Category-wise circulation
query_cat = """
SELECT 
    b.category,
    COUNT(c.circulation_id) as total_circulations,
    AVG(c.days_borrowed) as avg_days
FROM circulation_fact c
JOIN books_dim b ON c.book_id = b.book_id
GROUP BY b.category
ORDER BY total_circulations DESC
"""
df_cat = pd.read_sql_query(query_cat, conn)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))

# Bar chart - Total circulations by category
colors = sns.color_palette("husl", len(df_cat))
ax1.bar(df_cat['category'], df_cat['total_circulations'], color=colors)
ax1.set_title('Total Circulations by Category', fontsize=14, fontweight='bold')
ax1.set_xlabel('Category', fontsize=12)
ax1.set_ylabel('Total Circulations', fontsize=12)
ax1.tick_params(axis='x', rotation=45)

# Pie chart - Distribution
ax2.pie(df_cat['total_circulations'], labels=df_cat['category'], autopct='%1.1f%%',
        colors=colors, startangle=90)
ax2.set_title('Category Distribution', fontsize=14, fontweight='bold')

plt.tight_layout()
plt.savefig(os.path.join(viz_folder, '1_category_analysis.png'), dpi=300, bbox_inches='tight')
print("   ✓ Category analysis saved")
plt.close()

# ============================================================================
# 2. Age Group Analysis
# ============================================================================
query_age = """
SELECT 
    m.age_group,
    COUNT(c.circulation_id) as total_borrows,
    SUM(c.late_fees) as total_fees
FROM circulation_fact c
JOIN members_dim m ON c.member_id = m.member_id
GROUP BY m.age_group
ORDER BY total_borrows DESC
"""
df_age = pd.read_sql_query(query_age, conn)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))

# Borrowing by age group
ax1.barh(df_age['age_group'], df_age['total_borrows'], color='skyblue')
ax1.set_title('Borrowing Patterns by Age Group', fontsize=14, fontweight='bold')
ax1.set_xlabel('Total Borrows', fontsize=12)
ax1.set_ylabel('Age Group', fontsize=12)

# Late fees by age group
ax2.barh(df_age['age_group'], df_age['total_fees'], color='salmon')
ax2.set_title('Late Fees by Age Group', fontsize=14, fontweight='bold')
ax2.set_xlabel('Total Late Fees ($)', fontsize=12)
ax2.set_ylabel('Age Group', fontsize=12)

plt.tight_layout()
plt.savefig(os.path.join(viz_folder, '2_age_group_analysis.png'), dpi=300, bbox_inches='tight')
print("   ✓ Age group analysis saved")
plt.close()

# ============================================================================
# 3. Time Series - Monthly Trends
# ============================================================================
# Read from mining_results folder
df_ts = pd.read_csv(os.path.join('mining_results', 'mining_4_timeseries.csv'))

fig, ax = plt.subplots(figsize=(14, 6))

ax.plot(df_ts['year_month'], df_ts['total_circulations'], 
        marker='o', linewidth=2, markersize=8, color='#2E86AB', label='Total Circulations')
ax.plot(df_ts['year_month'], df_ts['late_returns'], 
        marker='s', linewidth=2, markersize=8, color='#A23B72', label='Late Returns')

ax.set_title('Monthly Circulation Trends', fontsize=16, fontweight='bold')
ax.set_xlabel('Month', fontsize=12)
ax.set_ylabel('Count', fontsize=12)
ax.legend(fontsize=11)
ax.grid(True, alpha=0.3)
plt.xticks(rotation=45)

plt.tight_layout()
plt.savefig(os.path.join(viz_folder, '3_monthly_trends.png'), dpi=300, bbox_inches='tight')
print("   ✓ Monthly trends saved")
plt.close()

# ============================================================================
# 4. Clustering Visualization
# ============================================================================
# Read from mining_results folder
df_cluster = pd.read_csv(os.path.join('mining_results', 'mining_3_member_clusters.csv'))

fig, axes = plt.subplots(2, 2, figsize=(14, 10))

# Cluster 1: Total Borrows
axes[0, 0].scatter(df_cluster['total_borrows'], df_cluster['avg_days_borrowed'], 
                   c=df_cluster['cluster'], cmap='viridis', s=100, alpha=0.6)
axes[0, 0].set_title('Member Clusters: Borrows vs Days', fontsize=12, fontweight='bold')
axes[0, 0].set_xlabel('Total Borrows')
axes[0, 0].set_ylabel('Avg Days Borrowed')

# Cluster 2: Late fees
axes[0, 1].scatter(df_cluster['late_count'], df_cluster['total_late_fees'], 
                   c=df_cluster['cluster'], cmap='viridis', s=100, alpha=0.6)
axes[0, 1].set_title('Member Clusters: Late Returns vs Fees', fontsize=12, fontweight='bold')
axes[0, 1].set_xlabel('Late Returns Count')
axes[0, 1].set_ylabel('Total Late Fees ($)')

# Cluster distribution
cluster_counts = df_cluster['cluster'].value_counts().sort_index()
axes[1, 0].bar(cluster_counts.index, cluster_counts.values, color='coral')
axes[1, 0].set_title('Members per Cluster', fontsize=12, fontweight='bold')
axes[1, 0].set_xlabel('Cluster ID')
axes[1, 0].set_ylabel('Number of Members')

# Cluster summary heatmap
cluster_summary = df_cluster.groupby('cluster')[['total_borrows', 'avg_days_borrowed', 
                                                   'late_count', 'total_late_fees']].mean()
sns.heatmap(cluster_summary.T, annot=True, fmt='.1f', cmap='YlOrRd', ax=axes[1, 1])
axes[1, 1].set_title('Cluster Characteristics Heatmap', fontsize=12, fontweight='bold')
axes[1, 1].set_xlabel('Cluster ID')

plt.tight_layout()
plt.savefig(os.path.join(viz_folder, '4_clustering.png'), dpi=300, bbox_inches='tight')
print("   ✓ Clustering visualization saved")
plt.close()

# ============================================================================
# 5. Classification Results
# ============================================================================
# Read from mining_results folder
df_class_results = pd.read_csv(os.path.join('mining_results', 'mining_2_classification_results.csv'))

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))

# Model comparison
models = df_class_results['Model']
accuracy = df_class_results['Accuracy'] * 100

bars = ax1.bar(models, accuracy, color=['#3498db', '#2ecc71'], width=0.5)
ax1.set_title('Classification Model Comparison', fontsize=14, fontweight='bold')
ax1.set_ylabel('Accuracy (%)', fontsize=12)
ax1.set_ylim(0, 100)
ax1.axhline(y=50, color='r', linestyle='--', alpha=0.3, label='50% Baseline')
ax1.legend()

# Add value labels on bars
for bar in bars:
    height = bar.get_height()
    ax1.text(bar.get_x() + bar.get_width()/2., height,
             f'{height:.1f}%', ha='center', va='bottom', fontsize=11, fontweight='bold')

# Feature importance
df_features = pd.read_csv(os.path.join('mining_results', 'mining_2_feature_importance.csv')).head(10)
ax2.barh(df_features['feature'], df_features['importance'], color='steelblue')
ax2.set_title('Top 10 Important Features', fontsize=14, fontweight='bold')
ax2.set_xlabel('Importance', fontsize=12)
ax2.invert_yaxis()

plt.tight_layout()
plt.savefig(os.path.join(viz_folder, '5_classification.png'), dpi=300, bbox_inches='tight')
print("   ✓ Classification results saved")
plt.close()

# ============================================================================
# 6. Late Return Analysis
# ============================================================================
query_late = """
SELECT 
    b.category,
    COUNT(c.circulation_id) as total_borrows,
    SUM(c.is_late) as late_returns,
    ROUND(100.0 * SUM(c.is_late) / COUNT(c.circulation_id), 1) as late_percentage
FROM circulation_fact c
JOIN books_dim b ON c.book_id = b.book_id
GROUP BY b.category
ORDER BY late_percentage DESC
"""
df_late = pd.read_sql_query(query_late, conn)

fig, ax = plt.subplots(figsize=(12, 6))

x = np.arange(len(df_late))
width = 0.35

bars1 = ax.bar(x - width/2, df_late['total_borrows'], width, label='Total Borrows', color='lightblue')
bars2 = ax.bar(x + width/2, df_late['late_returns'], width, label='Late Returns', color='salmon')

ax.set_title('Late Return Analysis by Category', fontsize=16, fontweight='bold')
ax.set_xlabel('Category', fontsize=12)
ax.set_ylabel('Count', fontsize=12)
ax.set_xticks(x)
ax.set_xticklabels(df_late['category'], rotation=45)
ax.legend()

# Add percentage labels
for i, (bar, pct) in enumerate(zip(bars2, df_late['late_percentage'])):
    height = bar.get_height()
    ax.text(bar.get_x() + bar.get_width()/2., height,
            f'{pct}%', ha='center', va='bottom', fontsize=9, fontweight='bold', color='red')

plt.tight_layout()
plt.savefig(os.path.join(viz_folder, '6_late_return_analysis.png'), dpi=300, bbox_inches='tight')
print("   ✓ Late return analysis saved")
plt.close()

# ============================================================================
# 7. Weekend vs Weekday
# ============================================================================
query_weekend = """
SELECT 
    CASE WHEN d.is_weekend = 1 THEN 'Weekend' ELSE 'Weekday' END as day_type,
    COUNT(c.circulation_id) as total_circulations,
    SUM(c.is_late) as late_returns,
    SUM(c.late_fees) as total_fees
FROM circulation_fact c
JOIN date_dim d ON c.date_id = d.date_id
GROUP BY d.is_weekend
"""
df_weekend = pd.read_sql_query(query_weekend, conn)

fig, axes = plt.subplots(1, 3, figsize=(15, 5))

# Circulations
axes[0].bar(df_weekend['day_type'], df_weekend['total_circulations'], 
            color=['#FF6B6B', '#4ECDC4'])
axes[0].set_title('Circulations', fontsize=12, fontweight='bold')
axes[0].set_ylabel('Count')

# Late returns
axes[1].bar(df_weekend['day_type'], df_weekend['late_returns'], 
            color=['#FFE66D', '#95E1D3'])
axes[1].set_title('Late Returns', fontsize=12, fontweight='bold')
axes[1].set_ylabel('Count')

# Total fees
axes[2].bar(df_weekend['day_type'], df_weekend['total_fees'], 
            color=['#F38181', '#AA96DA'])
axes[2].set_title('Total Late Fees', fontsize=12, fontweight='bold')
axes[2].set_ylabel('Amount ($)')

plt.suptitle('Weekend vs Weekday Comparison', fontsize=16, fontweight='bold', y=1.02)
plt.tight_layout()
plt.savefig(os.path.join(viz_folder, '7_weekend_analysis.png'), dpi=300, bbox_inches='tight')
print("   ✓ Weekend analysis saved")
plt.close()

# ============================================================================
# 8. Dashboard Summary
# ============================================================================
fig = plt.figure(figsize=(16, 10))
gs = fig.add_gridspec(3, 3, hspace=0.4, wspace=0.3)

# KPI boxes
query_kpi = """
SELECT 
    COUNT(DISTINCT c.circulation_id) as total_circulations,
    COUNT(DISTINCT c.member_id) as active_members,
    COUNT(DISTINCT c.book_id) as books_circulated,
    SUM(c.late_fees) as total_revenue
FROM circulation_fact c
"""
kpi = pd.read_sql_query(query_kpi, conn).iloc[0]

# Top section - KPIs
ax_kpi1 = fig.add_subplot(gs[0, 0])
ax_kpi1.text(0.5, 0.5, f"{kpi['total_circulations']}\nTotal\nCirculations", 
             ha='center', va='center', fontsize=18, fontweight='bold', color='#2E86AB')
ax_kpi1.axis('off')
ax_kpi1.set_facecolor('#E8F4F8')

ax_kpi2 = fig.add_subplot(gs[0, 1])
ax_kpi2.text(0.5, 0.5, f"{kpi['active_members']}\nActive\nMembers", 
             ha='center', va='center', fontsize=18, fontweight='bold', color='#A23B72')
ax_kpi2.axis('off')
ax_kpi2.set_facecolor('#F8E8F4')

ax_kpi3 = fig.add_subplot(gs[0, 2])
ax_kpi3.text(0.5, 0.5, f"${kpi['total_revenue']:.0f}\nTotal Late\nFees", 
             ha='center', va='center', fontsize=18, fontweight='bold', color='#F18F01')
ax_kpi3.axis('off')
ax_kpi3.set_facecolor('#FFF4E8')

# Category pie chart
ax1 = fig.add_subplot(gs[1, 0])
ax1.pie(df_cat['total_circulations'], labels=df_cat['category'], autopct='%1.0f%%',
        colors=sns.color_palette("husl", len(df_cat)))
ax1.set_title('Category Distribution', fontweight='bold')

# Monthly trend
ax2 = fig.add_subplot(gs[1, 1:])
ax2.plot(df_ts['year_month'], df_ts['total_circulations'], marker='o', linewidth=2, color='#2E86AB')
ax2.set_title('Monthly Circulation Trend', fontweight='bold')
ax2.set_xlabel('Month')
ax2.set_ylabel('Circulations')
ax2.tick_params(axis='x', rotation=45)
ax2.grid(True, alpha=0.3)

# Late return by category
ax3 = fig.add_subplot(gs[2, :])
ax3.bar(df_late['category'], df_late['late_percentage'], color='salmon')
ax3.set_title('Late Return Rate by Category (%)', fontweight='bold')
ax3.set_xlabel('Category')
ax3.set_ylabel('Late Return %')
ax3.tick_params(axis='x', rotation=45)

plt.suptitle('Library Data Warehouse - Executive Dashboard', 
             fontsize=20, fontweight='bold', y=0.98)
plt.savefig(os.path.join(viz_folder, '8_dashboard.png'), dpi=300, bbox_inches='tight')
print("   ✓ Dashboard saved")
plt.close()

# ============================================================================
print("\n" + "=" * 80)
print("✅ ALL VISUALIZATIONS CREATED SUCCESSFULLY!")
print("=" * 80)
print(f"\n📁 Saved in '{viz_folder}' folder:")
print("   1. category_analysis.png")
print("   2. age_group_analysis.png")
print("   3. monthly_trends.png")
print("   4. clustering.png")
print("   5. classification.png")
print("   6. late_return_analysis.png")
print("   7. weekend_analysis.png")
print("   8. dashboard.png")

print("\n🎉 PROJECT COMPLETE! All data warehousing and mining tasks finished!")

conn.close()