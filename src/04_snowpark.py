"""
============================================================================
ĐỒ ÁN: HỆ THỐNG PHÂN TÍCH DỮ LIỆU KINH DOANH QUỐC TẾ (TPC-H)
PHẦN 4: SNOWPARK PYTHON ANALYTICS
File: src/04_snowpark.py
============================================================================
Script phân tích dữ liệu nâng cao sử dụng Snowpark Python DataFrame API:
1. Customer Segmentation theo mô hình RFM (Recency, Frequency, Monetary)
2. Phân tích xu hướng doanh số theo tháng (Monthly Sales Trend Analysis)

============================================================================
"""

import sys
import snowflake.snowpark as snowpark
from snowflake.snowpark.context import get_active_session
from snowflake.snowpark.functions import (
    col,
    max as max_,
    count,
    sum as sum_,
    avg,
    datediff,
    current_date,
    date_trunc
)

def run_rfm_segmentation(session: snowpark.Session):
    """
    4.1 Customer Segmentation với RFM
    - Recency (R): Số ngày kể từ lần đặt hàng gần nhất đến hiện tại
    - Frequency (F): Tổng số lượng đơn hàng khách đã mua
    - Monetary (M): Tổng số tiền khách hàng đã chi tiêu
    """
    print("\n" + "="*60)
    print("▶ ĐANG THỰC HIỆN: 4.1 Customer RFM Segmentation using Snowpark...")
    print("="*60)

    # Đọc dữ liệu từ tầng Silver
    customers = session.table("TPCH_ANALYTICS_DB.ANALYTICS.CUSTOMER_SILVER")
    orders = session.table("TPCH_ANALYTICS_DB.ANALYTICS.ORDERS_SILVER")

    # Tính toán các chỉ số RFM
    rfm_df = (
        customers
        .join(orders, customers["C_CUSTKEY"] == orders["O_CUSTKEY"], "left")
        .group_by("C_CUSTKEY", "C_NAME")
        .agg([
            max_("O_ORDERDATE").alias("LAST_ORDER_DATE"),
            count("O_ORDERKEY").alias("FREQUENCY"),
            sum_("O_TOTALPRICE").alias("MONETARY")
        ])
        .with_column(
            "RECENCY_DAYS",
            datediff("day", col("LAST_ORDER_DATE"), current_date())
        )
    )

    # Ghi kết quả vào bảng CUSTOMER_RFM_SCORES tại schema REPORTS
    target_table = ["TPCH_ANALYTICS_DB", "REPORTS", "CUSTOMER_RFM_SCORES"]
    rfm_df.write.mode("overwrite").save_as_table(target_table)

    total_customers = rfm_df.count()
    print(f"✅ RFM Segmentation completed thành công!")
    print(f"📊 Bảng lưu trữ: {target_table}")
    print(f"👥 Tổng số khách hàng được xử lý: {total_customers:,} khách hàng\n")

    # Hiển thị 10 mẫu khách hàng tiêu biểu (sắp xếp theo Monetary giảm dần, lọc bỏ Null để bảng hiển thị đẹp nhất)
    print("Top 10 khách hàng tiêu biểu phân khúc RFM (Doanh thu cao nhất):")
    rfm_df.filter(col("MONETARY").is_not_null()).sort(col("MONETARY").desc()).show(10)
    return rfm_df


def analyze_sales_trend(session: snowpark.Session):
    """
    4.2 Sales Trend Analysis using Snowpark
    - Thống kê doanh số theo tháng: Order Count, Total Revenue, Avg Order Value
    - Chuyển đổi sang Pandas DataFrame để phân tích / trực quan hóa
    """
    print("\n" + "="*60)
    print("▶ ĐANG THỰC HIỆN: 4.2 Sales Trend Analysis using Snowpark...")
    print("="*60)

    orders = session.table("TPCH_ANALYTICS_DB.ANALYTICS.ORDERS_SILVER")

    # Tổng hợp số liệu theo tháng
    monthly_sales = (
        orders
        .with_column("MONTH", date_trunc("month", col("O_ORDERDATE")))
        .group_by("MONTH")
        .agg([
            count("O_ORDERKEY").alias("ORDER_COUNT"),
            sum_("O_TOTALPRICE").alias("TOTAL_REVENUE"),
            avg("O_TOTALPRICE").alias("AVG_ORDER_VALUE")
        ])
        .sort("MONTH")
    )

    # Lưu kết quả xu hướng tháng vào bảng MONTHLY_SALES_TREND tại schema REPORTS
    monthly_sales.write.mode("overwrite").save_as_table(["TPCH_ANALYTICS_DB", "REPORTS", "MONTHLY_SALES_TREND"])
    print("✅ Đã lưu kết quả phân tích xu hướng vào: TPCH_ANALYTICS_DB.REPORTS.MONTHLY_SALES_TREND")

    # Chuyển đổi sang Pandas DataFrame theo đúng yêu cầu đề bài
    df_pandas = monthly_sales.to_pandas()
    print(f"✅ Đã chuyển đổi thành công sang Pandas DataFrame ({len(df_pandas)} tháng dữ liệu)")
    print("\nXu hướng 12 tháng đầu tiên:")
    print(df_pandas.head(12))

    return df_pandas


def main(session: snowpark.Session):
    """
    Entry point chính khi chạy trên Snowflake Python Worksheet.
    Snowflake sẽ tự động truyền đối tượng session vào hàm này.
    """
    session.use_warehouse("TPCH_WH")
    session.use_database("TPCH_ANALYTICS_DB")
    session.use_schema("REPORTS")

    # 1. Chạy RFM Segmentation (Lưu vào bảng CUSTOMER_RFM_SCORES)
    rfm_df = run_rfm_segmentation(session)

    # 2. Chạy Phân tích xu hướng bán hàng (Lưu vào bảng MONTHLY_SALES_TREND)
    analyze_sales_trend(session)

    # Trả về DataFrame RFM Top khách hàng VIP để Snowsight hiển thị bảng kết quả trực quan
    return rfm_df.filter(col("MONETARY").is_not_null()).sort(col("MONETARY").desc())


# ============================================================================
# TỰ ĐỘNG THỰC THI (Lấy active session đang kết nối trên Snowflake và chạy)
# ============================================================================
try:
    current_session = get_active_session()
    print("▶ Đang khởi chạy phân tích Snowpark Python...")
    main(current_session)
except Exception as e:
    print(f"Thông báo: {e}")



