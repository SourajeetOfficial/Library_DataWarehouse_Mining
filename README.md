# Library Book Circulation Data Warehouse & Mining

A comprehensive data warehousing and mining project that analyzes library circulation patterns using Star Schema design, OLAP operations, and machine learning algorithms.

## 📋 Project Overview

This project implements a complete end-to-end data analytics solution for library management, featuring:

- **Star Schema Data Warehouse** with 1 fact table and 4 dimension tables
- **ETL Pipeline** for data extraction, transformation, and loading
- **OLAP Operations** including Slice, Dice, Roll-up, Drill-down, and Pivot
- **Data Mining Techniques**:
  - Association Rule Mining (Apriori Algorithm)
  - Classification (Decision Tree & Random Forest - 79% accuracy)
  - Clustering (K-Means segmentation)
  - Time Series Analysis

## 🎯 Key Features

- **500 circulation transactions** across 50 books and 100 members
- **8 professional visualizations** including executive dashboard
- **Predictive analytics** for late return prevention
- **Member segmentation** into 4 distinct behavioral clusters
- **Seasonal trend analysis** for operational optimization

## 📊 Results Summary

| Metric | Value |
|--------|-------|
| Classification Accuracy | 79% (Random Forest) |
| Member Clusters | 4 segments |
| Association Rules | 42 frequent itemsets |
| Time Period Analyzed | 2 years (2023-2024) |
| Total Visualizations | 8 charts |

## 🚀 Installation

### Prerequisites

- Python 3.8 or higher
- pip package manager

### Required Libraries

```bash
pip install pandas numpy faker matplotlib seaborn scikit-learn mlxtend
```

## 📁 Project Structure

```
Library_DataWarehouse/
│
├── 1_generate_library_data.py      # Data generation script
├── 2_create_data_warehouse.py      # Database creation & ETL
├── 3_olap_queries.py                # OLAP operations
├── 4_data_mining.py                 # Machine learning algorithms
├── 5_visualizations.py              # Charts and graphs
│
├── library_data/                    # Generated CSV files
│   ├── books_dim.csv
│   ├── members_dim.csv
│   ├── librarians_dim.csv
│   ├── date_dim.csv
│   └── circulation_fact.csv
│
├── library_db/                      # SQLite database
│   └── library_warehouse.db
│
├── olap_results/                    # OLAP query outputs
│   ├── olap_1_slice.csv
│   ├── olap_2_dice.csv
│   └── ... (8 CSV files)
│
├── mining_results/                  # Data mining outputs
│   ├── mining_1_association_rules.csv
│   ├── mining_2_classification_results.csv
│   ├── mining_2_feature_importance.csv
│   ├── mining_3_member_clusters.csv
│   ├── mining_3_cluster_summary.csv
│   └── mining_4_timeseries.csv
│
└── visualizations/                  # Generated charts
    ├── 1_category_analysis.png
    ├── 2_age_group_analysis.png
    ├── 3_monthly_trends.png
    ├── 4_clustering.png
    ├── 5_classification.png
    ├── 6_late_return_analysis.png
    ├── 7_weekend_analysis.png
    └── 8_dashboard.png
```

## 🔧 Usage

Run the scripts in sequence:

```bash
# Step 1: Generate sample library data
python 1_generate_library_data.py

# Step 2: Create data warehouse and load data
python 2_create_data_warehouse.py

# Step 3: Execute OLAP queries
python 3_olap_queries.py

# Step 4: Run data mining algorithms
python 4_data_mining.py

# Step 5: Generate visualizations
python 5_visualizations.py
```

### Expected Output

After running all scripts, you'll have:

