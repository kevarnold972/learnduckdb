#!/usr/bin/env python3
"""
DuckDB Learning Script - Data Transformation with API Data
This script demonstrates various DuckDB features using real API data.
"""

import duckdb
import requests
import json
from typing import List, Dict
import pandas as pd


def fetch_countries_data() -> List[Dict]:
    """Fetch country data from REST Countries API"""
    print("📥 Fetching countries data...")
    response = requests.get("https://restcountries.com/v3.1/all")
    response.raise_for_status()
    return response.json()


def fetch_jsonplaceholder_data(endpoint: str) -> List[Dict]:
    """Fetch data from JSONPlaceholder API"""
    print(f"📥 Fetching {endpoint} data...")
    response = requests.get(f"https://jsonplaceholder.typicode.com/{endpoint}")
    response.raise_for_status()
    return response.json()


def fetch_crypto_data() -> List[Dict]:
    """Fetch cryptocurrency data from CoinGecko API"""
    print("📥 Fetching crypto data...")
    response = requests.get(
        "https://api.coingecko.com/api/v3/coins/markets",
        params={
            "vs_currency": "usd",
            "order": "market_cap_desc",
            "per_page": 100,
            "page": 1
        }
    )
    response.raise_for_status()
    return response.json()


def setup_countries_table(con: duckdb.DuckDBPyConnection):
    """Load and transform countries data into DuckDB"""
    countries_raw = fetch_countries_data()

    # Transform nested JSON into flat structure
    countries = []
    for country in countries_raw:
        countries.append({
            'name': country.get('name', {}).get('common', 'Unknown'),
            'official_name': country.get('name', {}).get('official', 'Unknown'),
            'region': country.get('region', 'Unknown'),
            'subregion': country.get('subregion', 'Unknown'),
            'population': country.get('population', 0),
            'area': country.get('area', 0),
            'capital': country.get('capital', ['N/A'])[0] if country.get('capital') else 'N/A',
            'languages': ', '.join(country.get('languages', {}).values()) if country.get('languages') else 'N/A',
            'currencies': ', '.join(country.get('currencies', {}).keys()) if country.get('currencies') else 'N/A',
            'independent': country.get('independent', False),
            'landlocked': country.get('landlocked', False),
            'timezones': len(country.get('timezones', [])),
        })

    # Create table from Python list
    con.execute("DROP TABLE IF EXISTS countries")
    con.execute("""
        CREATE TABLE countries AS
        SELECT * FROM read_json_auto(?)
    """, [json.dumps(countries)])

    print(f"✅ Loaded {len(countries)} countries into DuckDB")


def setup_blog_tables(con: duckdb.DuckDBPyConnection):
    """Load JSONPlaceholder blog data (users, posts, comments)"""

    # Users
    users = fetch_jsonplaceholder_data("users")
    con.execute("DROP TABLE IF EXISTS users")
    con.execute("CREATE TABLE users AS SELECT * FROM read_json_auto(?)", [json.dumps(users)])
    print(f"✅ Loaded {len(users)} users")

    # Posts
    posts = fetch_jsonplaceholder_data("posts")
    con.execute("DROP TABLE IF EXISTS posts")
    con.execute("CREATE TABLE posts AS SELECT * FROM read_json_auto(?)", [json.dumps(posts)])
    print(f"✅ Loaded {len(posts)} posts")

    # Comments
    comments = fetch_jsonplaceholder_data("comments")
    con.execute("DROP TABLE IF EXISTS comments")
    con.execute("CREATE TABLE comments AS SELECT * FROM read_json_auto(?)", [json.dumps(comments)])
    print(f"✅ Loaded {len(comments)} comments")


def setup_crypto_table(con: duckdb.DuckDBPyConnection):
    """Load cryptocurrency data"""
    crypto_data = fetch_crypto_data()

    # Extract relevant fields
    cryptos = []
    for crypto in crypto_data:
        cryptos.append({
            'id': crypto.get('id'),
            'symbol': crypto.get('symbol', '').upper(),
            'name': crypto.get('name'),
            'current_price': crypto.get('current_price', 0),
            'market_cap': crypto.get('market_cap', 0),
            'market_cap_rank': crypto.get('market_cap_rank', 0),
            'total_volume': crypto.get('total_volume', 0),
            'price_change_24h': crypto.get('price_change_24h', 0),
            'price_change_percentage_24h': crypto.get('price_change_percentage_24h', 0),
            'circulating_supply': crypto.get('circulating_supply', 0),
        })

    con.execute("DROP TABLE IF EXISTS cryptos")
    con.execute("CREATE TABLE cryptos AS SELECT * FROM read_json_auto(?)", [json.dumps(cryptos)])
    print(f"✅ Loaded {len(cryptos)} cryptocurrencies")


