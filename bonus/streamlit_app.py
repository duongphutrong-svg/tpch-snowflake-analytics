# ============================================================================
# ĐỒ ÁN: HỆ THỐNG PHÂN TÍCH DỮ LIỆU KINH DOANH QUỐC TẾ (TPC-H)
# PHẦN BONUS: STREAMLIT IN SNOWFLAKE (EXECUTIVE BI DASHBOARD)
# File: bonus/streamlit_app.py
# ============================================================================
# Cách triển khai:
# 1. Trên Snowflake Snowsight, vào mục Projects -> Streamlit -> Nhấp "+ Streamlit App"
# 2. Đặt tên: TPC-H Executive Business Dashboard
#    - Database: TPCH_ANALYTICS_DB
#    - Schema: REPORTS
#    - Warehouse: TPCH_WH
# 3. Copy toàn bộ code này dán vào và bấm "Run" ở góc trên bên phải!
# ============================================================================

import streamlit as st
import pandas as pd
from snowflake.snowpark.context import get_active_session

# Cấu hình giao diện Streamlit rộng rãi và hiện đại
st.set_page_config(
    page_title="TPC-H Business Analytics Dashboard",
    page_icon="📈",
    layout="wide"
)

# Lấy session đang chạy trên Snowflake
session = get_active_session()

# Tiêu đề Dashboard
st.title("🌐 TPC-H Global Business Analytics Dashboard")
st.markdown("Hệ thống trực quan hóa chỉ số kinh doanh toàn diện trên nền tảng **Snowflake & Medallion Architecture**")
st.markdown("---")

# 1. TẢI DỮ LIỆU TỪ CÁC BẢNG GOLD LAYER
@st.cache_data
def load_data():
    # Tải dữ liệu tổng quan doanh số theo ngày/tháng
    daily_sales = session.sql("""
        SELECT 
            SUMMARY_DATE, ORDER_YEAR, ORDER_MONTH,
            TOTAL_ORDERS, TOTAL_CUSTOMERS, TOTAL_REVENUE, AVG_ORDER_VALUE
        FROM TPCH_ANALYTICS_DB.REPORTS.DAILY_SALES_SUMMARY
        ORDER BY SUMMARY_DATE
    """).to_pandas()

    # Tải dữ liệu phân khúc khách hàng
    customer_ltv = session.sql("""
        SELECT 
            C_CUSTKEY, C_NAME, C_REGION_NAME, C_MKTSEGMENT,
            TOTAL_ORDERS, TOTAL_SPENT, AVG_ORDER_VALUE,
            CUSTOMER_TENURE_DAYS, CUSTOMER_TIER, IS_ACTIVE
        FROM TPCH_ANALYTICS_DB.REPORTS.CUSTOMER_LTV
    """).to_pandas()

    # Tải dữ liệu doanh số theo vùng miền từ Silver
    region_sales = session.sql("""
        SELECT 
            c.C_REGION_NAME,
            ROUND(SUM(o.O_TOTALPRICE), 2) AS TOTAL_REVENUE,
            COUNT(DISTINCT o.O_ORDERKEY) AS ORDER_COUNT
        FROM TPCH_ANALYTICS_DB.ANALYTICS.ORDERS_SILVER o
        JOIN TPCH_ANALYTICS_DB.ANALYTICS.CUSTOMER_SILVER c ON o.O_CUSTKEY = c.C_CUSTKEY
        GROUP BY c.C_REGION_NAME
        ORDER BY TOTAL_REVENUE DESC
    """).to_pandas()

    return daily_sales, customer_ltv, region_sales

daily_sales_df, customer_ltv_df, region_sales_df = load_data()

# 2. KHỐI THỐNG KÊ KPI CHÍNH (TOP METRIC CARDS)
total_revenue = daily_sales_df["TOTAL_REVENUE"].sum()
total_orders = daily_sales_df["TOTAL_ORDERS"].sum()
avg_order_val = daily_sales_df["AVG_ORDER_VALUE"].mean()
total_vips = len(customer_ltv_df[customer_ltv_df["CUSTOMER_TIER"] == "VIP"])

col1, col2, col3, col4 = st.columns(4)
col1.metric("💰 Tổng Doanh Thu", f"${total_revenue:,.2f}")
col2.metric("📦 Tổng Số Đơn Hàng", f"{total_orders:,}")
col3.metric("💳 Giá Trị Đơn Trung Bình", f"${avg_order_val:,.2f}")
col4.metric("👑 Khách Hàng Hạng VIP", f"{total_vips:,}")

st.markdown("---")

# 3. BIỂU ĐỒ DOANH THU THEO NĂM & THEO VÙNG MIỀN
col_left, col_right = st.columns(2)

with col_left:
    st.subheader("📈 Doanh Thu Theo Năm")
    yearly_sales = daily_sales_df.groupby("ORDER_YEAR")["TOTAL_REVENUE"].sum().reset_index()
    yearly_sales.columns = ["Năm", "Doanh Thu ($)"]
    st.bar_chart(yearly_sales.set_index("Năm"))

with col_right:
    st.subheader("🌍 Phân Bố Doanh Thu Theo Khu Vực")
    st.bar_chart(region_sales_df.set_index("C_REGION_NAME")["TOTAL_REVENUE"])

st.markdown("---")

# 4. PHÂN KHÚC KHÁCH HÀNG (CUSTOMER TIERS)
col_tier, col_mkt = st.columns(2)

with col_tier:
    st.subheader("👥 Phân Bố Hạng Khách Hàng (Tiers)")
    tier_counts = customer_ltv_df["CUSTOMER_TIER"].value_counts().reset_index()
    tier_counts.columns = ["Hạng Khách Hàng", "Số Lượng"]
    st.dataframe(tier_counts, use_container_width=True)

with col_mkt:
    st.subheader("🏢 Phân Khúc Thị Trường (Market Segment)")
    mkt_counts = customer_ltv_df["C_MKTSEGMENT"].value_counts().reset_index()
    mkt_counts.columns = ["Phân Khúc", "Số Lượng Khách Hàng"]
    st.dataframe(mkt_counts, use_container_width=True)

st.markdown("---")

# 5. BẢNG TOP 10 KHÁCH HÀNG CHI TIÊU KHỦNG NHẤT
st.subheader("🏆 Top 10 Khách Hàng Có Giá Trị Vòng Đời Lớn Nhất (Top LTV)")
top_customers = (
    customer_ltv_df
    .sort_values(by="TOTAL_SPENT", ascending=False)
    .head(10)[["C_CUSTKEY", "C_NAME", "C_REGION_NAME", "TOTAL_ORDERS", "TOTAL_SPENT", "CUSTOMER_TIER", "IS_ACTIVE"]]
)
top_customers.columns = ["Mã KH", "Tên Khách Hàng", "Khu Vực", "Số Đơn", "Tổng Tiền ($)", "Hạng", "Đang Hoạt Động"]
st.dataframe(top_customers, use_container_width=True)

st.success("✅ Dashboard được đồng bộ thời gian thực từ tầng Gold Layer của Snowflake!")
