import streamlit as st
import sqlite3
import pandas as pd

# Database Connection (Local SQLite file)
def get_db_connection():
    conn = sqlite3.connect('ecommerce_analytics.db')
    conn.row_factory = sqlite3.Row
    return conn

# Database Tables Optimization
def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS products_catalog (
        category_id INTEGER PRIMARY KEY AUTOINCREMENT,
        clean_category_name TEXT NOT NULL UNIQUE
    )''')
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS raw_marketplace_listings (
        listing_id INTEGER PRIMARY KEY AUTOINCREMENT,
        vendor_name TEXT,
        raw_product_title TEXT,
        category_id INTEGER,
        FOREIGN KEY (category_id) REFERENCES products_catalog(category_id)
    )''')
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS recommendation_bundles (
        bundle_id INTEGER PRIMARY KEY AUTOINCREMENT,
        base_product_name TEXT,
        complementary_item_1 TEXT,
        complementary_item_2 TEXT,
        confidence_score REAL
    )''')

    cursor.execute("SELECT COUNT(*) FROM products_catalog")
    if cursor.fetchone()[0] == 0:
        categories = [
            ('Bag',), ('Dress',), ('Pants',), ('Shirt',), ('Shoes',), ('T-shirt',), ('Watch',)
        ]
        cursor.executemany("INSERT INTO products_catalog (clean_category_name) VALUES (?)", categories)
        cursor.executemany("INSERT INTO raw_marketplace_listings (vendor_name, raw_product_title, category_id) VALUES (?, ?, ?)", 
                           [('Vendor-A', 'Men Casual Shirt Blue', 4),
                            ('Brand-X', 'Formal Cotton Shirt Slim Fit', 4),
                            ('Seller-B', 'Sports Running Shoes Nike', 5),
                            ('Fashion-Hub', 'Leather Smart Watch', 7),
                            ('Vendor-A', 'Canvas Traveling Bag', 1)])
        cursor.executemany("INSERT INTO recommendation_bundles (base_product_name, complementary_item_1, complementary_item_2, confidence_score) VALUES (?, ?, ?, ?)", 
                           [('Running Shoes', 'Sports Socks', 'Fitness Watch', 96.50),
                            ('Casual Shirt', 'Chino Pants', 'Leather Belt', 88.20),
                            ('Summer Dress', 'Sun Sunglasses', 'Handbag', 91.10)])
        conn.commit()
    conn.close()

# Initialize DB local file
init_db()

# Streamlit Interface
st.set_page_config(page_title="SQL + AI E-Commerce Platform", layout="wide")
st.title("📊 SQL Integrated E-Commerce Analytics Platform")
st.write("Data Analyst Portfolio Project: Database Layer (SQLite) + Logic Layer (Python)")

tab1, tab2, tab3 = st.tabs(["🛍️ Task 1: SQL Smart Bundle", "🧹 Task 2: SQL Catalog Cleaner", "🔍 Task 3: Reverse Semantic Search"])

with tab1:
    st.header("Task 1: Market Basket Analysis & Product Bundling")
    product_selected = st.selectbox("Select a Base Product:", ["Running Shoes", "Casual Shirt", "Summer Dress"])
    if st.button("Fetch Bundle from Database"):
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT complementary_item_1, complementary_item_2, confidence_score FROM recommendation_bundles WHERE base_product_name = ?", (product_selected,))
        result = cursor.fetchone()
        conn.close()
        if result:
            col1, col2, col3 = st.columns(3)
            col1.metric("Complementary Item 1", result['complementary_item_1'])
            col2.metric("Complementary Item 2", result['complementary_item_2'])
            col3.metric("AI Confidence Score", f"{result['confidence_score']}%")

with tab2:
    st.header("Task 2: Automated Marketplace Catalog De-duplication")
    if st.button("Run SQL Deduplication Pipeline"):
        conn = get_db_connection()
        query = """
            SELECT r.listing_id, r.vendor_name, r.raw_product_title, p.clean_category_name AS master_category
            FROM raw_marketplace_listings r
            JOIN products_catalog p ON r.category_id = p.category_id
        """
        df = pd.read_sql(query, conn)
        conn.close()
        st.success("✨ Catalog parsed successfully via SQL JOIN mapping!")
        st.dataframe(df, use_container_width=True)

with tab3:
    st.header("Task 3: Reverse Semantic Search & Indexing")
    search_query = st.text_input("Enter search criteria:", placeholder="e.g., Shirt")
    if search_query:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT raw_product_title, vendor_name FROM raw_marketplace_listings WHERE raw_product_title LIKE ?", (f"%{search_query}%",))
        results = cursor.fetchall()
        conn.close()
        if results:
            for idx, row in enumerate(results, 1):
                st.info(f"{idx}. {row['raw_product_title']} (Vendor: {row['vendor_name']})")
        else:
            st.warning("No matches found in database.")