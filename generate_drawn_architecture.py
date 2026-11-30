import os
import shutil
import matplotlib.pyplot as plt
import matplotlib.patches as patches

# Typography & High-Res settings
plt.rcParams['font.sans-serif'] = 'Arial'
plt.rcParams['font.family'] = 'sans-serif'

# 16:9 Widescreen Canvas for Academic Papers & Presentation Slides (Technical Drawn Style)
fig, ax = plt.subplots(figsize=(16.8, 9.6), dpi=300)
ax.set_xlim(0, 16.8)
ax.set_ylim(0, 9.6)
ax.axis('off')

# Pure White Background (Drawn Architecture Style, NOT Poster)
fig.patch.set_facecolor('#FFFFFF')
ax.set_facecolor('#FFFFFF')

# Technical Architectural Color Palette (Slate, Engineering Navy, Technical Blue)
CLR_FRAME_BG   = '#FAFAFC'  # Very light subtle technical fill
CLR_FRAME_LINE = '#94A3B8'  # Subsystem boundary line
CLR_BOX_BG     = '#FFFFFF'  # Component background
CLR_BOX_BORDER = '#334155'  # Crisp dark slate border
CLR_CYLINDER   = '#F1F5F9'  # Data store light slate
CLR_CYL_BORDER = '#475569'  # Data store border
CLR_ACCENT_BLU = '#1E40AF'  # Engineering blue
CLR_ACCENT_GRN = '#0F766E'  # Tiering teal/green
CLR_ARROW      = '#2563EB'  # Data bus arrow
CLR_TEXT_DARK  = '#0F172A'  # Primary text
CLR_TEXT_MUTED = '#475569'  # Secondary text

# -------------------------------------------------------------
# HELPER FUNCTIONS FOR DRAWN TECHNICAL COMPONENTS
# -------------------------------------------------------------

def draw_component_box(x, y, w, h, title, subtitle="", items=None, border_color=CLR_BOX_BORDER, bg_color=CLR_BOX_BG, lw=1.3, rx=0.06):
    """Draws a clean technical architectural component box."""
    box = patches.FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad=0.02,rounding_size={rx}",
        facecolor=bg_color, edgecolor=border_color, linewidth=lw
    )
    ax.add_patch(box)
    
    if subtitle or items:
        ty = y + h - 0.22
        ax.text(x + w/2, ty, title, ha='center', va='center', fontsize=8.8, fontweight='bold', color=CLR_TEXT_DARK)
        if subtitle:
            ax.text(x + w/2, ty - 0.19, subtitle, ha='center', va='center', fontsize=7.2, color=CLR_TEXT_MUTED)
        
        if items:
            start_iy = ty - (0.40 if subtitle else 0.25)
            for idx, item in enumerate(items):
                iy = start_iy - (idx * 0.19)
                ax.text(x + 0.12, iy, f"• {item}", ha='left', va='center', fontsize=7.0, color='#334155')
    else:
        ax.text(x + w/2, y + h/2, title, ha='center', va='center', fontsize=8.5, fontweight='bold', color=CLR_TEXT_DARK)

def draw_cylinder(x, y, w, h, title, sub="", color='#F1F5F9', border='#475569', lw=1.3):
    """Draws a technical database / data lake cylinder symbol."""
    ellipse_h = h * 0.25
    body_h = h - ellipse_h
    
    # Bottom ellipse
    bot_ellipse = patches.Ellipse((x + w/2, y + ellipse_h/2), w, ellipse_h,
                                  facecolor=color, edgecolor=border, linewidth=lw)
    ax.add_patch(bot_ellipse)
    
    # Body rectangle
    rect = patches.Rectangle((x, y + ellipse_h/2), w, body_h,
                             facecolor=color, edgecolor='none')
    ax.add_patch(rect)
    
    # Side border lines
    ax.plot([x, x], [y + ellipse_h/2, y + ellipse_h/2 + body_h], color=border, linewidth=lw)
    ax.plot([x + w, x + w], [y + ellipse_h/2, y + ellipse_h/2 + body_h], color=border, linewidth=lw)
    
    # Top ellipse
    top_ellipse = patches.Ellipse((x + w/2, y + body_h + ellipse_h/2), w, ellipse_h,
                                  facecolor='#E2E8F0', edgecolor=border, linewidth=lw)
    ax.add_patch(top_ellipse)
    
    # Text
    center_y = y + body_h * 0.45
    ax.text(x + w/2, center_y + (0.10 if sub else 0), title, ha='center', va='center', fontsize=8.0, fontweight='bold', color='#1E293B')
    if sub:
        ax.text(x + w/2, center_y - 0.13, sub, ha='center', va='center', fontsize=6.8, color='#475569')