def demo_basic_queries(con: duckdb.DuckDBPyConnection):
    """Demonstrate basic SQL queries"""
    print("\n" + "="*60)
    print("📊 DEMO 1: Basic Queries")
    print("="*60)

    # Simple SELECT
    print("\n1. Top 10 countries by population:")
    result = con.execute("""
        SELECT name, population, region
        FROM countries
        ORDER BY population DESC
        LIMIT 10
    """).df()
    print(result.to_string(index=False))

    # Filtering
    print("\n2. Landlocked countries in Europe:")
    result = con.execute("""
        SELECT name, capital, area
        FROM countries
        WHERE region = 'Europe' AND landlocked = true
        ORDER BY area DESC
    """).df()
    print(result.to_string(index=False))


def demo_aggregations(con: duckdb.DuckDBPyConnection):
    """Demonstrate aggregation functions"""
    print("\n" + "="*60)
    print("📊 DEMO 2: Aggregations")
    print("="*60)

    print("\n1. Statistics by region:")
    result = con.execute("""
        SELECT
            region,
            COUNT(*) as country_count,
            SUM(population) as total_population,
            ROUND(AVG(population)) as avg_population,
            ROUND(AVG(area), 2) as avg_area,
            SUM(CASE WHEN landlocked THEN 1 ELSE 0 END) as landlocked_count
        FROM countries
        WHERE region != 'Unknown'
        GROUP BY region
        ORDER BY total_population DESC
    """).df()
    print(result.to_string(index=False))

    print("\n2. Crypto market statistics:")
    result = con.execute("""
        SELECT
            COUNT(*) as total_coins,
            ROUND(SUM(market_cap), 2) as total_market_cap,
            ROUND(AVG(price_change_percentage_24h), 2) as avg_24h_change,
            ROUND(MIN(price_change_percentage_24h), 2) as min_24h_change,
            ROUND(MAX(price_change_percentage_24h), 2) as max_24h_change
        FROM cryptos
    """).df()
    print(result.to_string(index=False))


def demo_joins(con: duckdb.DuckDBPyConnection):
    """Demonstrate JOIN operations"""
    print("\n" + "="*60)
    print("📊 DEMO 3: JOINs")
    print("="*60)

    print("\n1. Users with their post counts:")
    result = con.execute("""
        SELECT
            u.name,
            u.email,
            u.company->>'name' as company,
            COUNT(p.id) as post_count
        FROM users u
        LEFT JOIN posts p ON u.id = p.userId
        GROUP BY u.id, u.name, u.email, company
        ORDER BY post_count DESC
    """).df()
    print(result.to_string(index=False))

    print("\n2. Posts with comment counts:")
    result = con.execute("""
        SELECT
            p.title,
            u.name as author,
            COUNT(c.id) as comment_count
        FROM posts p
        JOIN users u ON p.userId = u.id
        LEFT JOIN comments c ON p.id = c.postId
        GROUP BY p.id, p.title, u.name
        ORDER BY comment_count DESC
        LIMIT 10
    """).df()
    print(result.to_string(index=False))


def demo_window_functions(con: duckdb.DuckDBPyConnection):
    """Demonstrate window functions"""
    print("\n" + "="*60)
    print("📊 DEMO 4: Window Functions")
    print("="*60)

    print("\n1. Countries ranked by population within each region:")
    result = con.execute("""
        SELECT
            name,
            region,
            population,
            RANK() OVER (PARTITION BY region ORDER BY population DESC) as rank_in_region,
            ROUND(100.0 * population / SUM(population) OVER (PARTITION BY region), 2) as pct_of_region
        FROM countries
        WHERE region != 'Unknown'
        QUALIFY rank_in_region <= 3
        ORDER BY region, rank_in_region
    """).df()
    print(result.to_string(index=False))

    print("\n2. Crypto price changes with running statistics:")
    result = con.execute("""
        SELECT
            name,
            symbol,
            current_price,
            ROUND(price_change_percentage_24h, 2) as change_24h,
            RANK() OVER (ORDER BY market_cap DESC) as market_cap_rank,
            ROUND(AVG(price_change_percentage_24h) OVER (
                ORDER BY market_cap_rank
                ROWS BETWEEN 2 PRECEDING AND 2 FOLLOWING
            ), 2) as moving_avg_change
        FROM cryptos
        WHERE market_cap_rank <= 15
        ORDER BY market_cap_rank
    """).df()
    print(result.to_string(index=False))


