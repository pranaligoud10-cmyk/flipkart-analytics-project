import math

import pandas as pd
import plotly.express as px
import streamlit as st
from sqlalchemy import bindparam, create_engine, text
from sqlalchemy.engine import URL
from streamlit_option_menu import option_menu

st.set_page_config(page_title="Flipkart Analytics", page_icon="🛒", layout="wide")

TABLE = "flipkart_other_products"


# ----------------------------------------------------------------------------
# Database connection and helpers
# ----------------------------------------------------------------------------
@st.cache_resource
def get_engine():
    cfg = st.secrets["mysql"]
    url = URL.create(
        "mysql+pymysql",
        username=cfg["user"],
        password=cfg["password"],
        host=cfg["host"],
        port=int(cfg["port"]),
        database=cfg["database"],
    )
    return create_engine(url, pool_pre_ping=True)


engine = get_engine()


@st.cache_resource
def ensure_seller_view():
    """Create the seller_summary view (needed for Q15) if it is missing."""
    with engine.begin() as conn:
        conn.execute(
            text(
                """
                CREATE OR REPLACE VIEW seller_summary AS
                SELECT seller_name,
                       ROUND(AVG(rating), 2) AS seller_avg_rating,
                       SUM(num_reviews) AS seller_total_reviews
                FROM seller_performance
                GROUP BY seller_name
                """
            )
        )
    return True


def to_numbers(df):
    """Convert Decimal/object columns that hold numbers into real numbers."""
    for col in df.columns:
        if df[col].dtype == object:
            try:
                df[col] = pd.to_numeric(df[col])
            except (ValueError, TypeError):
                pass
    return df


def run_query(sql, params=None, expanding=()):
    stmt = text(sql)
    if expanding:
        stmt = stmt.bindparams(*[bindparam(k, expanding=True) for k in expanding])
    with engine.connect() as conn:
        df = pd.read_sql(stmt, conn, params=params)
    return to_numbers(df)


@st.cache_data(ttl=600, show_spinner=False)
def q(sql):
    """Cached query for fixed SQL (dashboard, dropdown options, SQL explorer)."""
    return run_query(sql)


def show_fig(fig):
    fig.update_layout(margin=dict(l=10, r=10, t=50, b=10))
    try:
        st.plotly_chart(fig, width="stretch")
    except TypeError:
        st.plotly_chart(fig, use_container_width=True)


def show_df(df, height=None):
    kwargs = {"hide_index": True}
    if height:
        kwargs["height"] = height
    try:
        st.dataframe(df, width="stretch", **kwargs)
    except TypeError:
        st.dataframe(df, use_container_width=True, **kwargs)


def rating_category(r):
    if r >= 4.5:
        return "Excellent"
    if r >= 4.0:
        return "Good"
    return "Average"


try:
    ensure_seller_view()
except Exception as exc:  # the app still works without the view
    st.sidebar.warning(f"Could not create seller_summary view: {exc}")

    # ----------------------------------------------------------------------------
