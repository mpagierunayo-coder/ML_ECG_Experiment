import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np
import os

def create_solution_a_diagram():
    # Create a nice canvas with 300 DPI for publication quality
    # We choose a landscape layout where left is Side A and right is Side B
    fig, ax = plt.subplots(figsize=(15, 10), dpi=300)
    ax.set_xlim(0, 16)
    ax.set_ylim(0, 10)
    ax.axis('off')

    # Color scheme from previous scripts to maintain visual consistency
    COLORS = {
        'input': '#455A64',       # Dark Blue-Grey
        'stem': '#2E7D32',        # Forest Green
        'stage1': '#1565C0',      # Vibrant Blue
        'stage2': '#E65100',      # Vibrant Orange
        'stage3': '#4A148C',      # Vibrant Purple
        'classifier': '#C2185B',  # Vibrant Pink/Magenta
        'output': '#37474F',      # Dark Slate
        'bg_dashed': '#CCCCCC',
        'block_bg': '#FFFFFF',
        'shadow': '#E0E0E0'
    }

    # Card drawing function matching the aesthetic of the original project
    def draw_modern_card(ax, x, y, w, h, header_text, body_text="", header_color='#1565C0', body_color='#FFFFFF', ec='#B0BEC5', text_offset_y=0.0):
        # 1. Drop shadow for premium elevation look
        shadow_offset_x = 0.03
        shadow_offset_y = -0.03
        shadow = patches.FancyBboxPatch((x-w/2+shadow_offset_x, y-h/2+shadow_offset_y), w, h,
                                         boxstyle="round,pad=0.0,rounding_size=0.08",
                                         fc=COLORS['shadow'], ec='none', zorder=2)
        ax.add_patch(shadow)

        if not body_text:
            # 2. Thin card without body text (pure color block, white bold text centered)
            body = patches.FancyBboxPatch((x-w/2, y-h/2), w, h,
                                           boxstyle="round,pad=0.0,rounding_size=0.08",
                                           fc=header_color, ec=header_color, lw=0, zorder=3)
            ax.add_patch(body)
            ax.text(x, y, header_text, ha='center', va='center', fontsize=7.5, fontweight='bold', color='#FFFFFF', zorder=5)
        else:
            # 3. Double-layer card with Header and Body
            body = patches.FancyBboxPatch((x-w/2, y-h/2), w, h,
                                           boxstyle="round,pad=0.0,rounding_size=0.08",
                                           fc=body_color, ec=ec, lw=1.2, zorder=3)
            ax.add_patch(body)

            hh = h * 0.35 if h > 0.8 else h * 0.42
            header = patches.FancyBboxPatch((x-w/2, y+h/2-hh), w, hh,
                                             boxstyle="round,pad=0.0,rounding_size=0.08",
                                             fc=header_color, ec=header_color, lw=0, zorder=4)
            ax.add_patch(header)
            
            # Cover bottom rounded corners of the header
            cover = patches.Rectangle((x-w/2, y+h/2-hh), w, hh/2,
                                      fc=header_color, ec=header_color, lw=0, zorder=4)
            ax.add_patch(cover)

            # Text rendering
            ax.text(x, y+h/2-hh/2, header_text, ha='center', va='center', fontsize=7.5, fontweight='bold', color='#FFFFFF', zorder=5)
            ax.text(x, y-hh/2 + text_offset_y, body_text, ha='center', va='center', fontsize=7, fontweight='semibold', color='#37474F', zorder=5)

    def draw_mini_ecg(ax, x, y, w, h):
        # Draw a mini ECG signal inside the Input card body
        xs = np.linspace(x-w/2, x+w/2, 100)
        ys = np.zeros_like(xs)
        rel_x = xs - (x-w/2)
        for i, rx in enumerate(rel_x):
            pct = rx / w
            if 0.15 < pct < 0.25:
                ys[i] = 0.15 * np.sin((pct - 0.15) / 0.1 * np.pi)
            elif 0.3 < pct < 0.33:
                ys[i] = -0.15 * (pct - 0.3) / 0.03
            elif 0.33 <= pct <= 0.38:
                ys[i] = 0.8 * np.sin((pct - 0.33) / 0.05 * np.pi)
            elif 0.38 < pct < 0.43:
                ys[i] = -0.3 * np.sin((pct - 0.38) / 0.05 * np.pi)
            elif 0.55 < pct < 0.7:
                ys[i] = 0.25 * np.sin((pct - 0.55) / 0.15 * np.pi)
        ys_scaled = y + ys * h
        ax.plot(xs, ys_scaled, color='#E53935', lw=1.0, zorder=6)

    def draw_arrow(ax, x1, y1, x2, y2, text="", color='#546E7A', lw=1.5, ls='-', font_color='#37474F'):
        ax.annotate('', xy=(x2, y2), xytext=(x1, y1),
                    arrowprops=dict(facecolor=color, edgecolor=color, arrowstyle="-|>", lw=lw, ls=ls, mutation_scale=10),
                    zorder=2)
        if text:
            # Place shape label at middle of the arrow to show tensor flows
            ax.text((x1+x2)/2 + 0.15, (y1+y2)/2, text, ha='left', va='center', fontsize=7, fontweight='bold', color=font_color, zorder=4)

    def draw_circle(ax, x, y, text="+", r=0.15, ec='#37474F'):
        circle = patches.Circle((x, y), r, fc='#FFFFFF', ec=ec, lw=1.2, zorder=3)
        ax.add_patch(circle)
        ax.text(x, y, text, ha='center', va='center', fontsize=10, fontweight='bold', color=ec, zorder=4)

    # ------------------ Outer Bounding Boxes for Side A and Side B ------------------
    # Draw gray dashed borders to separate macro and micro diagrams
    rect_a = patches.Rectangle((0.5, 0.4), 6.5, 8.8, fill=True, fc='#FAFAFA', ec='#CFD8DC', lw=1.2, ls='--', zorder=1)
    rect_b = patches.Rectangle((7.8, 0.4), 7.7, 8.8, fill=True, fc='#FAFAFA', ec='#CFD8DC', lw=1.2, ls='--', zorder=1)
    ax.add_patch(rect_a)
    ax.add_patch(rect_b)

    # Subtitle Banners for both sides
    ax.text(3.75, 8.9, "Side A: Macro Architecture", ha='center', va='center', fontsize=10, fontweight='bold', color='#37474F')
    ax.text(11.65, 8.9, "Side B: 1D Residual Block Detail", ha='center', va='center', fontsize=10, fontweight='bold', color='#37474F')


    # ==================== SIDE A: MACRO ARCHITECTURE ====================
    cw_a = 2.4
    ch_a = 0.72
    X_a = 3.5

    # 1. Cards representing layers (Y-coordinates are compressed for tighter spacing)
    # Input ECG Card (widened to 3.0, height increased to 1.05 to fit ECG curve inside)
    cw_input = 3.0
    ch_input = 1.05
    Y_input = 7.7
    draw_modern_card(ax, X_a, Y_input, cw_input, ch_input, "INPUT ECG", "Normalized ECG Waveform\n(Batch, 1, L)", header_color=COLORS['input'], text_offset_y=0.22)
    # Draw the miniature ECG wave in the bottom half of the input card
    draw_mini_ecg(ax, X_a, Y_input - ch_input/2 + 0.22, cw_input * 0.85, ch_input * 0.3)
    
    # Stem Card (Input Projection)
    Y_stem = 6.3
    draw_modern_card(ax, X_a, Y_stem, cw_a, ch_a, "INPUT PROJECTION (STEM)", "Conv1d (k=7, s=2)\nMaxPool1d (k=3, s=2)", header_color=COLORS['stem'])
    
    # Stage 1 Card
    Y_stage1 = 5.2
    draw_modern_card(ax, X_a, Y_stage1, cw_a, ch_a, "STAGE 1", "2x Residual Blocks\nChannels: 32", header_color=COLORS['stage1'])
    
    # Stage 2 Card
    Y_stage2 = 4.1
    draw_modern_card(ax, X_a, Y_stage2, cw_a, ch_a, "STAGE 2", "2x Residual Blocks\nChannels: 64", header_color=COLORS['stage2'])
    
    # Stage 3 Card
    Y_stage3 = 3.0
    draw_modern_card(ax, X_a, Y_stage3, cw_a, ch_a, "STAGE 3", "2x Residual Blocks\nChannels: 128", header_color=COLORS['stage3'])
    
    # Global Average Pooling
    Y_gap = 1.9
    draw_modern_card(ax, X_a, Y_gap, cw_a, ch_a, "GLOBAL AVG POOL", "AdaptiveAvgPool1d (1)", header_color=COLORS['classifier'])
    
    # Fully Connected Classifier
    Y_fc = 0.8
    draw_modern_card(ax, X_a, Y_fc, cw_a, ch_a, "CLASSIFIER (FCs)", "Linear + Dropout + Linear\n(4 output classes)", header_color=COLORS['classifier'])

    # 2. Arrows & Shape dimension flow (strictly corrected and compressed)
    draw_arrow(ax, X_a, Y_input - ch_input/2, X_a, Y_stem + ch_a/2, "[Batch, 1, L]")
    draw_arrow(ax, X_a, Y_stem - ch_a/2, X_a, Y_stage1 + ch_a/2, "[Batch, 32, L/4]")
    draw_arrow(ax, X_a, Y_stage1 - ch_a/2, X_a, Y_stage2 + ch_a/2, "[Batch, 32, L/4]")
    draw_arrow(ax, X_a, Y_stage2 - ch_a/2, X_a, Y_stage3 + ch_a/2, "[Batch, 64, L/8]")
    draw_arrow(ax, X_a, Y_stage3 - ch_a/2, X_a, Y_gap + ch_a/2, "[Batch, 128, L/16]")
    draw_arrow(ax, X_a, Y_gap - ch_a/2, X_a, Y_fc + ch_a/2, "[Batch, 128]")


    # ==================== SIDE B: 1D RESIDUAL BLOCK DETAIL ====================
    X_b_center = 11.65
    X_b_main = 10.4
    X_b_shortcut = 12.9
    cw_b = 2.1
    ch_b = 0.55
    ch_thin = 0.32  # Thinner height for layers with no description text to compress vertical gaps

    # 1. Inputs/Outputs endpoints
    ax.text(X_b_center, 8.2, "Input Tensor (x)", ha='center', va='center', fontsize=8, fontweight='bold', color='#37474F')
    
    # Split junction
    junction_y = 7.7
    ax.plot([X_b_main, X_b_shortcut], [junction_y, junction_y], color='#546E7A', lw=1.5)
    ax.plot([X_b_center, X_b_center], [8.0, junction_y], color='#546E7A', lw=1.5)
    
    # 2. Main Path (Left Column)
    # Conv1d-1
    draw_modern_card(ax, X_b_main, 7.0, cw_b, ch_b, "Conv 1D", "kernel size = 3, stride = s", header_color=COLORS['stage1'])
    # BN-1 (Thinner card, no body text, no extra bottom white spacing)
    draw_modern_card(ax, X_b_main, 6.1, cw_b, ch_thin, "BatchNorm 1D", "", header_color=COLORS['stage1'])
    # ReLU-1 (Thinner card, no body text, no extra bottom white spacing)
    draw_modern_card(ax, X_b_main, 5.3, 1.2, ch_thin, "ReLU", "", header_color='#78909C')
    # Conv1d-2
    draw_modern_card(ax, X_b_main, 4.4, cw_b, ch_b, "Conv 1D", "kernel size = 3, stride = 1", header_color=COLORS['stage1'])
    # BN-2 (Thinner card, no body text, no extra bottom white spacing)
    draw_modern_card(ax, X_b_main, 3.5, cw_b, ch_thin, "BatchNorm 1D", "", header_color=COLORS['stage1'])

    # Main Path Connections (adjusted for thin cards)
    draw_arrow(ax, X_b_main, junction_y, X_b_main, 7.0 + ch_b/2)
    draw_arrow(ax, X_b_main, 7.0 - ch_b/2, X_b_main, 6.1 + ch_thin/2)
    draw_arrow(ax, X_b_main, 6.1 - ch_thin/2, X_b_main, 5.3 + ch_thin/2)
    draw_arrow(ax, X_b_main, 5.3 - ch_thin/2, X_b_main, 4.4 + ch_b/2)
    draw_arrow(ax, X_b_main, 4.4 - ch_b/2, X_b_main, 3.5 + ch_thin/2)

    # 3. Shortcut Path (Right Column)
    # Projection block (Conv1d 1x1 + BN)
    draw_modern_card(ax, X_b_shortcut, 5.3, cw_b, 0.85, "Conv 1D (k=1) + BN", "stride = s\n(Used if dimensions mismatch)", header_color=COLORS['stage2'])
    
    # Shortcut Path Connections
    draw_arrow(ax, X_b_shortcut, junction_y, X_b_shortcut, 5.3 + 0.425)

    # Label text for Shortcut path logic (as requested)
    ax.text(X_b_shortcut + 0.15, 6.7, "Projection Shortcut for\nDownsampling / Identity\n(straight bypass) for others", 
            ha='left', va='center', fontsize=6, fontweight='bold', color='#E65100')

    # 4. Addition / Merge (circle with '+')
    sum_y = 2.4
    draw_circle(ax, X_b_center, sum_y, "+", r=0.18, ec=COLORS['stage3'])
    
    # Routes from main and shortcut paths to sum circle
    # Main path route
    ax.plot([X_b_main, X_b_main, X_b_center - 0.18], [3.5 - ch_thin/2, sum_y, sum_y], color='#546E7A', lw=1.5)
    draw_arrow(ax, X_b_center - 0.25, sum_y, X_b_center - 0.18, sum_y, color='#546E7A')
    
    # Shortcut path route
    ax.plot([X_b_shortcut, X_b_shortcut, X_b_center + 0.18], [5.3 - 0.425, sum_y, sum_y], color='#546E7A', lw=1.5)
    draw_arrow(ax, X_b_center + 0.25, sum_y, X_b_center + 0.18, sum_y, color='#546E7A')

    # 5. Final ReLU (Thinner card, no body text, no extra bottom white spacing) and Output
    draw_modern_card(ax, X_b_center, 1.6, 1.2, ch_thin, "ReLU", "", header_color='#78909C')
    draw_arrow(ax, X_b_center, sum_y - 0.18, X_b_center, 1.6 + ch_thin/2)
    
    # Output arrow
    draw_arrow(ax, X_b_center, 1.6 - ch_thin/2, X_b_center, 0.9)
    ax.text(X_b_center, 0.8, "Output Tensor", ha='center', va='top', fontsize=8, fontweight='bold', color='#37474F')


    # ==================== MAIN TITLE BANNER ====================
    ax.text(8.0, 9.6, "1D-ResNet ECG Classification Model Architecture", ha='center', va='center', fontsize=14, fontweight='bold', color='#263238')

    plt.tight_layout()
    os.makedirs('C:/Users/Ryan/Desktop/机器学习作业/analysis_data', exist_ok=True)
    plt.savefig('C:/Users/Ryan/Desktop/机器学习作业/analysis_data/resnet1d_architecture_redesigned.png', bbox_inches='tight', dpi=300)
    plt.close()
    print("Redesigned Solution A diagram created successfully.")

if __name__ == '__main__':
    create_solution_a_diagram()