def draw_decision_diamond(cx, cy, w, h, title, sub="", border=CLR_ACCENT_BLU, bg='#EFF6FF', lw=1.4):
    """Draws a technical routing/policy decision diamond."""
    half_w = w / 2
    half_h = h / 2
    verts = [
        (cx, cy + half_h),
        (cx + half_w, cy),
        (cx, cy - half_h),
        (cx - half_w, cy),
        (cx, cy + half_h)
    ]
    poly = patches.Polygon(verts, closed=True, facecolor=bg, edgecolor=border, linewidth=lw)
    ax.add_patch(poly)
    ax.text(cx, cy + (0.08 if sub else 0), title, ha='center', va='center', fontsize=7.6, fontweight='bold', color='#1E3A8A')
    if sub:
        ax.text(cx, cy - 0.13, sub, ha='center', va='center', fontsize=6.5, color='#3B82F6')

def draw_arrow(sx, sy, ex, ey, label="", color=CLR_ARROW, lw=1.3, label_pos='top', label_offset=0.12):
    """Draws a crisp technical arrow with optional bus label."""
    ax.annotate(
        '', xy=(ex, ey), xytext=(sx, sy),
        arrowprops=dict(arrowstyle="-|>", color=color, lw=lw, mutation_scale=11)
    )
    if label:
        mx = (sx + ex) / 2
        my = (sy + ey) / 2
        ly = my + label_offset if label_pos == 'top' else my - label_offset
        ax.text(mx, ly, label, ha='center', va='center', fontsize=6.8, fontweight='bold', color='#1E40AF',
                bbox=dict(boxstyle='square,pad=0.10', facecolor='#FFFFFF', edgecolor='none'))

def draw_orthogonal_arrow(pts, label="", color=CLR_ARROW, lw=1.3):
    """Draws an elbow/orthogonal arrow along a sequence of points."""
    for i in range(len(pts) - 1):
        x1, y1 = pts[i]
        x2, y2 = pts[i+1]
        if i == len(pts) - 2:
            ax.annotate('', xy=(x2, y2), xytext=(x1, y1),
                        arrowprops=dict(arrowstyle="-|>", color=color, lw=lw, mutation_scale=11))
        else:
            ax.plot([x1, x2], [y1, y2], color=color, linewidth=lw)
    if label and len(pts) >= 2:
        mx = (pts[0][0] + pts[1][0]) / 2
        my = (pts[0][1] + pts[1][1]) / 2
        ax.text(mx, my + 0.12, label, ha='center', va='center', fontsize=6.8, fontweight='bold', color='#1E40AF',
                bbox=dict(boxstyle='square,pad=0.10', facecolor='#FFFFFF', edgecolor='none'))

# -------------------------------------------------------------
# 1. TECHNICAL TITLE BAR (Clean Academic Style - No Poster Banner)
# -------------------------------------------------------------
ax.plot([0.5, 16.3], [9.25, 9.25], color='#CBD5E1', linewidth=1.2)
ax.text(0.5, 9.42, "SYSTEM ARCHITECTURE: DISTRIBUTED LIFECYCLE CLASSIFICATION & REDUNDANCY MITIGATION",
        ha='left', va='center', fontsize=11.2, fontweight='bold', color='#0F172A')
ax.text(16.3, 9.42, "END-TO-END TECHNICAL COMPONENT SCHEMATIC",
        ha='right', va='center', fontsize=8.0, fontweight='bold', color='#64748B')

# -------------------------------------------------------------
# 2. FIVE SUBSYSTEM BOUNDARY CONTAINERS (COLUMNS)
# -------------------------------------------------------------
col_w = 2.90
gap = 0.25
start_x = 0.5
y_top = 8.95
y_bot = 0.85
frame_h = y_top - y_bot

col_x = [start_x + i * (col_w + gap) for i in range(5)]

stage_headers = [
    ("STAGE 1: INGESTION & DATA LAKE", "Raw Telemetry & Streaming Landing"),
    ("STAGE 2: DISTRIBUTED PREPROCESSING", "PySpark Cleaning & Window Aggregation"),
    ("STAGE 3: FEATURE STORE & HEURISTICS", "Dense Vector Extraction & IEEE Rules"),
    ("STAGE 4: PREDICTIVE ML & DL ENGINE", "Spark MLlib Baselines & Novel BiLSTM"),
    ("STAGE 5: TIERING & FINOPS OPTIMIZATION", "Automated AWS S3 Migration & Telemetry")
]