# Predefined SQL queries (the same 15 questions as sql/queries.sql)
# ----------------------------------------------------------------------------
QUERIES = {
    "Q1 - Total listings and average rating": {
        "sql": """SELECT COUNT(*) AS total_listings,
       ROUND(AVG(rating), 2) AS avg_rating
FROM flipkart_other_products""",
    },
    "Q2 - Minimum, maximum and average retail price": {
        "sql": """SELECT MIN(retail_price) AS min_price,
       MAX(retail_price) AS max_price,
       ROUND(AVG(retail_price), 2) AS avg_price
FROM flipkart_other_products""",
    },
    "Q3 - Minimum, maximum and average discount percentage": {
        "sql": """SELECT MIN(discount_percentage) AS min_discount,
       MAX(discount_percentage) AS max_discount,
       ROUND(AVG(discount_percentage), 2) AS avg_discount
FROM flipkart_other_products""",
    },
    "Q4 - Products with discount greater than 30%": {
        "sql": """SELECT product_id, product_name, category, brand,
       retail_price, discount_price, discount_percentage
FROM flipkart_other_products
WHERE discount_percentage > 30
ORDER BY discount_percentage DESC
LIMIT 1000""",
        "note": "Showing the first 1,000 matching rows.",
    },
    "Q5 - Products with rating 4.0 or higher": {
        "sql": """SELECT product_id, product_name, category, brand, rating, num_reviews
FROM flipkart_other_products
WHERE rating >= 4.0
ORDER BY rating DESC
LIMIT 1000""",
        "note": "Showing the first 1,000 matching rows.",
    },
    "Q6 - Listings per category and sub-category": {
        "sql": """SELECT category, sub_category, COUNT(*) AS total_listings
FROM flipkart_other_products
GROUP BY category, sub_category
ORDER BY total_listings DESC""",
    },
    "Q7 - Average discount percentage per category": {
        "sql": """SELECT category, ROUND(AVG(discount_percentage), 2) AS avg_discount_pct
FROM flipkart_other_products
GROUP BY category
ORDER BY avg_discount_pct DESC""",
    },
    "Q8 - Categories with more than 100 listings": {
        "sql": """SELECT category, COUNT(*) AS total_listings
FROM flipkart_other_products
GROUP BY category
HAVING COUNT(*) > 100""",
    },
    "Q9 - Brands with more than 10 listings": {
        "sql": """SELECT brand, COUNT(*) AS total_listings
FROM flipkart_other_products
GROUP BY brand
HAVING COUNT(*) > 10
ORDER BY total_listings DESC""",
    },
    "Q10 - Top 10 products by discount percentage": {
        "sql": """SELECT product_id, product_name, category, brand,
       retail_price, discount_price, discount_percentage
FROM flipkart_other_products
ORDER BY discount_percentage DESC
LIMIT 10""",
    },
    "Q11 - Compare sellers by average rating and total reviews": {
        "sql": """SELECT seller_name,
       ROUND(AVG(rating), 2) AS avg_rating,
       SUM(num_reviews) AS total_reviews
FROM seller_performance
GROUP BY seller_name
ORDER BY avg_rating DESC""",
    },
    "Q12 - Sellers with more than 10,000 reviews in total": {
        "sql": """SELECT seller_name,
       SUM(num_reviews) AS total_reviews
FROM seller_performance
GROUP BY seller_name
HAVING SUM(num_reviews) > 10000
ORDER BY total_reviews DESC""",
    },
    "Q13 - Discount price above the average (subquery)": {
        "sql": """SELECT product_id, product_name, category, brand, discount_price
FROM flipkart_other_products
WHERE discount_price > (SELECT AVG(discount_price) FROM flipkart_other_products)
ORDER BY discount_price DESC
LIMIT 1000""",
        "note": "Showing the first 1,000 matching rows.",
    },
    "Q14 - Combine the three tables (UNION ALL)": {
        "sql": """(SELECT product_id, product_name, category, sub_category, brand,
        retail_price, discount_price, discount_percentage,
        rating, num_reviews, seller_name, stock_status,
        'flipkart_other_products' AS source_table
 FROM flipkart_other_products LIMIT 5)
UNION ALL
(SELECT product_id, product_name, category, sub_category, brand,
        retail_price, discount_price, discount_percentage,
        rating, num_reviews, NULL, NULL,
        'category_catalog'
 FROM category_catalog LIMIT 5)
UNION ALL
(SELECT product_id, product_name, NULL, NULL, NULL,
        NULL, NULL, NULL,
        rating, num_reviews, seller_name, stock_status,
        'seller_performance'
 FROM seller_performance LIMIT 5)""",
        "note": "Sample of 5 rows from each table. NULL marks columns a table does not have.",
    },
    "Q14b - Row count of each table in the UNION ALL": {
        "sql": """SELECT source_table, COUNT(*) AS total_rows
FROM (
    SELECT 'flipkart_other_products' AS source_table FROM flipkart_other_products
    UNION ALL
    SELECT 'category_catalog' FROM category_catalog
    UNION ALL
    SELECT 'seller_performance' FROM seller_performance
) AS combined
GROUP BY source_table""",
    },
    "Q15 - Seller summary view joined to product listings": {
        "sql": """SELECT p.product_name,
       p.rating AS product_rating,
       p.num_reviews AS review_count,
       p.stock_status,
       s.seller_avg_rating,
       s.seller_total_reviews
FROM flipkart_other_products p
JOIN seller_summary s
  ON p.seller_name = s.seller_name
LIMIT 1000""",
        "note": "Showing the first 1,000 rows of the join (33,334 in total).",
    },
}

# ----------------------------------------------------------------------------
# Sidebar menu
# ----------------------------------------------------------------------------
with st.sidebar:
    page = option_menu(
        "Flipkart Analytics",
        ["Dashboard", "Data Explorer", "CRUD Operations", "SQL Query Explorer"],
        icons=["bar-chart", "search", "pencil-square", "terminal"],
        default_index=0,
    )

