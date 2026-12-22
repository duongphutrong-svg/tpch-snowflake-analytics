-- ============================================================================
-- ĐỒ ÁN: HỆ THỐNG PHÂN TÍCH DỮ LIỆU KINH DOANH QUỐC TẾ (TPC-H)
-- PHẦN 4: USER-DEFINED FUNCTIONS (SQL & PYTHON UDFs)
-- File: src/04_udfs.sql
-- ============================================================================

USE ROLE TPCH_ADMIN;
USE WAREHOUSE TPCH_WH;
USE DATABASE TPCH_ANALYTICS_DB;
USE SCHEMA UDFS;

-- ============================================================================
-- 1. TẠO CÁC SQL UDFs
-- ============================================================================

-- UDF 1: Phân loại thứ hạng khách hàng theo tổng doanh thu chi tiêu (Customer Tier)
CREATE OR REPLACE FUNCTION FN_CUSTOMER_TIER(total_revenue NUMBER(15,2))
RETURNS VARCHAR(20)
COMMENT = 'Phân loại thứ hạng khách hàng: VIP, GOLD, SILVER, BRONZE, STANDARD'
AS
$$
    CASE 
        WHEN total_revenue >= 500000 THEN 'VIP'
        WHEN total_revenue >= 200000 THEN 'GOLD'
        WHEN total_revenue >= 100000 THEN 'SILVER'
        WHEN total_revenue >= 50000 THEN 'BRONZE'
        ELSE 'STANDARD'
    END
$$;

-- UDF 2: Xác thực tính hợp lệ của số điện thoại (Phone Number Validation)
-- Định dạng TPC-H quốc tế chuẩn: XX-XXX-XXX-XXXX (ví dụ: 15-123-456-7890)
CREATE OR REPLACE FUNCTION FN_VALIDATE_PHONE(phone_number VARCHAR)
RETURNS BOOLEAN
COMMENT = 'Kiểm tra tính hợp lệ của số điện thoại theo định dạng chuẩn quốc tế'
AS
$$
    REGEXP_LIKE(
        TRIM(phone_number), 
        '^([0-9]{1,3}-[0-9]{3}-[0-9]{3}-[0-9]{4}|\\+?[0-9]{10,15})$'
    )
$$;

-- UDF 3: Xác thực định dạng địa chỉ Email (Email Validation)
-- Kiểm tra cấu trúc username@domain.extension
CREATE OR REPLACE FUNCTION FN_VALIDATE_EMAIL(email VARCHAR)
RETURNS BOOLEAN
COMMENT = 'Kiểm tra tính hợp lệ của địa chỉ Email bằng Regex'
AS
$$
    REGEXP_LIKE(
        TRIM(email), 
        '^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\\.[A-Za-z]{2,}$'
    )
$$;


-- ============================================================================
-- 2. TẠO PYTHON UDF (ĐÁP ỨNG TIÊU CHÍ UDFs SQL & PYTHON CỦA BÀI HỌC)
-- ============================================================================

-- UDF 4 (Python): Tính toán số tiền tiết kiệm được từ chiết khấu và làm tròn
CREATE OR REPLACE FUNCTION FN_PY_CALCULATE_DISCOUNT_SAVINGS(price FLOAT, discount FLOAT)
RETURNS FLOAT
LANGUAGE PYTHON
RUNTIME_VERSION = '3.10'
HANDLER = 'calculate_savings'
COMMENT = 'Python UDF tính số tiền khách hàng tiết kiệm được từ chiết khấu'
AS
$$
def calculate_savings(price: float, discount: float) -> float:
    if price is None or discount is None:
        return 0.0
    savings = price * discount
    return round(savings, 2)
$$;


-- ============================================================================
-- 3. PHÂN QUYỀN SỬ DỤNG UDFs CHO DEVELOPER VÀ ANALYST
-- ============================================================================
GRANT USAGE ON SCHEMA TPCH_ANALYTICS_DB.UDFS TO ROLE TPCH_DEVELOPER;
GRANT USAGE ON SCHEMA TPCH_ANALYTICS_DB.UDFS TO ROLE TPCH_ANALYST;