for i in range(5):
    fx = col_x[i]
    # Subsystem Boundary Frame
    frame = patches.FancyBboxPatch(
        (fx, y_bot), col_w, frame_h,
        boxstyle="round,pad=0.02,rounding_size=0.08",
        facecolor=CLR_FRAME_BG, edgecolor=CLR_FRAME_LINE, linewidth=1.1, linestyle='--'
    )
    ax.add_patch(frame)
    
    # Subsystem Header Tab
    tab = patches.Rectangle((fx, y_top - 0.46), col_w, 0.46, facecolor='#E2E8F0', edgecolor=CLR_FRAME_LINE, linewidth=1.0)
    ax.add_patch(tab)
    ax.text(fx + col_w/2, y_top - 0.18, stage_headers[i][0], ha='center', va='center', fontsize=8.0, fontweight='bold', color='#1E293B')
    ax.text(fx + col_w/2, y_top - 0.34, stage_headers[i][1], ha='center', va='center', fontsize=6.6, color='#64748B')

# -------------------------------------------------------------
# 3. STAGE 1: INGESTION & DATA LAKE COMPONENTS
# -------------------------------------------------------------
c1_x = col_x[0] + 0.18
c1_w = col_w - 0.36

# Component 1.1: Raw Audit Stream Cylinder
draw_cylinder(c1_x, 7.30, c1_w, 0.95, "CLUE-LDS Enterprise Logs", "100K JSON Streaming Telemetry", color='#FFFFFF', border='#2563EB')

# Component 1.2: Repository Audit Metadata Box
draw_component_box(c1_x, 5.95, c1_w, 1.00, "Repository Audit Metadata", "(Continuous Operational Audit Stream)",
                   items=["FilePath & Timestamps", "Operation: Read/Write/Update", "Security Context: Principal UID"],
                   border_color='#3B82F6')

# Component 1.3: Apache Spark Ingestion Engine
draw_component_box(c1_x, 3.80, c1_w, 1.80, "Apache Spark Ingestion Engine", "Multi-Partition Streaming Loader",
                   items=["Strict Case Collision Resolver", "  conf: spark.sql.caseSensitive=true", "Streaming JSON Schema Enforcer", "Distributed DataFrame Partitioning", "Fault-Tolerant RDD Memory Cache"],
                   border_color='#0284C7', bg_color='#F0F9FF')

# Component 1.4: Hadoop HDFS Data Lake Landing Zone
draw_cylinder(c1_x, 1.35, c1_w, 1.95, "Hadoop HDFS Storage", "Raw Landing Data Lake (Bronze Layer)", color='#EFF6FF', border='#0284C7')

# Connectors inside Stage 1
draw_arrow(c1_x + c1_w/2, 7.30, c1_x + c1_w/2, 6.95, color='#2563EB')
draw_arrow(c1_x + c1_w/2, 5.95, c1_x + c1_w/2, 5.60, color='#2563EB')
draw_arrow(c1_x + c1_w/2, 3.80, c1_x + c1_w/2, 3.30, color='#0284C7')

# -------------------------------------------------------------
# 4. STAGE 2: DISTRIBUTED PREPROCESSING COMPONENTS (PySpark)
# -------------------------------------------------------------
c2_x = col_x[1] + 0.18
c2_w = col_w - 0.36

# Component 2.1: Administrative Telemetry Filter
draw_component_box(c2_x, 7.00, c2_w, 1.25, "Administrative Filter Engine", "Noise Elimination Module",
                   items=["Filters 54,262 Null / Daemon Logs", "Validates Strict Repository Paths", "Regex Path Conformance Rules"],
                   border_color='#0D9488', bg_color='#F0FDFA')

# Component 2.2: UTC Timestamp Normalizer
draw_component_box(c2_x, 5.35, c2_w, 1.30, "ISO-8601 Temporal Parser", "Timestamp Normalization Pipeline",
                   items=["to_utc_timestamp() Standardizer", "UNIX Epoch Microsecond Parsing", "Delta-t Window Baseline T_snap", "Eliminates Timezone Skew"],
                   border_color='#0D9488', bg_color='#F0FDFA')