st.title(f"🛒 {page}")


# ----------------------------------------------------------------------------
# Page 1: Dashboard
# ----------------------------------------------------------------------------
def page_dashboard():
    kpi = q(
        f"""SELECT COUNT(*) AS total_products,
                   ROUND(AVG(rating), 2) AS avg_rating,
                   ROUND(AVG(discount_percentage), 2) AS avg_discount,
                   ROUND(AVG(retail_price), 2) AS avg_retail_price,
                   ROUND(AVG(discount_price), 2) AS avg_discount_price
            FROM {TABLE}"""
    ).iloc[0]

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total products", f"{int(kpi['total_products']):,}")
    c2.metric("Average rating", f"{float(kpi['avg_rating']):.2f}")
    c3.metric("Average discount", f"{float(kpi['avg_discount']):.2f}%")
    c4.metric("Average retail price", f"₹{float(kpi['avg_retail_price']):,.0f}")

    tab1, tab2, tab3, tab4 = st.tabs(
        ["Overview", "Category and Brand", "Pricing and Discount", "Seller and Stock"]
    )

    with tab1:
        left, right = st.columns(2)
        cat = q(f"SELECT category, COUNT(*) AS products FROM {TABLE} GROUP BY category ORDER BY products DESC")
        with left:
            show_fig(px.bar(cat, x="category", y="products", text="products", title="Products by category"))
        stock = q(f"SELECT stock_status, COUNT(*) AS products FROM {TABLE} GROUP BY stock_status")
        with right:
            show_fig(px.pie(stock, names="stock_status", values="products", hole=0.4, title="Stock status"))
        rc = q(f"SELECT rating_category, COUNT(*) AS products FROM {TABLE} GROUP BY rating_category")
        order = {"rating_category": ["Average", "Good", "Excellent"]}
        show_fig(px.bar(rc, x="rating_category", y="products", text="products",
                        category_orders=order, title="Products by rating category"))

    with tab2:
        left, right = st.columns(2)
        sub = q(f"SELECT sub_category, COUNT(*) AS products FROM {TABLE} GROUP BY sub_category ORDER BY products DESC")
        with left:
            show_fig(px.bar(sub, x="sub_category", y="products", title="Products by sub-category"))
        brand = q(f"SELECT brand, category, COUNT(*) AS products FROM {TABLE} GROUP BY brand, category ORDER BY products DESC")
        with right:
            show_fig(px.bar(brand, x="brand", y="products", color="category", title="Listings by brand"))
        st.caption("Each brand sells in exactly one category in this dataset.")

    with tab3:
        left, right = st.columns(2)
        price = q(
            f"""SELECT category,
                       ROUND(AVG(retail_price), 2) AS avg_retail_price,
                       ROUND(AVG(discount_price), 2) AS avg_discount_price
                FROM {TABLE} GROUP BY category"""
        )
        long_price = price.melt(id_vars="category", var_name="price_type", value_name="average_price")
        with left:
            show_fig(px.bar(long_price, x="category", y="average_price", color="price_type",
                            barmode="group", title="Average retail vs discount price"))
        disc = q(
            f"""SELECT category, ROUND(AVG(discount_percentage), 2) AS avg_discount
                FROM {TABLE} GROUP BY category ORDER BY avg_discount DESC"""
        )
        with right:
            show_fig(px.bar(disc, x="category", y="avg_discount", text="avg_discount",
                            title="Average discount percentage by category"))

        pct = q(f"SELECT discount_percentage FROM {TABLE}")
        bins = list(range(0, 101, 10))
        labels = [f"{a}-{a + 10}%" for a in bins[:-1]]
        pct["discount_range"] = pd.cut(pct["discount_percentage"], bins=bins, labels=labels, include_lowest=True)
        ranges = pct["discount_range"].value_counts().sort_index().reset_index()
        ranges.columns = ["discount_range", "products"]
        show_fig(px.bar(ranges, x="discount_range", y="products", title="Products by discount range"))

        st.subheader("Top 10 products by discount amount")
        top = q(
            f"""SELECT product_id, product_name, category, brand, retail_price,
                       discount_price, discount_amount, discount_percentage
                FROM {TABLE} ORDER BY discount_amount DESC LIMIT 10"""
        )
        show_df(top)

    with tab4:
        left, right = st.columns(2)
        sc = q(f"SELECT seller_name, COUNT(*) AS listings FROM {TABLE} GROUP BY seller_name ORDER BY listings DESC")
        with left:
            show_fig(px.bar(sc, x="seller_name", y="listings", title="Listings by seller"))
        sr = q("SELECT seller_name, ROUND(AVG(rating), 3) AS avg_rating FROM seller_performance GROUP BY seller_name ORDER BY avg_rating DESC")
        with right:
            show_fig(px.bar(sr, x="seller_name", y="avg_rating", title="Average seller rating",
                            range_y=[3.5, 4.5]))
        st.caption("The rating axis starts at 3.5 so small differences are visible; all sellers are close to 4.0.")
        ss = q(f"SELECT seller_name, stock_status, COUNT(*) AS products FROM {TABLE} GROUP BY seller_name, stock_status")
        ss["percent"] = (ss["products"] / ss.groupby("seller_name")["products"].transform("sum") * 100).round(1)
        show_fig(px.bar(ss, x="seller_name", y="percent", color="stock_status",
                        title="Stock status by seller (%)"))


