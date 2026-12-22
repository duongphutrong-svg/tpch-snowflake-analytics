from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.patches as patches

# Set font family to Windows Segoe UI or Arial for clean rendering
plt.rcParams['font.sans-serif'] = ['Segoe UI', 'Arial', 'DejaVu Sans']

# Setup figure with high resolution and dark modern DE theme
fig = plt.figure(figsize=(16, 11), dpi=300)
fig.patch.set_facecolor('#0F172A') # Dark slate background
ax = fig.add_subplot(111)
ax.set_facecolor('#0F172A')
ax.set_xlim(0, 16)
ax.set_ylim(0, 11)
ax.axis('off')

# Title & Subtitle
plt.text(8, 10.4, "TPC-H DATA PIPELINE ARCHITECTURE (MEDALLION)", 
         fontsize=20, fontweight='bold', color='#38BDF8', ha='center', va='center')
plt.text(8, 10.0, "End-to-End Data Flow: External Files  -->  Internal Stage  -->  Bronze  -->  Silver  -->  Gold  -->  BI Reports", 
         fontsize=11, color='#94A3B8', ha='center', va='center')

def draw_layer_card(x, y, w, h, bg_color, border_color, title, subtitle="", items=[]):
    # Drop shadow
    shadow = patches.FancyBboxPatch((x+0.06, y-0.06), w, h, boxstyle="round,pad=0.2",
                                    facecolor='#020617', edgecolor='none', alpha=0.6)
    ax.add_patch(shadow)
    # Main Box
    box = patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.2", 
                                facecolor=bg_color, edgecolor=border_color, linewidth=2)
    ax.add_patch(box)
    # Header
    plt.text(x + w/2, y + h - 0.4, title, fontsize=12, fontweight='bold', 
             color='#FFFFFF', ha='center', va='center')
    if subtitle:
        plt.text(x + w/2, y + h - 0.75, subtitle, fontsize=9, color='#94A3B8', ha='center', va='center')
    
    # Body items
    start_y = y + h - (1.15 if subtitle else 0.8)
    for i, item in enumerate(items):
        plt.text(x + 0.3, start_y - i*0.35, f"- {item}", fontsize=9, color='#E2E8F0', va='center')

def draw_arrow(x1, y1, x2, y2, label=""):
    arrow = patches.FancyArrowPatch((x1, y1), (x2, y2), arrowstyle='-|>', 
                                   mutation_scale=15, color='#38BDF8', linewidth=2.2, linestyle='-')
    ax.add_patch(arrow)
    if label:
        mid_x = (x1 + x2)/2
        mid_y = (y1 + y2)/2
        bbox_props = dict(boxstyle="round,pad=0.2", fc="#1E293B", ec="#38BDF8", lw=1)
        plt.text(mid_x, mid_y, label, fontsize=8.5, color='#38BDF8', 
                 ha='center', va='center', bbox=bbox_props, fontweight='bold')

# Layer 1: Data Files (Leftmost)
draw_layer_card(
    0.6, 5.0, 2.3, 3.8, '#1E293B', '#64748B', 
    "1. DATA FILES", "CSV Sources", 
    ["orders.csv", "customer.csv", "lineitem.csv", "part.csv", "supplier.csv", "partsupp.csv", "nation.csv", "region.csv"]
)

# Arrow 1: Upload to Stage
draw_arrow(2.9, 6.9, 3.6, 6.9, "Upload Files")

# Layer 2: Snowflake Stage
draw_layer_card(
    3.6, 5.2, 2.3, 3.4, '#1E293B', '#0EA5E9', 
    "2. STAGE LAYER", "Snowflake Internal", 
    ["@TPCH_DATA_STAGE", "Format: TPCH_CSV", "Delimiter: '|'", "Compression: AUTO", "Staged Raw Files"]
)

# Arrow 2: COPY INTO Bronze
draw_arrow(5.9, 6.9, 6.6, 6.9, "COPY INTO")

# Layer 3: Bronze Layer
draw_layer_card(
    6.6, 4.4, 2.6, 4.8, '#2D1B14', '#F97316', 
    "3. BRONZE LAYER", "Schema: STAGING (Raw)", 
    ["ORDERS (1.5M rows)", "CUSTOMER (150K rows)", "LINEITEM (6M rows)", "PART (200K rows)", "SUPPLIER (10K rows)", "PARTSUPP (800K rows)", "NATION (25 rows)", "REGION (5 rows)"]
)

# Arrow 3: CDC Streams & Tasks to Silver
draw_arrow(9.2, 6.9, 9.9, 6.9, "CDC & Tasks")