def demo_advanced_transforms(con: duckdb.DuckDBPyConnection):
    """Demonstrate advanced transformations"""
    print("\n" + "="*60)
    print("📊 DEMO 5: Advanced Transformations")
    print("="*60)

    print("\n1. Pivoting - Crypto gainers vs losers by rank bucket:")
    result = con.execute("""
        WITH ranked_cryptos AS (
            SELECT
                name,
                market_cap_rank,
                price_change_percentage_24h,
                CASE
                    WHEN market_cap_rank <= 10 THEN 'Top 10'
                    WHEN market_cap_rank <= 50 THEN 'Top 50'
                    ELSE 'Top 100'
                END as rank_bucket
            FROM cryptos
        )
        SELECT
            rank_bucket,
            COUNT(*) as total,
            SUM(CASE WHEN price_change_percentage_24h > 0 THEN 1 ELSE 0 END) as gainers,
            SUM(CASE WHEN price_change_percentage_24h <= 0 THEN 1 ELSE 0 END) as losers,
            ROUND(AVG(price_change_percentage_24h), 2) as avg_change
        FROM ranked_cryptos
        GROUP BY rank_bucket
        ORDER BY
            CASE rank_bucket
                WHEN 'Top 10' THEN 1
                WHEN 'Top 50' THEN 2
                ELSE 3
            END
    """).df()
    print(result.to_string(index=False))

    print("\n2. CTEs - Most active commenters on most discussed posts:")
    result = con.execute("""
        WITH popular_posts AS (
            SELECT postId, COUNT(*) as comment_count
            FROM comments
            GROUP BY postId
            HAVING COUNT(*) >= 5
        ),
        active_commenters AS (
            SELECT
                c.email,
                c.postId,
                COUNT(*) as comments_on_post
            FROM comments c
            INNER JOIN popular_posts pp ON c.postId = pp.postId
            GROUP BY c.email, c.postId
        )
        SELECT
            ac.email,
            COUNT(DISTINCT ac.postId) as popular_posts_commented,
            SUM(ac.comments_on_post) as total_comments,
            ROUND(AVG(ac.comments_on_post), 1) as avg_comments_per_post
        FROM active_commenters ac
        GROUP BY ac.email
        ORDER BY total_comments DESC
        LIMIT 10
    """).df()
    print(result.to_string(index=False))


def demo_export_results(con: duckdb.DuckDBPyConnection):
    """Demonstrate exporting results"""
    print("\n" + "="*60)
    print("📊 DEMO 6: Exporting Results")
    print("="*60)

    # Export to CSV
    con.execute("""
        COPY (
            SELECT region, COUNT(*) as country_count, SUM(population) as total_population
            FROM countries
            GROUP BY region
        ) TO 'regions_summary.csv' (HEADER, DELIMITER ',')
    """)
    print("✅ Exported to regions_summary.csv")

    # Export to Parquet (columnar format, very efficient)
    con.execute("""
        COPY (
            SELECT * FROM cryptos WHERE market_cap_rank <= 50
        ) TO 'top50_cryptos.parquet' (FORMAT PARQUET)
    """)
    print("✅ Exported to top50_cryptos.parquet")

    # Export to JSON
    con.execute("""
        COPY (
            SELECT name, capital, population, region
            FROM countries
            WHERE population > 100000000
        ) TO 'large_countries.json'
    """)
    print("✅ Exported to large_countries.json")


def main():
    """Main function to run all demos"""
    print("🦆 Welcome to DuckDB Learning!")
    print("="*60)

    # Create in-memory DuckDB connection
    con = duckdb.connect(database=':memory:')

    try:
        # Load data from APIs
        print("\n📡 Fetching data from APIs...\n")
        setup_countries_table(con)
        setup_blog_tables(con)
        setup_crypto_table(con)

        # Show available tables
        print("\n📋 Available tables:")
        tables = con.execute("SHOW TABLES").df()
        print(tables.to_string(index=False))

        # Run demos
        demo_basic_queries(con)
        demo_aggregations(con)
        demo_joins(con)
        demo_window_functions(con)
        demo_advanced_transforms(con)
        demo_export_results(con)

        print("\n" + "="*60)
        print("🎉 All demos completed!")
        print("="*60)
        print("\nNext steps:")
        print("1. Try modifying the queries in this script")
        print("2. Explore the DuckDB documentation: https://duckdb.org/docs/")
        print("3. Try your own data transformations!")

    except Exception as e:
        print(f"\n❌ Error: {e}")
        raise
    finally:
        con.close()


if __name__ == "__main__":
    main()
