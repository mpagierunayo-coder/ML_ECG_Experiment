import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np
import os

def create_diagram():
    # Create figure with high DPI for publication quality
    fig, ax = plt.subplots(figsize=(12, 16), dpi=300)
    ax.set_xlim(0, 14)
    ax.set_ylim(-4.5, 14.5)
    ax.axis('off')

    # Style configuration
    COLORS = {
        'input': '#455A64',       # Dark Blue-Grey
        'stem': '#2E7D32',        # Forest Green
        'stage1': '#1565C0',      # Vibrant Blue
        'stage2': '#E65100',      # Vibrant Orange
        'stage3': '#4A148C',      # Vibrant Purple
        'classifier': '#C2185B',  # Vibrant Pink/Magenta
        'output': '#37474F',      # Dark Slate
        'bg_dashed': '#CCCCCC'
    }

    # Custom drawing functions
    def draw_modern_card(ax, x, y, w, h, header_text, body_text, header_color='#1565C0', body_color='#FFFFFF', ec='#B0BEC5', text_offset_y=0.0):
        # 1. Draw drop shadow
        shadow_offset_x = 0.06
        shadow_offset_y = -0.06
        shadow = patches.FancyBboxPatch((x-w/2+shadow_offset_x, y-h/2+shadow_offset_y), w, h,
                                         boxstyle="round,pad=0.0,rounding_size=0.1",
                                         fc='#E0E0E0', ec='none', zorder=2)
        ax.add_patch(shadow)

        # 2. Draw main body card
        body = patches.FancyBboxPatch((x-w/2, y-h/2), w, h,
                                       boxstyle="round,pad=0.0,rounding_size=0.1",
                                       fc=body_color, ec=ec, lw=1.2, zorder=3)
        ax.add_patch(body)

        # 3. Draw header bar (with rounded top corners and flat bottom corners)
        hh = h * 0.35
        header = patches.FancyBboxPatch((x-w/2, y+h/2-hh), w, hh,
                                         boxstyle="round,pad=0.0,rounding_size=0.1",
                                         fc=header_color, ec=header_color, lw=0, zorder=4)
        ax.add_patch(header)
        
        # Cover bottom rounded corners of header to make them flat
        cover = patches.Rectangle((x-w/2, y+h/2-hh), w, hh/2,
                                  fc=header_color, ec=header_color, lw=0, zorder=4)
        ax.add_patch(cover)

        # 4. Text
        # Header text
        ax.text(x, y+h/2-hh/2, header_text, ha='center', va='center', fontsize=8, fontweight='bold', color='#FFFFFF', zorder=5)
        # Body text (with optional vertical offset to avoid overlap)
        ax.text(x, y-hh/2 + text_offset_y, body_text, ha='center', va='center', fontsize=7.5, fontweight='semibold', color='#37474F', zorder=5)

    def draw_mini_ecg(ax, x, y, w, h):
        # Draw a mini ECG signal inside the Input card body
        xs = np.linspace(x-w/2, x+w/2, 120)
        ys = np.zeros_like(xs)
        rel_x = xs - (x-w/2)
        for i, rx in enumerate(rel_x):
            pct = rx / w
            if 0.15 < pct < 0.25:  # P wave
                ys[i] = 0.15 * np.sin((pct - 0.15) / 0.1 * np.pi)
            elif 0.3 < pct < 0.33:  # Q
                ys[i] = -0.15 * (pct - 0.3) / 0.03
            elif 0.33 <= pct <= 0.38:  # R
                ys[i] = 0.8 * np.sin((pct - 0.33) / 0.05 * np.pi)
            elif 0.38 < pct < 0.43:  # S
                ys[i] = -0.3 * np.sin((pct - 0.38) / 0.05 * np.pi)
            elif 0.55 < pct < 0.7:  # T
                ys[i] = 0.25 * np.sin((pct - 0.55) / 0.15 * np.pi)
        ys_scaled = y + ys * h
        ax.plot(xs, ys_scaled, color='#E53935', lw=1.2, zorder=6)

    def draw_stage_bg(ax, x, y, w, h, label):
        bg = patches.Rectangle((x-w/2, y-h/2), w, h, fill=True, fc='#F8F9FA', ec='#CFD8DC', lw=1, ls='--', zorder=1)
        ax.add_patch(bg)
        # Label in the top-left of the bounding box
        ax.text(x - w/2 + 0.15, y + h/2 - 0.25, label, ha='left', va='top', fontsize=8.5, fontweight='bold', color='#546E7A', zorder=4)

    def draw_arrow(ax, x1, y1, x2, y2, text="", color='#546E7A', lw=1.5, ls='-'):
        ax.annotate(text, xy=(x2, y2), xytext=(x1, y1),
                    arrowprops=dict(facecolor=color, edgecolor=color, arrowstyle="->", lw=lw, ls=ls),
                    ha='center', va='center', fontsize=8, fontweight='bold', color=color, zorder=2)

    def draw_circle(ax, x, y, text="+", r=0.15):
        circle = patches.Circle((x, y), r, fc='#FFFFFF', ec='#37474F', lw=1.2, zorder=3)
        ax.add_patch(circle)
        ax.text(x, y, text, ha='center', va='center', fontsize=10, fontweight='bold', color='#37474F', zorder=4)

    # --- Grid Configuration ---
    C1 = 2.0    # Column 1 (Input)
    C2 = 6.2    # Column 2 (Backbone)
    C3 = 11.2   # Column 3 (Classifier)
    cw = 3.0    # Card width
    ch = 1.3    # Card height

    # --- Column 1: Input ---
    # Shifted body text up using text_offset_y=0.20 to avoid overlap with ECG wave
    draw_modern_card(ax, C1, 12.0, cw, ch, "INPUT ECG", "Normalized ECG Waveform\n(Batch, 1, 205)", header_color=COLORS['input'], text_offset_y=0.20)
    # Positioned ECG wave lower inside the body to prevent any text overlaps
    draw_mini_ecg(ax, C1, 11.55, cw * 0.8, ch * 0.22)

    # --- Column 2: Backbone Stem ---
    draw_modern_card(ax, C2, 12.0, cw, ch, "INPUT PROJECTION (STEM)", "Conv1d (k=7, s=2, p=3, c=32)\nBatchNorm1d + ReLU\nMaxPool1d (k=3, s=2, p=1)", header_color=COLORS['stem'])
    ax.text(C2 + 1.6, 12.0, "Shape: (32, 52)", fontsize=7.5, fontweight='bold', color=COLORS['stem'], ha='left', va='center', zorder=4)

    # Horizontal connection: Input -> Stem
    draw_arrow(ax, C1 + cw/2 + 0.1, 12.0, C2 - cw/2 - 0.1, 12.0)
    
    # Stem to Stage 1 Block 1-1
    draw_arrow(ax, C2, 12.0 - ch/2, C2, 10.3)

    # --- STAGE 1 (32 Channels) ---
    draw_stage_bg(ax, C2, 8.5, 5.0, 3.8, "Stage 1 (32 channels, length 52)")
    
    # Block 1-1
    draw_modern_card(ax, C2, 9.5, cw, ch, "RESBLOCK 1-1 (STAGE 1)", "Conv1d (3x1, s=1, p=1) x 2\nBatchNorm1d + ReLU\nIdentity Shortcut", header_color=COLORS['stage1'])
    draw_circle(ax, C2, 8.5) # Sum 1-1
    
    # Block 1-1 Shortcut and Connections (Low shortcut: fold to C2-1.6)
    ax.plot([C2, C2 - 1.6, C2 - 1.6, C2 - 0.2], [10.3, 10.3, 8.5, 8.5], color=COLORS['stage1'], lw=1.2, zorder=2)
    draw_arrow(ax, C2 - 0.2, 8.5, C2 - 0.15, 8.5, color=COLORS['stage1'])
    ax.text(C2 - 1.8, 9.4, "Identity", fontsize=7, color=COLORS['stage1'], rotation=90, zorder=4)
    draw_arrow(ax, C2, 10.3, C2, 10.15)
    draw_arrow(ax, C2, 8.85, C2, 8.65)
    
    # Sum 1-1 to Block 1-2 Split
    draw_arrow(ax, C2, 8.35, C2, 8.3)

    # Block 1-2
    draw_modern_card(ax, C2, 7.5, cw, ch, "RESBLOCK 1-2 (STAGE 1)", "Conv1d (3x1, s=1, p=1) x 2\nBatchNorm1d + ReLU\nIdentity Shortcut", header_color=COLORS['stage1'])
    draw_circle(ax, C2, 6.5) # Sum 1-2
    
    # Block 1-2 Shortcut and Connections (High shortcut: fold to C2-2.2)
    ax.plot([C2, C2 - 2.2, C2 - 2.2, C2 - 0.2], [8.3, 8.3, 6.5, 6.5], color=COLORS['stage1'], lw=1.2, zorder=2)
    draw_arrow(ax, C2 - 0.2, 6.5, C2 - 0.15, 6.5, color=COLORS['stage1'])
    ax.text(C2 - 2.4, 7.4, "Identity", fontsize=7, color=COLORS['stage1'], rotation=90, zorder=4)
    draw_arrow(ax, C2, 8.3, C2, 8.15)
    draw_arrow(ax, C2, 6.85, C2, 6.65)

    # Stage 1 to Stage 2
    draw_arrow(ax, C2, 6.35, C2, 5.8)
    ax.text(C2 + 0.2, 6.1, "Shape: (32, 52)", fontsize=7.5, fontweight='bold', color=COLORS['stage1'], ha='left', zorder=4)


    # --- STAGE 2 (64 Channels) ---
    draw_stage_bg(ax, C2, 4.0, 5.0, 3.8, "Stage 2 (64 channels, length 26)")
    
    # Block 2-1 (Downsample)
    draw_modern_card(ax, C2, 5.0, cw, ch, "RESBLOCK 2-1 (STAGE 2)", "Conv1d (3x1, s=2, p=1) + Conv1d\nBatchNorm1d + ReLU\n1x1 Conv Shortcut (stride=2)", header_color=COLORS['stage2'])
    draw_circle(ax, C2, 4.0) # Sum 2-1
    
    # Block 2-1 Shortcut and Connections (Low shortcut: fold to C2-1.6 with 1x1 Conv box)
    ax.plot([C2, C2 - 1.6, C2 - 1.6], [5.8, 5.8, 4.0], color=COLORS['stage2'], lw=1.2, zorder=2)
    draw_modern_card(ax, C2 - 1.6, 4.9, 1.0, 0.45, "CONV 1x1", "stride=2\nBN", header_color=COLORS['stage2'], ec=COLORS['stage2'])
    ax.plot([C2 - 1.6, C2 - 0.2], [4.0, 4.0], color=COLORS['stage2'], lw=1.2, zorder=2)
    draw_arrow(ax, C2 - 0.2, 4.0, C2 - 0.15, 4.0, color=COLORS['stage2'])
    draw_arrow(ax, C2, 5.8, C2, 5.65)
    draw_arrow(ax, C2, 4.35, C2, 4.15)
    
    # Sum 2-1 to Block 2-2 Split
    draw_arrow(ax, C2, 3.85, C2, 3.8)

    # Block 2-2
    draw_modern_card(ax, C2, 3.0, cw, ch, "RESBLOCK 2-2 (STAGE 2)", "Conv1d (3x1, s=1, p=1) x 2\nBatchNorm1d + ReLU\nIdentity Shortcut", header_color=COLORS['stage2'])
    draw_circle(ax, C2, 2.0) # Sum 2-2
    
    # Block 2-2 Shortcut and Connections (High shortcut: fold to C2-2.2)
    ax.plot([C2, C2 - 2.2, C2 - 2.2, C2 - 0.2], [3.8, 3.8, 2.0, 2.0], color=COLORS['stage2'], lw=1.2, zorder=2)
    draw_arrow(ax, C2 - 0.2, 2.0, C2 - 0.15, 2.0, color=COLORS['stage2'])
    ax.text(C2 - 2.4, 2.9, "Identity", fontsize=7, color=COLORS['stage2'], rotation=90, zorder=4)
    draw_arrow(ax, C2, 3.8, C2, 3.65)
    draw_arrow(ax, C2, 2.35, C2, 2.15)

    # Stage 2 to Stage 3
    draw_arrow(ax, C2, 1.85, C2, 1.3)
    ax.text(C2 + 0.2, 1.6, "Shape: (64, 26)", fontsize=7.5, fontweight='bold', color=COLORS['stage2'], ha='left', zorder=4)


    # --- STAGE 3 (128 Channels) ---
    draw_stage_bg(ax, C2, -0.5, 5.0, 3.8, "Stage 3 (128 channels, length 13)")
    
    # Block 3-1 (Downsample)
    draw_modern_card(ax, C2, 0.5, cw, ch, "RESBLOCK 3-1 (STAGE 3)", "Conv1d (3x1, s=2, p=1) + Conv1d\nBatchNorm1d + ReLU\n1x1 Conv Shortcut (stride=2)", header_color=COLORS['stage3'])
    draw_circle(ax, C2, -0.5) # Sum 3-1
    
    # Block 3-1 Shortcut and Connections (Low shortcut: fold to C2-1.6 with 1x1 Conv box)
    ax.plot([C2, C2 - 1.6, C2 - 1.6], [1.3, 1.3, -0.5], color=COLORS['stage3'], lw=1.2, zorder=2)
    draw_modern_card(ax, C2 - 1.6, 0.4, 1.0, 0.45, "CONV 1x1", "stride=2\nBN", header_color=COLORS['stage3'], ec=COLORS['stage3'])
    ax.plot([C2 - 1.6, C2 - 0.2], [-0.5, -0.5], color=COLORS['stage3'], lw=1.2, zorder=2)
    draw_arrow(ax, C2 - 0.2, -0.5, C2 - 0.15, -0.5, color=COLORS['stage3'])
    draw_arrow(ax, C2, 1.3, C2, 1.15)
    draw_arrow(ax, C2, -0.15, C2, -0.35)
    
    # Sum 3-1 to Block 3-2 Split
    draw_arrow(ax, C2, -0.65, C2, -0.7)

    # Block 3-2
    draw_modern_card(ax, C2, -1.5, cw, ch, "RESBLOCK 3-2 (STAGE 3)", "Conv1d (3x1, s=1, p=1) x 2\nBatchNorm1d + ReLU\nIdentity Shortcut", header_color=COLORS['stage3'])
    draw_circle(ax, C2, -2.5) # Sum 3-2
    
    # Block 3-2 Shortcut and Connections (High shortcut: fold to C2-2.2)
    ax.plot([C2, C2 - 2.2, C2 - 2.2, C2 - 0.2], [-0.7, -0.7, -2.5, -2.5], color=COLORS['stage3'], lw=1.2, zorder=2)
    draw_arrow(ax, C2 - 0.2, -2.5, C2 - 0.15, -2.5, color=COLORS['stage3'])
    ax.text(C2 - 2.4, -1.6, "Identity", fontsize=7, color=COLORS['stage3'], rotation=90, zorder=4)
    draw_arrow(ax, C2, -0.7, C2, -0.85)
    draw_arrow(ax, C2, -2.15, C2, -2.35)


    # --- Long Stepped Routing: Stage 3 to Decoder GAP ---
    # Bottom of Sum 3-2 is Y=-2.65.
    routing_x = [C2, C2, 8.8, 8.8, C3, C3]
    routing_y = [-2.65, -3.2, -3.2, 13.2, 13.2, 12.7]
    ax.plot(routing_x, routing_y, color=COLORS['classifier'], lw=1.8, zorder=2)
    draw_arrow(ax, C3, 12.72, C3, 12.7, color=COLORS['classifier'], lw=1.8)
    
    # Output shape label along routing path
    ax.text(8.9, 5.0, "Shape: (128, 13)", fontsize=7.5, fontweight='bold', color=COLORS['classifier'], ha='left', va='center', rotation=90, zorder=4)


    # --- Column 3: Classifier (Decoder) ---
    draw_modern_card(ax, C3, 12.0, cw, ch, "GLOBAL AVERAGE POOL", "AdaptiveAvgPool1d (1)\nShape: 128 x 13 -> 128 x 1", header_color=COLORS['classifier'])
    draw_arrow(ax, C3, 12.0 - ch/2, C3, 10.2)

    draw_modern_card(ax, C3, 9.5, cw, ch, "FLATTEN", "Reshape Tensor to Vector\nShape: 128 x 1 -> 128", header_color=COLORS['classifier'])
    draw_arrow(ax, C3, 9.5 - ch/2, C3, 7.7)

    draw_modern_card(ax, C3, 7.0, cw, ch, "FULLY CONNECTED 1", "Linear (128 -> 64)\nReLU + Dropout (p=0.3)", header_color=COLORS['classifier'])
    draw_arrow(ax, C3, 7.0 - ch/2, C3, 5.2)

    draw_modern_card(ax, C3, 4.5, cw, ch, "FULLY CONNECTED 2", "Linear (64 -> 4)\nOutputs Raw Class Scores", header_color=COLORS['classifier'])
    draw_arrow(ax, C3, 4.5 - ch/2, C3, 2.7)

    draw_modern_card(ax, C3, 2.0, cw, ch, "OUTPUT LOGITS", "Softmax Classification\n4 Heartbeat Categories", header_color=COLORS['output'])

    # Title Banner
    ax.text(7.0, 14.1, "1D-ResNet ECG Classification Model Architecture", ha='center', va='center', fontsize=12.5, fontweight='bold', color='#263238')

    plt.tight_layout()
    os.makedirs('C:/Users/Ryan/Desktop/机器学习作业/analysis_data', exist_ok=True)
    plt.savefig('C:/Users/Ryan/Desktop/机器学习作业/analysis_data/resnet1d_architecture_vertical.png', bbox_inches='tight', dpi=300)
    plt.close()
    print("Done")

if __name__ == '__main__':
    create_diagram()
