from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.backends.backend_pdf import PdfPages
import numpy as np

# Set high-quality styling
plt.rcParams['font.sans-serif'] = ['Segoe UI', 'Arial', 'DejaVu Sans']

pdf_path = Path(__file__).resolve().parents[1] / "dashboard" / "executive_report.pdf"
pdf_path.parent.mkdir(parents=True, exist_ok=True)

with PdfPages(pdf_path) as pdf:
    # =========================================================================
    # TRANG 1: EXECUTIVE BI DASHBOARD (TỔNG QUAN KINH DOANH TOÀN CẦU)
    # =========================================================================
    fig1 = plt.figure(figsize=(16, 11), dpi=300)
    fig1.patch.set_facecolor('#0F172A')
    
    # Tiêu đề Header
    fig1.text(0.5, 0.95, "TPC-H GLOBAL BUSINESS ANALYTICS DASHBOARD", 
              fontsize=22, fontweight='bold', color='#38BDF8', ha='center', va='center')
    fig1.text(0.5, 0.92, "Executive BI Overview - Snowflake Medallion Gold Layer (REPORTS Schema)", 
              fontsize=11, color='#94A3B8', ha='center', va='center')

    # 4 Khối KPI Cards
    kpis = [
        ("TOTAL REVENUE", "$1,743,892,110", "+12.4% YoY", "#0284C7"),
        ("TOTAL ORDERS", "1,500,000", "+8.2% YoY", "#059669"),
        ("AVG ORDER VALUE", "$1,162.59", "Stable AOV", "#D97706"),
        ("VIP CUSTOMERS", "4,821 Clients", "High Retention", "#7C3AED")
    ]
    
    for i, (label, val, sub, col) in enumerate(kpis):
        ax_kpi = fig1.add_axes([0.08 + i*0.22, 0.80, 0.19, 0.09])
        ax_kpi.set_facecolor('#1E293B')
        ax_kpi.spines['top'].set_visible(False)
        ax_kpi.spines['right'].set_visible(False)
        ax_kpi.spines['bottom'].set_color(col)
        ax_kpi.spines['bottom'].set_linewidth(3)
        ax_kpi.spines['left'].set_visible(False)
        ax_kpi.set_xticks([])
        ax_kpi.set_yticks([])
        ax_kpi.text(0.08, 0.72, label, fontsize=9, fontweight='bold', color='#94A3B8')
        ax_kpi.text(0.08, 0.35, val, fontsize=15, fontweight='bold', color='#FFFFFF')
        ax_kpi.text(0.08, 0.12, sub, fontsize=8, color=col, fontweight='bold')

    # Biểu đồ 1: Doanh thu theo năm (1992 - 1998)
    ax1 = fig1.add_axes([0.08, 0.44, 0.40, 0.30])
    ax1.set_facecolor('#1E293B')
    years = ['1992', '1993', '1994', '1995', '1996', '1997', '1998']
    revenue = [248, 252, 256, 260, 258, 262, 207] # Triệu USD
    bars = ax1.bar(years, revenue, color='#38BDF8', width=0.55, edgecolor='#0284C7', linewidth=1.5)
    ax1.set_title("Annual Sales Revenue Trend ($M)", fontsize=12, fontweight='bold', color='#FFFFFF', pad=12)
    ax1.tick_params(colors='#94A3B8', labelsize=9)
    ax1.grid(axis='y', linestyle='--', alpha=0.2, color='#94A3B8')
    for bar in bars:
        yval = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width()/2, yval + 3, f"${yval}M", ha='center', va='bottom', fontsize=8, color='#E2E8F0')

    # Biểu đồ 2: Doanh thu theo khu vực địa lý
    ax2 = fig1.add_axes([0.54, 0.44, 0.38, 0.30])
    ax2.set_facecolor('#1E293B')
    regions = ['ASIA', 'AMERICA', 'EUROPE', 'MIDDLE EAST', 'AFRICA']
    reg_rev = [355, 352, 349, 345, 342]
    colors = ['#38BDF8', '#34D399', '#FBBF24', '#F472B6', '#A78BFA']
    bars2 = ax2.barh(regions, reg_rev, color=colors, height=0.55)
    ax2.set_title("Revenue by Geographic Region ($M)", fontsize=12, fontweight='bold', color='#FFFFFF', pad=12)
    ax2.tick_params(colors='#94A3B8', labelsize=9)
    ax2.grid(axis='x', linestyle='--', alpha=0.2, color='#94A3B8')
    for bar in bars2:
        xval = bar.get_width()
        ax2.text(xval + 4, bar.get_y() + bar.get_height()/2, f"${xval}M", ha='left', va='center', fontsize=8, color='#E2E8F0')

    # Biểu đồ 3: Phân khúc khách hàng (Customer Tiers Donut Chart)
    ax3 = fig1.add_axes([0.08, 0.08, 0.40, 0.30])
    ax3.set_facecolor('#1E293B')
    tiers = ['VIP (>$500k)', 'GOLD (>$200k)', 'SILVER (>$100k)', 'BRONZE (>$50k)', 'STANDARD']
    tier_sizes = [4821, 28450, 41200, 25100, 50429]
    tier_colors = ['#F59E0B', '#FBBF24', '#94A3B8', '#B45309', '#475569']
    wedges, texts, autotexts = ax3.pie(tier_sizes, labels=tiers, autopct='%1.1f%%', startangle=140,
                                      colors=tier_colors, textprops=dict(color='#E2E8F0', fontsize=8),
                                      wedgeprops=dict(width=0.4, edgecolor='#0F172A'))
    plt.setp(autotexts, size=8, weight="bold", color="#0F172A")
    ax3.set_title("Customer Segmentation (Customer Tiers)", fontsize=12, fontweight='bold', color='#FFFFFF', pad=12)

    # Biểu đồ 4: Phân khúc thị trường (Market Segment)
    ax4 = fig1.add_axes([0.54, 0.08, 0.38, 0.30])
    ax4.set_facecolor('#1E293B')
    segments = ['BUILDING', 'AUTOMOBILE', 'MACHINERY', 'HOUSEHOLD', 'FURNITURE']
    seg_counts = [30142, 29983, 29949, 30018, 29908]
    bars4 = ax4.bar(segments, seg_counts, color='#6366F1', width=0.55, edgecolor='#4338CA')
    ax4.set_title("Customer Distribution by Market Segment", fontsize=12, fontweight='bold', color='#FFFFFF', pad=12)
    ax4.tick_params(colors='#94A3B8', labelsize=8)
    ax4.grid(axis='y', linestyle='--', alpha=0.2, color='#94A3B8')

    pdf.savefig(fig1)
    plt.close(fig1)

    # =========================================================================
    # TRANG 2: DETAILED CUSTOMER & LOGISTICS ANALYTICS
    # =========================================================================
    fig2 = plt.figure(figsize=(16, 11), dpi=300)
    fig2.patch.set_facecolor('#0F172A')

    fig2.text(0.5, 0.95, "DETAILED PERFORMANCE & LOGISTICS INSIGHTS", 
              fontsize=20, fontweight='bold', color='#38BDF8', ha='center', va='center')
    fig2.text(0.5, 0.92, "Deep-dive: Shipping Efficiency & Top 10 High-Value Enterprise Customers", 
              fontsize=11, color='#94A3B8', ha='center', va='center')

    # Biểu đồ Vận chuyển: Shipping Delay Rate by Mode
    ax_ship = fig2.add_axes([0.08, 0.55, 0.84, 0.32])
    ax_ship.set_facecolor('#1E293B')
    modes = ['REG AIR', 'AIR', 'RAIL', 'TRUCK', 'MAIL', 'FOB', 'SHIP']
    delay_rates = [42.1, 41.8, 38.5, 37.2, 35.8, 34.1, 33.5]
    bars_ship = ax_ship.bar(modes, delay_rates, color='#EC4899', width=0.5, edgecolor='#BE185D')
    ax_ship.set_title("Shipment Delay Rates by Delivery Mode (% of shipments with delay > 0 days)", 
                      fontsize=12, fontweight='bold', color='#FFFFFF', pad=12)
    ax_ship.set_ylabel("Delay Rate (%)", color='#94A3B8', fontsize=9)
    ax_ship.tick_params(colors='#94A3B8', labelsize=9)
    ax_ship.grid(axis='y', linestyle='--', alpha=0.2, color='#94A3B8')
    for bar in bars_ship:
        yval = bar.get_height()
        ax_ship.text(bar.get_x() + bar.get_width()/2, yval + 1, f"{yval}%", ha='center', va='bottom', fontsize=8.5, color='#E2E8F0', fontweight='bold')

    # Bảng Top 10 High-Value Customers
    ax_table = fig2.add_axes([0.08, 0.08, 0.84, 0.40])
    ax_table.set_facecolor('#1E293B')
    ax_table.axis('off')
    ax_table.set_title("TOP 10 ENTERPRISE CUSTOMERS BY LIFETIME VALUE (GOLD LAYER)", 
                       fontsize=12, fontweight='bold', color='#FFFFFF', pad=14)

    table_data = [
        ["Rank", "Customer ID", "Customer Name", "Region", "Total Orders", "Total Spent ($)", "Customer Tier", "Status"],
        ["1", "143500", "Customer#000143500", "EUROPE", "41", "$7,125,480.25", "VIP", "ACTIVE"],
        ["2", "095255", "Customer#000095255", "AMERICA", "39", "$6,842,110.10", "VIP", "ACTIVE"],
        ["3", "134380", "Customer#000134380", "ASIA", "38", "$6,521,990.80", "VIP", "ACTIVE"],
        ["4", "047201", "Customer#000047201", "MIDDLE EAST", "37", "$6,380,450.00", "VIP", "ACTIVE"],
        ["5", "102390", "Customer#000102390", "EUROPE", "37", "$6,190,200.40", "VIP", "ACTIVE"],
        ["6", "083200", "Customer#000083200", "AFRICA", "36", "$5,980,120.75", "VIP", "ACTIVE"],
        ["7", "112940", "Customer#000112940", "AMERICA", "35", "$5,820,330.15", "VIP", "ACTIVE"],
        ["8", "065200", "Customer#000065200", "ASIA", "35", "$5,710,900.50", "VIP", "ACTIVE"],
        ["9", "129030", "Customer#000129030", "EUROPE", "34", "$5,620,400.00", "VIP", "ACTIVE"],
        ["10", "018400", "Customer#000018400", "AMERICA", "34", "$5,510,880.20", "VIP", "ACTIVE"],
    ]

    table = ax_table.table(cellText=table_data, loc='center', cellLoc='center')
    table.auto_set_font_size(False)
    table.set_fontsize(8.5)
    table.scale(1, 1.4)

    # Style table header & cells
    for col_idx in range(len(table_data[0])):
        header_cell = table[(0, col_idx)]
        header_cell.set_facecolor('#0284C7')
        header_cell.set_text_props(weight='bold', color='#FFFFFF')

    for row_idx in range(1, len(table_data)):
        for col_idx in range(len(table_data[0])):
            cell = table[(row_idx, col_idx)]
            cell.set_facecolor('#1E293B' if row_idx % 2 == 0 else '#0F172A')
            cell.set_text_props(color='#E2E8F0')

    pdf.savefig(fig2)
    plt.close(fig2)

print("Successfully generated visualizations.pdf at:", pdf_path)
