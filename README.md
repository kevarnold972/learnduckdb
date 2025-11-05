# Learn DuckDB - Data Transformation Tutorial

This repository contains a hands-on tutorial for learning DuckDB using real API data.

## 📚 What You'll Learn

- **Basic Queries**: SELECT, WHERE, ORDER BY, LIMIT
- **Aggregations**: COUNT, SUM, AVG, GROUP BY, HAVING
- **JOINs**: INNER JOIN, LEFT JOIN with real relational data
- **Window Functions**: RANK, PARTITION BY, moving averages
- **Advanced Features**: CTEs, CASE statements, subqueries
- **Data Export**: CSV, Parquet, JSON formats

## 🌐 Data Sources

1. **REST Countries API** - Global country statistics (population, area, languages, etc.)
2. **JSONPlaceholder** - Fake blog data (users, posts, comments) for practicing JOINs
3. **CoinGecko** - Live cryptocurrency market data

## 🚀 Getting Started

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Run the Learning Script

```bash
python learn_duckdb.py
```

The script will:
- Fetch data from public APIs
- Load it into DuckDB tables
- Run 6 different demo sections showing various SQL capabilities
- Export sample results to different file formats

## 📖 What's Covered

### Demo 1: Basic Queries
- Filtering and sorting data
- Top-N queries

### Demo 2: Aggregations
- Statistical functions (COUNT, SUM, AVG, MIN, MAX)
- GROUP BY operations
- Conditional aggregations

### Demo 3: JOINs
- Combining data from multiple tables
- LEFT JOIN for optional relationships

### Demo 4: Window Functions
- Ranking within groups
- Running calculations
- Percentage calculations

### Demo 5: Advanced Transformations
- Common Table Expressions (CTEs)
- Complex analytical queries
- Multi-step transformations

### Demo 6: Exporting Results
- CSV for spreadsheets
- Parquet for big data workflows
- JSON for web applications

## 💡 Next Steps

After running the script:

1. **Modify the queries** - Change the filters, add new columns, try different aggregations
2. **Add your own data** - Fetch data from other APIs
3. **Explore DuckDB features** - Try full-text search, regex, date functions
4. **Practice transformations** - Clean, reshape, and analyze the data

## 🔗 Resources

- [DuckDB Documentation](https://duckdb.org/docs/)
- [DuckDB SQL Reference](https://duckdb.org/docs/sql/introduction)
- [Python API Guide](https://duckdb.org/docs/api/python/overview)

## 📝 Output Files

When you run the script, it creates:
- `regions_summary.csv` - Country statistics by region
- `top50_cryptos.parquet` - Top 50 cryptocurrencies
- `large_countries.json` - Countries with 100M+ population