# Layer 4: Silver Layer
draw_layer_card(
    9.9, 4.4, 2.7, 4.8, '#1E293B', '#94A3B8', 
    "4. SILVER LAYER", "Schema: ANALYTICS", 
    ["ORDERS_SILVER", "  (Status, Dates, Clerk ID)", "CUSTOMER_SILVER", "  (Nation, Region)", "LINEITEM_SILVER", "  (Net/Final Price, Delays)", "Metadata Columns Tracked"]
)

# Arrow 4: Silver to Gold Aggregation
draw_arrow(12.6, 6.9, 13.1, 6.9, "Task DAG")

# Layer 5: Gold Layer
draw_layer_card(
    13.1, 4.8, 2.4, 4.1, '#3B2904', '#EAB308', 
    "5. GOLD LAYER", "Schema: REPORTS", 
    ["DAILY_SALES_SUMMARY", "  Total Revenue & AOV", "  Order Count & Min/Max", "CUSTOMER_LTV", "  Lifetime Spend & Tenure", "  VIP / Gold / Silver Tiers", "  Active Customers (90d)"]
)

# Arrow 5: To BI & Consumers
draw_arrow(14.3, 4.8, 14.3, 3.4, "Consume")

# Layer 6: BI & Analytics (Bottom Right)
draw_layer_card(
    12.6, 1.2, 3.0, 2.2, '#1E293B', '#A855F7', 
    "6. ANALYTICS & BI", "Data Consumers", 
    ["Snowpark Python (RFM Analysis)", "Executive KPI Dashboards", "Power BI / Streamlit / Tableau"]
)

# Orchestration & CDC Component Box (Bottom Center)
orch_box = patches.FancyBboxPatch((3.6, 1.2), 8.4, 2.4, boxstyle="round,pad=0.2", 
                                  facecolor='#0B1E38', edgecolor='#38BDF8', linewidth=1.5, linestyle='--')
ax.add_patch(orch_box)
plt.text(7.8, 3.25, "AUTOMATION & ORCHESTRATION ENGINE (STREAMS & TASKS)", 
         fontsize=11, fontweight='bold', color='#38BDF8', ha='center', va='center')

plt.text(4.0, 2.7, "[STREAMS - CDC]:", fontsize=9.5, fontweight='bold', color='#67E8F9')
plt.text(4.0, 2.3, "- ORDERS_STREAM, CUSTOMER_STREAM, LINEITEM_STREAM", fontsize=8.5, color='#CBD5E1')
plt.text(4.0, 1.9, "- Capture real-time row-level changes (INSERT, UPDATE, DELETE)", fontsize=8.5, color='#94A3B8')
plt.text(4.0, 1.5, "- Offsets reset automatically upon transaction commit", fontsize=8.5, color='#94A3B8')

plt.text(8.2, 2.7, "[TASKS & PROCEDURES - DAG]:", fontsize=9.5, fontweight='bold', color='#67E8F9')
plt.text(8.2, 2.3, "- Root Task: TASK_TRANSFORM_BRONZE_TO_SILVER (5 Min)", fontsize=8.5, color='#CBD5E1')
plt.text(8.2, 1.9, "  -> Runs SP_TRANSFORM_BRONZE_TO_SILVER() via MERGE", fontsize=8.5, color='#94A3B8')
plt.text(8.2, 1.5, "- Child Task: TASK_CALCULATE_SILVER_TO_GOLD (AFTER Root)", fontsize=8.5, color='#CBD5E1')

# Arrow connecting Orchestration Box to Bronze-to-Silver and Silver-to-Gold
conn_arrow1 = patches.FancyArrowPatch((7.8, 3.6), (7.8, 4.4), arrowstyle='-|>', 
                                    mutation_scale=12, color='#38BDF8', linewidth=1.5, linestyle=':')
ax.add_patch(conn_arrow1)

conn_arrow2 = patches.FancyArrowPatch((11.2, 3.6), (11.2, 4.4), arrowstyle='-|>', 
                                    mutation_scale=12, color='#38BDF8', linewidth=1.5, linestyle=':')
ax.add_patch(conn_arrow2)

# Save to docs/architecture_diagram.png
output_path = Path(__file__).resolve().parents[1] / "docs" / "architecture_diagram.png"
output_path.parent.mkdir(parents=True, exist_ok=True)
plt.tight_layout()
plt.savefig(output_path, facecolor=fig.get_facecolor(), edgecolor='none', bbox_inches='tight')