# ----------------------------------------------------------------------------
# Page 2: Data Explorer
# ----------------------------------------------------------------------------
@st.cache_data(ttl=300, show_spinner=False)
def get_filtered(where_sql, params, expanding):
    return run_query(
        f"SELECT * FROM {TABLE} WHERE {where_sql} ORDER BY product_id",
        params=params,
        expanding=expanding,
    )


def page_explorer():
    sub_map = q(f"SELECT DISTINCT category, sub_category FROM {TABLE} ORDER BY category, sub_category")
    all_cats = sorted(sub_map["category"].unique())
    all_brands = q(f"SELECT DISTINCT brand FROM {TABLE} ORDER BY brand")["brand"].tolist()
    all_sellers = q(f"SELECT DISTINCT seller_name FROM {TABLE} ORDER BY seller_name")["seller_name"].tolist()
    all_stock = q(f"SELECT DISTINCT stock_status FROM {TABLE} ORDER BY stock_status")["stock_status"].tolist()
    bounds = q(f"SELECT MIN(retail_price) AS pmin, MAX(retail_price) AS pmax FROM {TABLE}").iloc[0]
    pmin = float(math.floor(float(bounds["pmin"])))
    pmax = float(math.ceil(float(bounds["pmax"])))

    st.caption("Leave a filter empty to include everything.")
    c1, c2, c3 = st.columns(3)
    cats = c1.multiselect("Category", all_cats)
    sub_options = sorted(sub_map[sub_map["category"].isin(cats)]["sub_category"].unique()) if cats else sorted(sub_map["sub_category"].unique())
    subs = c2.multiselect("Sub-category", sub_options)
    brands = c3.multiselect("Brand", all_brands)

    c4, c5 = st.columns(2)
    sellers = c4.multiselect("Seller", all_sellers)
    stocks = c5.multiselect("Stock status", all_stock)

    c6, c7, c8 = st.columns(3)
    rating_rng = c6.slider("Rating", 0.0, 5.0, (0.0, 5.0), step=0.1)
    price_rng = c7.slider("Retail price (₹)", pmin, pmax, (pmin, pmax), step=100.0)
    disc_rng = c8.slider("Discount (%)", 0.0, 100.0, (0.0, 100.0), step=1.0)

    where = [
        "rating BETWEEN :rmin AND :rmax",
        "retail_price BETWEEN :pmin AND :pmax",
        "discount_percentage BETWEEN :dmin AND :dmax",
    ]
    params = {
        "rmin": rating_rng[0], "rmax": rating_rng[1],
        "pmin": price_rng[0], "pmax": price_rng[1],
        "dmin": disc_rng[0], "dmax": disc_rng[1],
    }
    expanding = []
    for column, key, values in [
        ("category", "cats", cats),
        ("sub_category", "subs", subs),
        ("brand", "brands", brands),
        ("seller_name", "sellers", sellers),
        ("stock_status", "stocks", stocks),
    ]:
        if values:
            where.append(f"{column} IN :{key}")
            params[key] = list(values)
            expanding.append(key)

    df = get_filtered(" AND ".join(where), params, tuple(expanding))

    m1, m2, m3 = st.columns(3)
    m1.metric("Matching products", f"{len(df):,}")
    if len(df):
        m2.metric("Average rating", f"{df['rating'].mean():.2f}")
        m3.metric("Average discount", f"{df['discount_percentage'].mean():.2f}%")

    if df.empty:
        st.warning("No products match these filters.")
        return

    show_df(df.head(1000), height=450)
    if len(df) > 1000:
        st.caption(f"Showing the first 1,000 of {len(df):,} rows. The download contains all of them.")
    st.download_button(
        "⬇️ Download filtered data as CSV",
        data=df.to_csv(index=False).encode("utf-8"),
        file_name="filtered_products.csv",
        mime="text/csv",
    )

  # ----------------------------------------------------------------------------