# Component 2.3: Entity-Level Window Aggregator
draw_component_box(c2_x, 3.35, c2_w, 1.65, "Entity Window Aggregator", "PySpark Distributed Aggregation",
                   items=["groupBy('FilePath') Operation", "Aggregates to 2,000 Unique Files", "Inactivity Interval (Delta-t)", "Access Frequency Counter (FF)", "Normalized File Volume (SS)"],
                   border_color='#0F766E', bg_color='#CCFBF1', lw=1.5)

# Component 2.4: Missing Value Imputation
draw_component_box(c2_x, 1.45, c2_w, 1.50, "Schema Imputer & Cleanser", "Data Completeness Enforcement",
                   items=["Zero-fill for Unaccessed Files", "Log-Normal Size Normalization", "100% Validated Clean Schema", "Silver Layer Output Pipeline"],
                   border_color='#0D9488', bg_color='#F0FDFA')

# Connectors inside Stage 2
draw_arrow(c2_x + c2_w/2, 7.00, c2_x + c2_w/2, 6.65, color='#0D9488')
draw_arrow(c2_x + c2_w/2, 5.35, c2_x + c2_w/2, 5.00, color='#0D9488')
draw_arrow(c2_x + c2_w/2, 3.35, c2_x + c2_w/2, 2.95, color='#0D9488')

# Inter-Stage Connector: Stage 1 -> Stage 2
draw_arrow(col_x[0] + col_w, 4.70, col_x[1], 4.70, label="Raw Stream", color='#2563EB', lw=1.5)

# -------------------------------------------------------------
# 5. STAGE 3: FEATURE STORE & HEURISTICS
# -------------------------------------------------------------
c3_x = col_x[2] + 0.18
c3_w = col_w - 0.36

# Component 3.1: 3-D Dense Feature Extractor
draw_component_box(c3_x, 6.80, c3_w, 1.45, "Temporal Feature Extractor", "Mathematical Representation",
                   items=["Recency Delta-t = (T_snap - T_last)/86400", "Frequency FF = sum(file_accessed)", "Size Scale SS = ln(1 + Size_MB)", "StandardScaler Transformation"],
                   border_color='#B45309', bg_color='#FFFBEB')

# Component 3.2: Spark VectorAssembler
draw_component_box(c3_x, 5.05, c3_w, 1.40, "Spark VectorAssembler", "Feature Vector Concatenator",
                   items=["Transforms into Dense Vectors", "Features: [Delta-t, FF, SS]", "Standardized Spark ML Schema", "Partition-Aware Serialization"],
                   border_color='#B45309', bg_color='#FFFBEB')

# Component 3.3: IEEE Ground-Truth Heuristics
draw_component_box(c3_x, 3.05, c3_w, 1.65, "IEEE Ground-Truth Engine", "Quantitative Rule Boundaries",
                   items=["Class 0: Hot (Delta-t<=30d, FF>=5) [32%]", "Class 1: Cool (31<=Delta-t<=120d) [44%]", "Class 2: ROT (Delta-t>120d | FF<=2) [24%]", "Class Weight Penalties Applied"],
                   border_color='#B45309', bg_color='#FEF3C7', lw=1.5)

# Component 3.4: Fused Feature Store Cylinder
draw_cylinder(c3_x, 1.35, c3_w, 1.40, "Fused Lifecycle Feature Store", "Gold Layer (Model-Ready ML Data)", color='#FEF9C3', border='#B45309')

# Connectors inside Stage 3
draw_arrow(c3_x + c3_w/2, 6.80, c3_x + c3_w/2, 6.45, color='#B45309')
draw_arrow(c3_x + c3_w/2, 5.05, c3_x + c3_w/2, 4.70, color='#B45309')
draw_arrow(c3_x + c3_w/2, 3.05, c3_x + c3_w/2, 2.75, color='#B45309')

# Inter-Stage Connector: Stage 2 -> Stage 3
draw_arrow(col_x[1] + col_w, 4.15, col_x[2], 4.15, label="2K Entities", color='#0D9488', lw=1.5)

# -------------------------------------------------------------
# 6. STAGE 4: PREDICTIVE ANALYTICS & NOVEL DL ENGINE
# -------------------------------------------------------------
c4_x = col_x[3] + 0.18
c4_w = col_w - 0.36

# Component 4.1: Distributed Spark MLlib Baselines
draw_component_box(c4_x, 6.55, c4_w, 1.70, "Spark MLlib Baseline Suite", "Distributed Benchmark Models",
                   items=["Logistic Regression: 81.20% Acc (F1: 0.809)", "Linear SVM: 85.90% Acc (F1: 0.857)", "CART Decision Tree: 88.40% Acc (F1: 0.883)", "Random Forest (100 Trees): 92.80% Acc", "Gradient Boosted Trees: 94.10% Acc"],
                   border_color='#475569', bg_color='#F8FAFC')