- ✅ **library_data/** folder with 5 CSV files
- ✅ **library_db/** folder with SQLite database
- ✅ **olap_results/** folder with 9 analysis CSV files
- ✅ **mining_results/** folder with 6 mining CSV files
- ✅ **visualizations/** folder with 8 PNG charts

## 📈 Data Warehouse Schema

### Star Schema Design

**Fact Table:** `circulation_fact`
- Measures: days_borrowed, late_fees, renewal_count
- Foreign keys to all dimension tables

**Dimension Tables:**
1. **books_dim** - Book details (50 books, 6 categories)
2. **members_dim** - Member information (100 members, 5 age groups)
3. **librarians_dim** - Librarian data (10 librarians, 3 shifts)
4. **date_dim** - Date hierarchy (730 dates, 2023-2024)

## 🔍 OLAP Operations Demonstrated

1. **SLICE** - View data for specific category (Fiction)
2. **DICE** - Multi-dimensional filtering (Fiction + Adult + 2024)
3. **ROLL-UP** - Aggregate from Month → Quarter → Year
4. **DRILL-DOWN** - Analyze from Category → Books → Transactions
5. **PIVOT** - Cross-tabulation of Categories vs Age Groups

## 🤖 Data Mining Techniques

### 1. Association Rule Mining
- **Algorithm:** Apriori
- **Purpose:** Discover book category combinations
- **Result:** 42 frequent itemsets with lift metrics

### 2. Classification
- **Algorithms:** Decision Tree (78%) & Random Forest (79%)
- **Purpose:** Predict late returns
- **Top Features:** Publication year, Month, Day of week

### 3. Clustering
- **Algorithm:** K-Means (k=4)
- **Purpose:** Member segmentation
- **Clusters:**
  - Cluster 0: Heavy Late Returners (21 members)
  - Cluster 1: Punctual Light Users (20 members)
  - Cluster 2: Super Users (17 members)
  - Cluster 3: Regular Borrowers (42 members)

### 4. Time Series Analysis
- Monthly circulation trends
- Seasonal pattern identification
- Peak: March 2024 (32 circulations)
- Low: April 2024 (13 circulations)

## 📊 Sample Visualizations

All visualizations are saved in the `visualizations/` folder:

- **Category Analysis** - Distribution and trends by book category
- **Age Group Insights** - Borrowing patterns across demographics
- **Monthly Trends** - Time series with seasonal patterns
- **Member Clustering** - Visual segmentation of member behavior
- **Classification Results** - Model performance comparison
- **Late Return Analysis** - Category-wise late return rates
- **Weekend Patterns** - Weekday vs Weekend comparison
- **Executive Dashboard** - Comprehensive KPI overview

## 💡 Business Insights

### Key Findings

1. **Science category** is most popular (128 circulations)
2. **History books** have highest late return rate (81.3%)
3. **79% accuracy** in predicting late returns enables proactive reminders
4. **4 distinct member segments** identified for personalized service
5. **Q1 shows peak activity** - staff scheduling opportunity

### Actionable Recommendations

- Implement predictive reminder system using classification model
- Create cross-category bundles based on association rules
- Offer tiered membership plans aligned with cluster profiles
- Adjust staffing for seasonal patterns (Q1 peak, Q2 dip)
- Review late fee structure for History category

## 🛠️ Technical Stack

| Component | Technology |
|-----------|-----------|
| Language | Python 3.x |
| Database | SQLite 3 |
| Data Processing | pandas, NumPy |
| Machine Learning | scikit-learn, MLxtend |
| Visualization | Matplotlib, Seaborn |
| Data Generation | Faker |

## 📖 Documentation

For detailed documentation, refer to:

- **Implementation Details:** Comments in each Python script
- **Database Schema:** Check `2_create_data_warehouse.py` for DDL
- **OLAP Queries:** SQL examples in `3_olap_queries.py`
- **Mining Algorithms:** Algorithm explanations in `4_data_mining.py`

## 🎓 Learning Outcomes

This project demonstrates:

- **Data Warehouse Design** using dimensional modeling
- **ETL Pipeline Development** with data validation
- **Complex SQL Queries** for OLAP operations
- **Machine Learning** implementation in real-world scenario
- **Data Visualization** best practices
- **Business Intelligence** and insight generation

## 🤝 Contributing

This is an academic project, but suggestions are welcome:

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is created for educational purposes. Feel free to use and modify for learning.

## 👤 Author

**[Sourajeet Sahoo]**

## 🙏 Acknowledgments

- **Libraries:** pandas, scikit-learn, matplotlib teams
- **Inspiration:** Kimball's Data Warehouse Toolkit
- **Dataset:** Generated using Faker library

## 📞 Contact

For questions or feedback:
- Email: sourajeet.official@gmail.com
- LinkedIn: [sourajeet-sahoo](https://www.linkedin.com/in/sourajeet-sahoo-29743025b/)
- GitHub: [@SourajeetOfficial](https://github.com/SourajeetOfficial)

---

## ⚡ Quick Start

```bash
# Clone the repository
git clone https://github.com/yourusername/library-data-warehouse.git

# Navigate to project directory
cd library-data-warehouse

# Install dependencies
pip install -r requirements.txt

# Run all scripts
python 1_generate_library_data.py
python 2_create_data_warehouse.py
python 3_olap_queries.py
python 4_data_mining.py
python 5_visualizations.py
```

## 📊 Sample Output

After running all scripts, check:
- `visualizations/8_dashboard.png` for executive summary
- `mining_results/mining_2_classification_results.csv` for model accuracy
- `olap_results/` for detailed analytical queries

---

**⭐ Star this repository if you found it helpful!**