# Page 3: CRUD Operations
# ----------------------------------------------------------------------------
def get_row(pid):
    return run_query(f"SELECT * FROM {TABLE} WHERE product_id = :pid", {"pid": int(pid)})


def derived_fields(retail, discount):
    amount = round(retail - discount, 2)
    pct = round(amount / retail * 100, 2) if retail else 0.0
    return amount, pct


def page_crud():
    st.warning(
        "These forms change the live MySQL database. For demos, create a test product "
        "and delete it afterwards, so the original data stays intact."
    )
    sub_map = q(f"SELECT DISTINCT category, sub_category FROM {TABLE} ORDER BY category, sub_category")
    all_cats = sorted(sub_map["category"].unique())
    all_brands = q(f"SELECT DISTINCT brand FROM {TABLE} ORDER BY brand")["brand"].tolist()
    all_sellers = q(f"SELECT DISTINCT seller_name FROM {TABLE} ORDER BY seller_name")["seller_name"].tolist()
    all_stock = ["In Stock", "Limited Stock", "Out of Stock"]

    t_create, t_read, t_update, t_delete = st.tabs(["Create", "Read", "Update", "Delete"])

    # ---- Create
    with t_create:
        st.subheader("Add a new product")
        category = st.selectbox("Category", all_cats, key="c_cat")
        sub_options = sorted(sub_map[sub_map["category"] == category]["sub_category"].unique())
        with st.form("create_form"):
            name = st.text_input("Product name")
            c1, c2 = st.columns(2)
            sub_category = c1.selectbox("Sub-category", sub_options)
            brand = c2.selectbox("Brand", all_brands)
            c3, c4 = st.columns(2)
            retail = c3.number_input("Retail price (₹)", min_value=1.0, value=1000.0, step=100.0)
            discount = c4.number_input("Discount price (₹)", min_value=1.0, value=800.0, step=100.0)
            c5, c6 = st.columns(2)
            rating = c5.number_input("Rating (0-5)", min_value=0.0, max_value=5.0, value=4.0, step=0.1)
            reviews = c6.number_input("Number of reviews", min_value=0, value=0, step=1)
            c7, c8 = st.columns(2)
            seller = c7.selectbox("Seller", all_sellers)
            stock = c8.selectbox("Stock status", all_stock)
            submitted = st.form_submit_button("Add product")

        if submitted:
            if not name.strip():
                st.error("Please enter a product name.")
            elif discount > retail:
                st.error("Discount price cannot be higher than the retail price.")
            else:
                amount, pct = derived_fields(retail, discount)
                with engine.begin() as conn:
                    new_id = conn.execute(text(f"SELECT COALESCE(MAX(product_id), 0) + 1 FROM {TABLE}")).scalar()
                    conn.execute(
                        text(
                            f"""INSERT INTO {TABLE}
                                (product_id, product_name, category, sub_category, brand,
                                 retail_price, discount_price, discount_percentage,
                                 discount_amount, price_difference, rating, num_reviews,
                                 seller_name, stock_status, rating_category)
                                VALUES (:id, :name, :cat, :sub, :brand, :retail, :disc, :pct,
                                        :amount, :amount, :rating, :reviews, :seller, :stock, :rcat)"""
                        ),
                        {
                            "id": int(new_id), "name": name.strip(), "cat": category,
                            "sub": sub_category, "brand": brand, "retail": retail,
                            "disc": discount, "pct": pct, "amount": amount,
                            "rating": float(rating), "reviews": int(reviews),
                            "seller": seller, "stock": stock,
                            "rcat": rating_category(float(rating)),
                        },
                    )
                st.cache_data.clear()
                st.success(f"Product added with ID {int(new_id)}.")

    # ---- Read
    with t_read:
        st.subheader("Find products")
        mode = st.radio("Search by", ["Latest products", "Product ID", "Name contains"], horizontal=True)
        if mode == "Latest products":
            df = run_query(f"SELECT * FROM {TABLE} ORDER BY product_id DESC LIMIT 20")
        elif mode == "Product ID":
            pid = st.number_input("Product ID", min_value=1, step=1, value=None, key="r_pid")
            df = get_row(pid) if pid else pd.DataFrame()
        else:
            term = st.text_input("Part of the product name")
            df = (
                run_query(
                    f"SELECT * FROM {TABLE} WHERE product_name LIKE :term ORDER BY product_id LIMIT 200",
                    {"term": f"%{term.strip()}%"},
                )
                if term.strip()
                else pd.DataFrame()
            )
        if df.empty:
            st.info("Nothing to show yet.")
        else:
            st.caption(f"{len(df)} row(s)")
            show_df(df)

    # ---- Update
    with t_update:
        st.subheader("Update a product")
        pid = st.number_input("Product ID to update", min_value=1, step=1, value=None, key="u_pid")
        if pid:
            row = get_row(pid)
            if row.empty:
                st.warning("No product with that ID.")
            else:
                r = row.iloc[0]
                st.caption(f"Editing: {r['product_name']}")
                with st.form(f"update_form_{int(pid)}"):
                    c1, c2 = st.columns(2)
                    retail = c1.number_input("Retail price (₹)", min_value=1.0, value=float(r["retail_price"]), step=100.0)
                    discount = c2.number_input("Discount price (₹)", min_value=1.0, value=float(r["discount_price"]), step=100.0)
                    c3, c4 = st.columns(2)
                    rating = c3.number_input("Rating (0-5)", min_value=0.0, max_value=5.0, value=float(r["rating"]), step=0.1)
                    reviews = c4.number_input("Number of reviews", min_value=0, value=int(r["num_reviews"]), step=1)
                    stock = st.selectbox(
                        "Stock status", all_stock,
                        index=all_stock.index(r["stock_status"]) if r["stock_status"] in all_stock else 0,
                    )
                    go = st.form_submit_button("Save changes")
                if go:
                    if discount > retail:
                        st.error("Discount price cannot be higher than the retail price.")
                    else:
                        amount, pct = derived_fields(retail, discount)
                        with engine.begin() as conn:
                            conn.execute(
                                text(
                                    f"""UPDATE {TABLE}
                                        SET retail_price = :retail, discount_price = :disc,
                                            discount_percentage = :pct, discount_amount = :amount,
                                            price_difference = :amount, rating = :rating,
                                            num_reviews = :reviews, stock_status = :stock,
                                            rating_category = :rcat
                                        WHERE product_id = :pid"""
                                ),
                                {
                                    "retail": retail, "disc": discount, "pct": pct,
                                    "amount": amount, "rating": float(rating),
                                    "reviews": int(reviews), "stock": stock,
                                    "rcat": rating_category(float(rating)), "pid": int(pid),
                                },
                            )
                        st.cache_data.clear()
                        st.success("Product updated.")
                        show_df(get_row(pid))

    # ---- Delete
    with t_delete:
        st.subheader("Delete a product")
        pid = st.number_input("Product ID to delete", min_value=1, step=1, value=None, key="d_pid")
        if pid:
            row = get_row(pid)
            if row.empty:
                st.warning("No product with that ID.")
            else:
                show_df(row)
                sure = st.checkbox("Yes, delete this product permanently", key=f"d_sure_{int(pid)}")
                if st.button("Delete product", disabled=not sure):
                    with engine.begin() as conn:
                        conn.execute(text(f"DELETE FROM {TABLE} WHERE product_id = :pid"), {"pid": int(pid)})
                    st.cache_data.clear()
                    st.success(f"Product {int(pid)} deleted.")


# ----------------------------------------------------------------------------
# Page 4: SQL Query Explorer
# ----------------------------------------------------------------------------
def page_sql():
    st.caption("Pick one of the predefined queries, read the SQL, and run it against MySQL.")
    choice = st.selectbox("Query", list(QUERIES.keys()))
    item = QUERIES[choice]
    st.code(item["sql"], language="sql")
    if item.get("note"):
        st.info(item["note"])
    if st.button("▶ Run query", type="primary"):
        try:
            df = run_query(item["sql"])
        except Exception as exc:
            st.error(f"Query failed: {exc}")
            return
        st.success(f"{len(df):,} row(s) returned")
        show_df(df)
        st.download_button(
            "⬇️ Download result as CSV",
            data=df.to_csv(index=False).encode("utf-8"),
            file_name="query_result.csv",
            mime="text/csv",
        )


# ----------------------------------------------------------------------------
# Router
# ----------------------------------------------------------------------------
if page == "Dashboard":
    page_dashboard()
elif page == "Data Explorer":
    page_explorer()
elif page == "CRUD Operations":
    page_crud()
else:
    page_sql()