# Component 4.2: PROPOSED NOVEL DEEP LEARNING ARCHITECTURE
draw_component_box(c4_x, 2.75, c4_w, 3.45, "PROPOSED NOVEL ARCHITECTURE", "Temporal BiLSTM with Multi-Head Attention",
                   items=["Bidirectional Recurrent Modeling:", "  Forward & Backward Hidden States [h_fwd; h_bwd]", "Multi-Head Self-Attention Engine:", "  4 Attention Heads | Scaled Dot-Product", "  Dynamically weights degradation patterns", "Dense Layer + Dropout(0.3) + Softmax", "State-of-the-Art Evaluation Metrics:", "  • Accuracy: 96.40%  |  F1: 0.9638", "  • Multiclass ROC-AUC: 0.9885", "  • Obsolete (ROT) Accuracy: 97.92%"],
                   border_color='#6D28D9', bg_color='#F5F3FF', lw=1.6)

# Component 4.3: Stratified Evaluation Module
draw_component_box(c4_x, 1.35, c4_w, 1.10, "Stratified Evaluation Engine", "80/20 Train-Test Cross-Validation",
                   items=["Zero Obsolete-to-Hot False Positives", "Sensitivity across 30-180d Dormancy"],
                   border_color='#475569', bg_color='#FFFFFF')

# Connectors inside Stage 4
draw_arrow(c4_x + c4_w/2, 6.55, c4_x + c4_w/2, 6.20, color='#6D28D9')
draw_arrow(c4_x + c4_w/2, 2.75, c4_x + c4_w/2, 2.45, color='#475569')

# Inter-Stage Connector: Stage 3 -> Stage 4
draw_arrow(col_x[2] + col_w, 4.45, col_x[3], 4.45, label="Feature Vectors", color='#B45309', lw=1.5)

# -------------------------------------------------------------
# 7. STAGE 5: TIERING & FINOPS OPTIMIZATION
# -------------------------------------------------------------
c5_x = col_x[4] + 0.18
c5_w = col_w - 0.36

# Component 5.1: Decision Router Diamond
draw_decision_diamond(c5_x + c5_w/2, 7.35, c5_w * 0.96, 1.15, "Policy Enforcement Engine", "Automated Lifecycle Router", border='#0D9488', bg='#F0FDFA')

# Output Storage Tiers (3 Cloud Destinations)
# Tier 0: AWS S3 Standard
draw_cylinder(c5_x, 5.45, c5_w, 1.05, "AWS S3 Standard (Hot Tier)", "All-Flash NVMe Cache | Active 32%", color='#EFF6FF', border='#2563EB')

# Tier 1: AWS S3 Infrequent Access
draw_cylinder(c5_x, 4.00, c5_w, 1.05, "AWS S3 IA (Cool Tier)", "Low Latency | 50% Cost Savings | 44%", color='#ECFDF5', border='#059669')

# Tier 2: AWS S3 Glacier Deep Archive
draw_cylinder(c5_x, 2.55, c5_w, 1.05, "AWS S3 Glacier Deep Archive", "Cold Storage Vault | 95.7% Cost Cut | 24%", color='#FEF2F2', border='#DC2626')

# Component 5.2: FinOps Cost Reclamation Tracker
draw_component_box(c5_x, 1.15, c5_w, 1.05, "FinOps Telemetry Dashboard", "Cost & Carbon Reclamation",
                   items=["Over 90.1% Storage Budget Reclaimed", "Automated Lifecycle Rule Synchronization"],
                   border_color='#059669', bg_color='#ECFDF5', lw=1.4)

# Inter-Stage Connector: Stage 4 (BiLSTM) -> Stage 5 (Policy Diamond)
diamond_cx = c5_x + c5_w/2
diamond_cy = 7.35
diamond_hw = (c5_w * 0.96) / 2
diamond_hh = 1.15 / 2

# Predictions into left vertex of diamond
draw_orthogonal_arrow([(c4_x + c4_w, 4.48), (c5_x - 0.12, 4.48), (c5_x - 0.12, diamond_cy), (diamond_cx - diamond_hw, diamond_cy)],
                      label="Predictions [0, 1, 2]", color='#6D28D9', lw=1.5)

