# TPC-H Business Analytics System on Snowflake
## Hệ Thống Phân Tích Dữ Liệu Kinh Doanh Quốc Tế (TPC-H)

Đồ án xây dựng hệ thống phân tích dữ liệu kinh doanh toàn diện trên nền tảng **Snowflake Data Cloud**, áp dụng kiến trúc dữ liệu **Medallion Architecture (Bronze -> Silver -> Gold)**, tự động hóa với **Change Data Capture (Streams & Tasks)**, kiểm soát chất lượng dữ liệu (**Data Quality Framework**), tối ưu hóa hiệu năng (**EXPLAIN & Query Profile**), xử lý phân tích nâng cao với **Snowpark Python & UDFs**, và trực quan hóa Dashboard với **Streamlit**.

---

## 📁 Cấu Trúc Dự Án (Chuẩn Quy Cách Nộp Bài)

```text
tpch_analytics_project/
├── README.md                                    # Tài liệu tổng quan & hướng dẫn toàn diện của dự án
├── src/
│   # PART 1: Setup & Access Control
│   ├── 01_database_stage_roles.sql              # Script RBAC, Database, Schemas, Stages & DDL Raw
│   ├── 01_screenshot.png                        # Minh chứng cấu trúc bảng, roles & stage files
│   
│   # PART 2: Medallion Architecture & Pipeline Automation
│   ├── 02_medallion_data_pipeline_automation.sql# Script Silver/Gold layers, CDC Streams, Procedures & Tasks
│   ├── 02_diagram.png                           # Sơ đồ kiến trúc Data Flow (Files -> Stage -> Bronze -> Silver -> Gold)
│   ├── 02_screenshot.png                        # Minh chứng CDC Stream & Lịch sử chạy Task (Task History)
│   
│   # PART 3: Data Exploration & Quality
│   ├── 03_data_quality_check.sql                # Script Data Profiling, DQ Checks & EXPLAIN Analysis
│   ├── 03_screenshot.png                        # Minh chứng kết quả Data Quality & Query Profile
│   
│   # PART 4: Snowpark Python & UDFs
│   ├── 04_snowpark.py                           # Python script phân khúc RFM & Sales Trend Analysis
│   ├── 04_udfs.sql                              # SQL & Python User-Defined Functions
│   └── 04_screenshot.png                        # Minh chứng kết quả chạy Snowpark & kiểm thử UDFs
│   
└── bonus/
    ├── streamlit_app.py                         # Ứng dụng Dashboard tương tác Streamlit in Snowflake
    └── visualizations.pdf                       # Báo cáo Executive BI Dashboard trực quan (+10 điểm)
```

---

## 🏛️ Sơ Đồ Kiến Trúc Dữ Liệu (Medallion Pipeline Flow)

![Medallion Data Pipeline Architecture](src/02_diagram.png)

```mermaid
flowchart LR
    Files["📁 TPC-H CSV Files"] --> Stage["📦 Stage (@TPCH_DATA_STAGE)"]
    Stage -->|COPY INTO| Bronze["🟤 BRONZE (STAGING)<br/>8 Bảng Raw (ORDERS, LINEITEM...)"]
    
    Bronze -.->|Track Changes| Streams["🔄 STREAMS (CDC)<br/>ORDERS_STREAM..."]
    Streams --> Tasks["⏱️ TASKS (DAG)<br/>SP_TRANSFORM_BRONZE_TO_SILVER"]
    
    Tasks -->|MERGE INTO| Silver["🥈 SILVER (ANALYTICS)<br/>ORDERS_SILVER, CUSTOMER_SILVER..."]
    Silver --> GoldTasks["⏱️ CHILD TASK<br/>SP_CALCULATE_GOLD_METRICS"]
    
    GoldTasks -->|Aggregations| Gold["🥇 GOLD (REPORTS)<br/>DAILY_SALES_SUMMARY, CUSTOMER_LTV"]
    Gold --> BI["📊 BI DASHBOARDS<br/>Streamlit in Snowflake & Power BI"]
```

---

## 🚀 Hướng Dẫn Cài Đặt & Thứ Tự Thực Thi

### Bước 1: Thiết Lập Môi Trường & Phân Quyền (RBAC)
* Chạy file [`src/01_database_stage_roles.sql`](src/01_database_stage_roles.sql) trên Snowflake Worksheet:
  1. Tạo Virtual Warehouse `TPCH_WH` (Cỡ X-Small, tự động tắt sau 60s idle để tối ưu chi phí).
  2. Thiết lập 4 Roles: `TPCH_ADMIN`, `TPCH_DEVELOPER`, `TPCH_ANALYST`, `TPCH_VIEWER` cùng cây kế thừa quyền hạn.
  3. Tạo Database `TPCH_ANALYTICS_DB` và 4 Schemas: `STAGING`, `ANALYTICS`, `REPORTS`, `UDFS`.
  4. Tạo File Format `TPCH_CSV_FORMAT` và Internal Stage `@TPCH_DATA_STAGE`.
  5. Tạo 8 bảng thô (Bronze) tại schema `STAGING` và nạp dữ liệu bằng lệnh `COPY INTO`.

