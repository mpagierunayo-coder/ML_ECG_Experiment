import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np
import os

def create_diagram():
    # Create figure with high DPI for publication quality, landscape orientation
    fig, ax = plt.subplots(figsize=(26, 7), dpi=300)
    ax.set_xlim(0, 34)
    ax.set_ylim(0.5, 8.2)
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
        shadow_offset_x = 0.04
        shadow_offset_y = -0.04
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
        hh = h * 0.40  # Increased header height fraction to accommodate wrapped text
        header = patches.FancyBboxPatch((x-w/2, y+h/2-hh), w, hh,
                                         boxstyle="round,pad=0.0,rounding_size=0.1",
                                         fc=header_color, ec=header_color, lw=0, zorder=4)
        ax.add_patch(header)
        
        # Cover bottom rounded corners of header to make them flat
        cover = patches.Rectangle((x-w/2, y+h/2-hh), w, hh/2,
                                  fc=header_color, ec=header_color, lw=0, zorder=4)
        ax.add_patch(cover)

        # 4. Text
        # Header text (centered, handles multiline)
        ax.text(x, y+h/2-hh/2, header_text, ha='center', va='center', fontsize=6.5, fontweight='bold', color='#FFFFFF', zorder=5)
        # Body text (centered, handles multiline)
        ax.text(x, y-hh/2 + text_offset_y, body_text, ha='center', va='center', fontsize=6.5, fontweight='semibold', color='#37474F', zorder=5)

    def draw_mini_ecg(ax, x, y, w, h):
        # Draw a mini ECG signal inside the Input card body
        xs = np.linspace(x-w/2, x+w/2, 100)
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
                ys[i] = -0.3 * np.sin((pct - 0.45) / 0.05 * np.pi)
            elif 0.55 < pct < 0.7:  # T
                ys[i] = 0.25 * np.sin((pct - 0.55) / 0.15 * np.pi)
        ys_scaled = y + ys * h
        ax.plot(xs, ys_scaled, color='#E53935', lw=1.2, zorder=6)

    def draw_stage_bg(ax, x, y, w, h, label):
        bg = patches.Rectangle((x-w/2, y-h/2), w, h, fill=True, fc='#F8F9FA', ec='#CFD8DC', lw=1, ls='--', zorder=1)
        ax.add_patch(bg)
        # Position label at the bottom-left of the stage box to avoid overlap with top shortcut lines
        ax.text(x - w/2 + 0.15, y - h/2 + 0.25, label, ha='left', va='bottom', fontsize=8, fontweight='bold', color='#546E7A', zorder=4)

    def draw_arrow(ax, x1, y1, x2, y2, text="", color='#546E7A', lw=1.5, ls='-'):
        ax.annotate(text, xy=(x2, y2), xytext=(x1, y1),
                    arrowprops=dict(facecolor=color, edgecolor=color, arrowstyle="->", lw=lw, ls=ls),
                    ha='center', va='center', fontsize=7, fontweight='bold', color=color, zorder=2)

    def draw_circle(ax, x, y, text="+", r=0.15):
        circle = patches.Circle((x, y), r, fc='#FFFFFF', ec='#37474F', lw=1.2, zorder=3)
        ax.add_patch(circle)
        ax.text(x, y, text, ha='center', va='center', fontsize=10, fontweight='bold', color='#37474F', zorder=4)

    # --- Grid Configuration for Horizontal Layout ---
    # Width increased to 1.8 to fit wrapped text, aligned at Y=4.0
    cw = 1.8
    ch = 2.4
    Y = 4.0

    # Column centers along X-axis
    X_input = 1.0
    X_stem = 3.2
    
    # Stage 1 centers
    X_s1_box = 7.0
    X_b11 = 5.6
    X_b12 = 8.0
    
    # Stage 2 centers
    X_s2_box = 13.1
    X_b21 = 11.7
    X_b22 = 14.1
    
    # Stage 3 centers
    X_s3_box = 19.2
    X_b31 = 17.8
    X_b32 = 20.2
    
    # Classifier centers
    X_gap = 23.2
    X_flat = 25.4
    X_fc1 = 27.6
    X_fc2 = 29.8
    X_out = 32.0

    # --- 1. Input Card ---
    draw_modern_card(ax, X_input, Y, cw, ch, "INPUT ECG", "Normalized ECG\nWaveform\n(Batch, 1, 205)", header_color=COLORS['input'], text_offset_y=0.30)
    draw_mini_ecg(ax, X_input, 3.1, cw * 0.75, ch * 0.20)

    # Horizontal connection: Input -> Stem
    draw_arrow(ax, X_input + cw/2, Y, X_stem - cw/2, Y)

    # --- 2. Stem Card ---
    draw_modern_card(ax, X_stem, Y, cw, ch, "INPUT PROJECTION\n(STEM)", "Conv1d (k=7, s=2)\npadding=3, c=32\n\nBatchNorm1d + ReLU\n\nMaxPool1d (k=3, s=2)\npadding=1", header_color=COLORS['stem'])
    ax.text(X_stem, 2.3, "Shape: (32, 52)", fontsize=7, fontweight='bold', color=COLORS['stem'], ha='center', va='center', zorder=4)

    # Stem -> Stage 1 Block 1-1 Split
    draw_arrow(ax, X_stem + cw/2, Y, 4.4, Y)

    # --- STAGE 1 (32 Channels) ---
    draw_stage_bg(ax, X_s1_box, Y, 5.8, 4.8, "Stage 1 (32 channels, length 52)")
    
    # Block 1-1
    draw_modern_card(ax, X_b11, Y, cw, ch, "RESBLOCK 1-1\n(STAGE 1)", "Conv1d (3x1, s=1, p=1) x 2\n\nBatchNorm1d\n+ ReLU\n\nIdentity Shortcut", header_color=COLORS['stage1'])
    draw_circle(ax, 6.8, Y) # Sum 1-1
    
    # Block 1-1 Shortcut and Connections (Low shortcut: Y=5.5)
    ax.plot([4.4, 4.4, 6.8, 6.8], [Y, 5.5, 5.5, 4.15], color=COLORS['stage1'], lw=1.2, zorder=2)
    draw_arrow(ax, 6.8, 4.25, 6.8, 4.15, color=COLORS['stage1'])
    ax.text(5.6, 5.7, "Identity", fontsize=7, color=COLORS['stage1'], ha='center', zorder=4)
    draw_arrow(ax, 4.4, Y, X_b11 - cw/2, Y)
    draw_arrow(ax, X_b11 + cw/2, Y, 6.65, Y)
    
    # Sum 1-1 to Block 1-2 Split
    draw_arrow(ax, 6.95, Y, 7.0, Y)

    # Block 1-2
    draw_modern_card(ax, X_b12, Y, cw, ch, "RESBLOCK 1-2\n(STAGE 1)", "Conv1d (3x1, s=1, p=1) x 2\n\nBatchNorm1d\n+ ReLU\n\nIdentity Shortcut", header_color=COLORS['stage1'])
    draw_circle(ax, 9.2, Y) # Sum 1-2
    
    # Block 1-2 Shortcut and Connections (High shortcut: Y=6.2)
    ax.plot([7.0, 7.0, 9.2, 9.2], [Y, 6.2, 6.2, 4.15], color=COLORS['stage1'], lw=1.2, zorder=2)
    draw_arrow(ax, 9.2, 4.25, 9.2, 4.15, color=COLORS['stage1'])
    ax.text(8.0, 6.4, "Identity", fontsize=7, color=COLORS['stage1'], ha='center', zorder=4)
    draw_arrow(ax, 7.0, Y, X_b12 - cw/2, Y)
    draw_arrow(ax, X_b12 + cw/2, Y, 9.05, Y)

    # Stage 1 to Stage 2 (with Shape Label)
    draw_arrow(ax, 9.35, Y, 10.5, Y)
    ax.text(9.9, 2.3, "Shape: (32, 52)", fontsize=7, fontweight='bold', color=COLORS['stage1'], ha='center', zorder=4)


    # --- STAGE 2 (64 Channels) ---
    draw_stage_bg(ax, X_s2_box, Y, 5.8, 4.8, "Stage 2 (64 channels, length 26)")
    
    # Block 2-1 (Downsample)
    draw_modern_card(ax, X_b21, Y, cw, ch, "RESBLOCK 2-1\n(STAGE 2)", "Conv1d (3x1, s=2, p=1)\n+ Conv1d\n\nBatchNorm1d\n+ ReLU\n\n1x1 Conv Shortcut (s=2)", header_color=COLORS['stage2'])
    draw_circle(ax, 12.9, Y) # Sum 2-1
    
    # Block 2-1 Shortcut and Connections (Low shortcut: Y=5.5 with 1x1 Conv box)
    ax.plot([10.5, 10.5, 12.9, 12.9], [Y, 5.5, 5.5, 4.15], color=COLORS['stage2'], lw=1.2, zorder=2)
    draw_modern_card(ax, 11.7, 5.5, 1.2, 0.45, "CONV 1x1", "stride=2\nBN", header_color=COLORS['stage2'], ec=COLORS['stage2'])
    draw_arrow(ax, 12.9, 4.25, 12.9, 4.15, color=COLORS['stage2'])
    draw_arrow(ax, 10.5, Y, X_b21 - cw/2, Y)
    draw_arrow(ax, X_b21 + cw/2, Y, 12.75, Y)
    
    # Sum 2-1 to Block 2-2 Split
    draw_arrow(ax, 13.05, Y, 13.1, Y)

    # Block 2-2
    draw_modern_card(ax, X_b22, Y, cw, ch, "RESBLOCK 2-2\n(STAGE 2)", "Conv1d (3x1, s=1, p=1) x 2\n\nBatchNorm1d\n+ ReLU\n\nIdentity Shortcut", header_color=COLORS['stage2'])
    draw_circle(ax, 15.3, Y) # Sum 2-2
    
    # Block 2-2 Shortcut and Connections (High shortcut: Y=6.2)
    ax.plot([13.1, 13.1, 15.3, 15.3], [Y, 6.2, 6.2, 4.15], color=COLORS['stage2'], lw=1.2, zorder=2)
    draw_arrow(ax, 15.3, 4.25, 15.3, 4.15, color=COLORS['stage2'])
    ax.text(14.1, 6.4, "Identity", fontsize=7, color=COLORS['stage2'], ha='center', zorder=4)
    draw_arrow(ax, 13.1, Y, X_b22 - cw/2, Y)
    draw_arrow(ax, X_b22 + cw/2, Y, 15.15, Y)

    # Stage 2 to Stage 3 (with Shape Label)
    draw_arrow(ax, 15.45, Y, 16.6, Y)
    ax.text(16.0, 2.3, "Shape: (64, 26)", fontsize=7, fontweight='bold', color=COLORS['stage2'], ha='center', zorder=4)


    # --- STAGE 3 (128 Channels) ---
    draw_stage_bg(ax, X_s3_box, Y, 5.8, 4.8, "Stage 3 (128 channels, length 13)")
    
    # Block 3-1 (Downsample)
    draw_modern_card(ax, X_b31, Y, cw, ch, "RESBLOCK 3-1\n(STAGE 3)", "Conv1d (3x1, s=2, p=1)\n+ Conv1d\n\nBatchNorm1d\n+ ReLU\n\n1x1 Conv Shortcut (s=2)", header_color=COLORS['stage3'])
    draw_circle(ax, 19.0, Y) # Sum 3-1
    
    # Block 3-1 Shortcut and Connections (Low shortcut: Y=5.5 with 1x1 Conv box)
    ax.plot([16.6, 16.6, 19.0, 19.0], [Y, 5.5, 5.5, 4.15], color=COLORS['stage3'], lw=1.2, zorder=2)
    draw_modern_card(ax, 17.8, 5.5, 1.2, 0.45, "CONV 1x1", "stride=2\nBN", header_color=COLORS['stage3'], ec=COLORS['stage3'])
    draw_arrow(ax, 19.0, 4.25, 19.0, 4.15, color=COLORS['stage3'])
    draw_arrow(ax, 16.6, Y, X_b31 - cw/2, Y)
    draw_arrow(ax, X_b31 + cw/2, Y, 18.85, Y)
    
    # Sum 3-1 to Block 3-2 Split
    draw_arrow(ax, 19.15, Y, 19.2, Y)

    # Block 3-2
    draw_modern_card(ax, X_b32, Y, cw, ch, "RESBLOCK 3-2\n(STAGE 3)", "Conv1d (3x1, s=1, p=1) x 2\n\nBatchNorm1d\n+ ReLU\n\nIdentity Shortcut", header_color=COLORS['stage3'])
    draw_circle(ax, 21.4, Y) # Sum 3-2
    
    # Block 3-2 Shortcut and Connections (High shortcut: Y=6.2)
    ax.plot([19.2, 19.2, 21.4, 21.4], [Y, 6.2, 6.2, 4.15], color=COLORS['stage3'], lw=1.2, zorder=2)
    draw_arrow(ax, 21.4, 4.25, 21.4, 4.15, color=COLORS['stage3'])
    ax.text(20.2, 6.4, "Identity", fontsize=7, color=COLORS['stage3'], ha='center', zorder=4)
    draw_arrow(ax, 19.2, Y, X_b32 - cw/2, Y)
    draw_arrow(ax, X_b32 + cw/2, Y, 21.25, Y)

    # Stage 3 to Decoder GAP (with Shape Label)
    draw_arrow(ax, 21.55, Y, X_gap - cw/2, Y)
    ax.text(22.3, 2.3, "Shape: (128, 13)", fontsize=7, fontweight='bold', color=COLORS['classifier'], ha='center', zorder=4)


    # --- 6. Classifier (Decoder) ---
    draw_modern_card(ax, X_gap, Y, cw, ch, "GLOBAL AVERAGE\nPOOL", "AdaptiveAvgPool1d (1)\n\nShape:\n128 x 13 -> 128 x 1", header_color=COLORS['classifier'])
    draw_arrow(ax, X_gap + cw/2, Y, X_flat - cw/2, Y)

    draw_modern_card(ax, X_flat, Y, cw, ch, "FLATTEN", "Reshape Tensor\nto Vector\n\nShape:\n128 x 1 -> 128", header_color=COLORS['classifier'])
    draw_arrow(ax, X_flat + cw/2, Y, X_fc1 - cw/2, Y)

    draw_modern_card(ax, X_fc1, Y, cw, ch, "FULLY CONNECTED\n1", "Linear (128 -> 64)\n\nReLU + Dropout\n(p=0.3)", header_color=COLORS['classifier'])
    draw_arrow(ax, X_fc1 + cw/2, Y, X_fc2 - cw/2, Y)

    draw_modern_card(ax, X_fc2, Y, cw, ch, "FULLY CONNECTED\n2", "Linear (64 -> 4)\n\nOutputs Raw\nClass Logits", header_color=COLORS['classifier'])
    draw_arrow(ax, X_fc2 + cw/2, Y, X_out - cw/2, Y)

    # --- 7. Output Card ---
    draw_modern_card(ax, X_out, Y, cw, ch, "OUTPUT LOGITS", "Softmax Classification\n\n4 Heartbeat\nCategories", header_color=COLORS['output'])

    # Title Banner (SCI style, minimal, elegant)
    ax.text(17.0, 7.3, "1D-ResNet ECG Classification Model Architecture", ha='center', va='center', fontsize=14, fontweight='bold', color='#263238')

    plt.tight_layout()
    os.makedirs('C:/Users/Ryan/Desktop/机器学习作业/analysis_data', exist_ok=True)
    plt.savefig('C:/Users/Ryan/Desktop/机器学习作业/analysis_data/resnet1d_architecture.png', bbox_inches='tight', dpi=300)
    plt.close()
    print("Done")

if __name__ == '__main__':
    create_diagram()