# Connectors inside Stage 5 (Diamond to 3 Tiers)
# Diamond -> Hot Tier (Straight Down from bottom vertex)
draw_arrow(diamond_cx, diamond_cy - diamond_hh, diamond_cx, 6.50, label="Class 0: Retain", color='#2563EB', lw=1.3, label_offset=0.10)

# Diamond -> Cool Tier (Branch from bottom-left edge, clear of input arrow)
draw_orthogonal_arrow([(diamond_cx - diamond_hw * 0.5, diamond_cy - diamond_hh * 0.5), (c5_x - 0.06, diamond_cy - diamond_hh * 0.5), (c5_x - 0.06, 4.52), (c5_x, 4.52)],
                      label="Class 1: Migrate", color='#059669', lw=1.3)

# Diamond -> ROT Tier (Branch from right vertex)
draw_orthogonal_arrow([(diamond_cx + diamond_hw, diamond_cy), (c5_x + c5_w + 0.08, diamond_cy), (c5_x + c5_w + 0.08, 3.07), (c5_x + c5_w, 3.07)],
                      label="Class 2: Archive", color='#DC2626', lw=1.3)

# Tiers -> FinOps Telemetry Dashboard
draw_arrow(c5_x + c5_w/2, 2.55, c5_x + c5_w/2, 2.20, color='#059669')

# -------------------------------------------------------------
# 8. TECHNICAL LEGEND & SPECIFICATION FOOTER (Clean Non-Overlapping)
# -------------------------------------------------------------
ax.plot([0.5, 16.3], [0.65, 0.65], color='#CBD5E1', linewidth=1.0)

# Legend Symbols
# 1. Component Box
ax.add_patch(patches.Rectangle((0.6, 0.28), 0.24, 0.18, facecolor='#FFFFFF', edgecolor=CLR_BOX_BORDER, linewidth=1.2))
ax.text(0.92, 0.37, "Component Module", ha='left', va='center', fontsize=7.2, color='#334155')

# 2. Storage Cylinder
ax.add_patch(patches.Ellipse((2.7, 0.37), 0.22, 0.16, facecolor='#F1F5F9', edgecolor=CLR_CYL_BORDER, linewidth=1.2))
ax.text(2.98, 0.37, "Storage Repository", ha='left', va='center', fontsize=7.2, color='#334155')

# 3. Decision Diamond
ax.add_patch(patches.Polygon([(4.8, 0.46), (4.92, 0.37), (4.8, 0.28), (4.68, 0.37)], closed=True, facecolor='#EFF6FF', edgecolor='#0D9488', linewidth=1.2))
ax.text(5.08, 0.37, "Policy Decision Router", ha='left', va='center', fontsize=7.2, color='#334155')

# 4. Data Bus Arrow
ax.annotate('', xy=(7.25, 0.37), xytext=(6.95, 0.37), arrowprops=dict(arrowstyle="-|>", color=CLR_ARROW, lw=1.3))
ax.text(7.38, 0.37, "Synchronous Data Bus / Stream Pipeline", ha='left', va='center', fontsize=7.2, color='#334155')

# Right-aligned compliance note
ax.text(16.3, 0.37, "Academic System Architecture Schematic  |  Zero Personal References  |  IEEE Green Computing Standard Compliant",
        ha='right', va='center', fontsize=7.0, fontweight='bold', color='#64748B')

plt.tight_layout()

# Save Drawn Architecture Diagram
out_png = "system_architecture_diagram.png"
fig.savefig(out_png, dpi=300, bbox_inches='tight')

# Also save specific named version
fig.savefig("system_drawn_architecture.png", dpi=300, bbox_inches='tight')

# Sync to Review 2 folders and E:\Big data
review2_folder = r"E:\Big data\Review 2"
desktop_review2 = r"C:\Users\harsh\Desktop\Big data\Review 2"
bde_project_folder = r"E:\Big data\BDE_Project"

for target_dir in [review2_folder, desktop_review2, bde_project_folder]:
    if os.path.exists(target_dir):
        dest_1 = os.path.join(target_dir, "system_architecture_diagram.png")
        dest_2 = os.path.join(target_dir, "system_drawn_architecture.png")
        if not (os.path.exists(dest_1) and os.path.samefile(out_png, dest_1)):
            shutil.copy(out_png, dest_1)
        if not (os.path.exists(dest_2) and os.path.samefile(out_png, dest_2)):
            shutil.copy(out_png, dest_2)

plt.close(fig)
print("SUCCESS: Clean technical drawn-type architecture diagram generated and synced across all directories!")