GRANT USAGE ON FUNCTION FN_CUSTOMER_TIER(NUMBER) TO ROLE TPCH_DEVELOPER;
GRANT USAGE ON FUNCTION FN_CUSTOMER_TIER(NUMBER) TO ROLE TPCH_ANALYST;

GRANT USAGE ON FUNCTION FN_VALIDATE_PHONE(VARCHAR) TO ROLE TPCH_DEVELOPER;
GRANT USAGE ON FUNCTION FN_VALIDATE_PHONE(VARCHAR) TO ROLE TPCH_ANALYST;

GRANT USAGE ON FUNCTION FN_VALIDATE_EMAIL(VARCHAR) TO ROLE TPCH_DEVELOPER;
GRANT USAGE ON FUNCTION FN_VALIDATE_EMAIL(VARCHAR) TO ROLE TPCH_ANALYST;

GRANT USAGE ON FUNCTION FN_PY_CALCULATE_DISCOUNT_SAVINGS(FLOAT, FLOAT) TO ROLE TPCH_DEVELOPER;
GRANT USAGE ON FUNCTION FN_PY_CALCULATE_DISCOUNT_SAVINGS(FLOAT, FLOAT) TO ROLE TPCH_ANALYST;


-- ============================================================================
-- 4. KIỂM THỬ UDFs VỚI DỮ LIỆU THỰC TẾ (CHỤP SCREENSHOT NỘP BÀI)
-- ============================================================================

-- 4.1 Test UDF 1: Phân hạng khách hàng từ bảng CUSTOMER_LTV
SELECT 
    C_CUSTKEY,
    C_NAME,
    TOTAL_SPENT,
    FN_CUSTOMER_TIER(TOTAL_SPENT) AS COMPUTED_TIER,
    CUSTOMER_TIER AS STORED_TIER
FROM TPCH_ANALYTICS_DB.REPORTS.CUSTOMER_LTV
ORDER BY TOTAL_SPENT DESC
LIMIT 10;

-- 4.2 Test UDF 2 & UDF 3: Kiểm tra tính hợp lệ của Phone và Email
SELECT 
    '15-123-456-7890' AS TEST_PHONE,
    FN_VALIDATE_PHONE('15-123-456-7890') AS IS_VALID_PHONE,
    'john.doe@company.com' AS TEST_EMAIL,
    FN_VALIDATE_EMAIL('john.doe@company.com') AS IS_VALID_EMAIL
UNION ALL
SELECT 
    '123-ABC-INVALID',
    FN_VALIDATE_PHONE('123-ABC-INVALID'),
    'invalid-email-format@',
    FN_VALIDATE_EMAIL('invalid-email-format@');

-- 4.3 Test UDF 2 trên dữ liệu thật của bảng CUSTOMER_SILVER
SELECT 
    COUNT(*) AS TOTAL_CUSTOMERS,
    SUM(CASE WHEN FN_VALIDATE_PHONE(C_PHONE) = TRUE THEN 1 ELSE 0 END) AS VALID_PHONES,
    SUM(CASE WHEN FN_VALIDATE_PHONE(C_PHONE) = FALSE THEN 1 ELSE 0 END) AS INVALID_PHONES
FROM TPCH_ANALYTICS_DB.ANALYTICS.CUSTOMER_SILVER;

-- 4.4 Test UDF 4 (Python): Tính tiền tiết kiệm chiết khấu trên LINEITEM_SILVER
SELECT 
    L_ORDERKEY,
    L_EXTENDEDPRICE,
    L_DISCOUNT,
    FN_PY_CALCULATE_DISCOUNT_SAVINGS(L_EXTENDEDPRICE, L_DISCOUNT) AS DISCOUNT_SAVINGS,
    L_NET_PRICE
FROM TPCH_ANALYTICS_DB.ANALYTICS.LINEITEM_SILVER
LIMIT 10;