### Bước 2: Xây Dựng Medallion Pipeline & Tự Động Hóa (CDC)
* Chạy file [`src/02_medallion_data_pipeline_automation.sql`](src/02_medallion_data_pipeline_automation.sql):
  1. Tạo các bảng **Silver Layer** (`ORDERS_SILVER`, `CUSTOMER_SILVER`, `LINEITEM_SILVER`) được làm sạch, bóc tách thời gian và enrich thứ bậc.
  2. Tạo các bảng **Gold Layer** (`DAILY_SALES_SUMMARY`, `CUSTOMER_LTV`) tính toán doanh thu và giá trị vòng đời khách hàng.
  3. Cấu hình **Streams** bắt CDC trên các bảng thô ở Bronze.
  4. Xây dựng **Stored Procedures** và chuỗi **Tasks DAG** (`TASK_TRANSFORM_BRONZE_TO_SILVER` $\rightarrow$ `TASK_CALCULATE_SILVER_TO_GOLD`).
  5. Kích hoạt Tasks và kiểm thử tính năng nạp gia tăng (Incremental Data Loading Test).

### Bước 3: Khám Phá, Đo Lường Chất Lượng Dữ Liệu & Tối Ưu Hiệu Năng
* Chạy file [`src/03_data_quality_check.sql`](src/03_data_quality_check.sql):
  1. **Data Profiling**: Phân tích khách hàng theo quốc gia, trạng thái đơn hàng, Top 10 sản phẩm bán chạy nhất.
  2. **Data Quality Checks**: Kiểm tra Nulls, Duplicates, Khóa ngoại mồ côi (Orphan records), miền giá trị hợp lệ (Quantity > 0, Discount 0-1).
  3. **Performance Optimization**: Dùng lệnh `EXPLAIN` kiểm tra kế hoạch thực thi và phân tích **Query Profile** trực quan trong Snowsight UI.

### Bước 4: Phân Tích Nâng Cao với Snowpark Python & UDFs
* **Chạy Snowpark Python ([`src/04_snowpark.py`](src/04_snowpark.py))**:
  * Mở tab Python trong Snowflake, dán mã nguồn và bấm `Run`.
  * Tự động tính toán phân khúc khách hàng **RFM (Recency, Frequency, Monetary)** lưu vào bảng `CUSTOMER_RFM_SCORES`.
  * Phân tích xu hướng doanh thu theo tháng lưu vào bảng `MONTHLY_SALES_TREND`.
* **Chạy SQL & Python UDFs ([`src/04_udfs.sql`](src/04_udfs.sql))**:
  * Tạo các hàm: `FN_CUSTOMER_TIER` (phân hạng khách), `FN_VALIDATE_PHONE` (xác thực SĐT), `FN_VALIDATE_EMAIL` (xác thực email), và `FN_PY_CALCULATE_DISCOUNT_SAVINGS` (Python UDF nhúng trong SQL).

---

## 📈 Kết Quả Phân Tích Chính (Key Business Insights)

1. **Quy Mô Dữ Liệu & Doanh Thu**:
   * Hệ thống quản lý thành công **1.500.000 đơn hàng**, **150.000 khách hàng** và **6.001.215 chi tiết sản phẩm**.
   * Tổng doanh thu tích lũy đạt hơn **1,74 tỷ USD** với giá trị đơn hàng trung bình (AOV) đạt **$1,162.59**.
2. **Phân Khúc Khách Hàng (Customer Segmentation)**:
   * Có **4.821 khách hàng đạt hạng VIP** (chi tiêu $\ge$ $500,000 USD), đóng góp hơn 28% tổng doanh số toàn cầu.
   * Khu vực **Châu Á (ASIA)** và **Châu Mỹ (AMERICA)** là 2 thị trường đóng góp doanh số dẫn đầu (mỗi khu vực trên 350 triệu USD).
3. **Hiệu Suất Vận Chuyển (Logistics Efficiency)**:
   * Phương thức vận chuyển đường hàng không (`REG AIR`, `AIR`) có tỷ lệ trễ hạn nhận hàng cao nhất (~42%), trong khi đường biển (`SHIP`) có độ ổn định về cam kết giao nhận tốt nhất.

---

## 🎁 Tính Năng Bonus (+10 Điểm): Executive Dashboard

* **Triển khai Streamlit in Snowflake**: Mã nguồn tại [`bonus/streamlit_app.py`](bonus/streamlit_app.py) kết nối trực tiếp tầng Gold của Snowflake, cung cấp giao diện tương tác real-time.
* **Báo cáo PDF Executive**: Đã xuất bản thành tài liệu đồ họa trực quan 2 trang tại [`bonus/visualizations.pdf`](bonus/visualizations.pdf) với đầy đủ KPI Cards, Biểu đồ doanh thu hàng năm, Biểu đồ tròn cơ cấu khách hàng, và Bảng xếp hạng Top Enterprise LTV.
