import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os
import io

def main():
    out_dir = r"C:\Users\Ryan\Desktop\机器学习作业\analysis_data"
    os.makedirs(out_dir, exist_ok=True)
    
    data_path = r"C:\Users\Ryan\Desktop\机器学习作业\train.csv"
    print(f"Loading data from {data_path}...")
    df = pd.read_csv(data_path)

    # 1. Basic Stats
    summary_path = os.path.join(out_dir, "summary.txt")
    with open(summary_path, 'w', encoding='utf-8') as f:
        f.write("=== Dataset Info ===\n")
        buf = io.StringIO()
        df.info(buf=buf)
        f.write(buf.getvalue())
        f.write("\n=== Missing Values ===\n")
        f.write(str(df.isnull().sum()))
        f.write("\n\n=== Label Distribution ===\n")
        f.write(str(df['label'].value_counts()))
        f.write("\n\n")

    # Plot 1: Label Distribution
    print("Generating Plot 1: Label Distribution")
    plt.figure(figsize=(8, 6))
    label_counts = df['label'].value_counts()
    ax = label_counts.plot(kind='bar', color='skyblue', edgecolor='black')
    plt.title('Distribution of Heartbeat Labels')
    plt.xlabel('Label Class')
    plt.ylabel('Number of Samples')
    plt.xticks(rotation=0)
    for p in ax.patches:
        ax.annotate(str(int(p.get_height())), (p.get_x() + p.get_width() / 2., p.get_height()), ha='center', va='center', xytext=(0, 5), textcoords='offset points')
    plt.grid(axis='y', linestyle='--', alpha=0.7)
    plt.tight_layout()
    plt.savefig(os.path.join(out_dir, "1_label_distribution.png"))
    plt.close()

    print("Parsing heartbeat signals (using stratified sampling for efficiency in advanced plots)...")
    # For speed and memory efficiency in PCA/KDE, we sample max 2500 per class (10000 max total)
    dfs = []
    for c in df['label'].unique():
        subset = df[df['label'] == c]
        dfs.append(subset.sample(n=min(len(subset), 2500), random_state=42))
    df_sample = pd.concat(dfs).reset_index(drop=True)
    
    signals_list = []
    for s in df_sample['heartbeat_signals']:
        signals_list.append(np.array(s.split(','), dtype=float))
    X = np.array(signals_list)
    y = df_sample['label'].values
    classes = np.unique(y)

    # Plot 2: Sample waveforms
    print("Generating Plot 2: Sample waveforms")
    plt.figure(figsize=(12, 6))
    for c in sorted(classes):
        idx = np.where(y == c)[0][0]
        plt.plot(X[idx], label=f'Class {c}')
    plt.title('Heartbeat Signal Waveform (1 Sample per Class)')
    plt.xlabel('Time Step')
    plt.ylabel('Signal Amplitude')
    plt.legend()
    plt.grid(True, linestyle='--', alpha=0.6)
    plt.tight_layout()
    plt.savefig(os.path.join(out_dir, "2_sample_waveforms.png"))
    plt.close()

    # Plot 3: Mean waveforms
    print("Generating Plot 3: Mean waveforms")
    plt.figure(figsize=(12, 6))
    for c in sorted(classes):
        X_c = X[y == c]
        mean_signal = np.mean(X_c, axis=0)
        plt.plot(mean_signal, label=f'Class {c} (Mean)')
    plt.title('Mean Heartbeat Signal Waveform per Class')
    plt.xlabel('Time Step')
    plt.ylabel('Average Signal Amplitude')
    plt.legend()
    plt.grid(True, linestyle='--', alpha=0.6)
    plt.tight_layout()
    plt.savefig(os.path.join(out_dir, "3_mean_waveforms.png"))
    plt.close()

    # Plot 4: Signal Variance Boxplot
    print("Generating Plot 4: Variance Boxplot")
    variances = np.var(X, axis=1)
    df_var = pd.DataFrame({'Label': y, 'Variance': variances})
    plt.figure(figsize=(10, 6))
    df_var.boxplot(column='Variance', by='Label', grid=False, patch_artist=True)
    plt.title('Boxplot of Signal Variances by Class')
    plt.suptitle('')
    plt.xlabel('Label Class')
    plt.ylabel('Signal Variance')
    plt.tight_layout()
    plt.savefig(os.path.join(out_dir, "4_signal_variance_boxplot.png"))
    plt.close()

    # Plot 5: Signal Max Value Histogram
    print("Generating Plot 5: Max Value Distribution")
    max_vals = np.max(X, axis=1)
    plt.figure(figsize=(10, 6))
    for c in sorted(classes):
        plt.hist(max_vals[y == c], bins=50, alpha=0.5, label=f'Class {c}', density=True)
    plt.title('Distribution of Maximum Signal Amplitudes')
    plt.xlabel('Maximum Amplitude')
    plt.ylabel('Density')
    plt.legend()
    plt.grid(True, linestyle='--', alpha=0.6)
    plt.tight_layout()
    plt.savefig(os.path.join(out_dir, "5_signal_max_hist.png"))
    plt.close()

    # Plot 6: Peak Location Histogram
    print("Generating Plot 6: Peak Location Distribution")
    peak_locs = np.argmax(X, axis=1)
    plt.figure(figsize=(10, 6))
    for c in sorted(classes):
        plt.hist(peak_locs[y == c], bins=range(0, 206, 5), alpha=0.5, label=f'Class {c}', density=True)
    plt.title('Distribution of Peak (Max Value) Locations')
    plt.xlabel('Time Step Index')
    plt.ylabel('Density')
    plt.legend()
    plt.grid(True, linestyle='--', alpha=0.6)
    plt.tight_layout()
    plt.savefig(os.path.join(out_dir, "6_peak_location_hist.png"))
    plt.close()

    # Plot 7: PCA 2D Scatter Plot
    print("Generating Plot 7: PCA Scatter")
    try:
        from sklearn.decomposition import PCA
        pca = PCA(n_components=2)
        X_pca = pca.fit_transform(X)
        plt.figure(figsize=(10, 8))
        scatter = plt.scatter(X_pca[:, 0], X_pca[:, 1], c=y, cmap='viridis', alpha=0.6, s=10)
        plt.colorbar(scatter, label='Class Label')
        plt.title('PCA 2D Projection of Heartbeat Signals')
        plt.xlabel(f'Principal Component 1 ({pca.explained_variance_ratio_[0]*100:.1f}%)')
        plt.ylabel(f'Principal Component 2 ({pca.explained_variance_ratio_[1]*100:.1f}%)')
        plt.grid(True, linestyle='--', alpha=0.6)
        plt.tight_layout()
        plt.savefig(os.path.join(out_dir, "7_pca_scatter.png"))
        plt.close()
    except Exception as e:
        print(f"PCA plot failed: {e}")

    # Plot 8: Temporal Correlation Matrix (Heatmap)
    print("Generating Plot 8: Temporal Correlation Heatmap")
    try:
        # Subsample time steps to 41 points (every 5th point) to make heatmap readable
        X_sub = X[:, ::5]
        corr_matrix = np.corrcoef(X_sub, rowvar=False)
        plt.figure(figsize=(10, 8))
        plt.imshow(corr_matrix, cmap='coolwarm', aspect='auto', origin='lower')
        plt.colorbar(label='Correlation')
        plt.title('Correlation Matrix of Subsampled Time Steps')
        plt.xlabel('Time Step (Subsampled)')
        plt.ylabel('Time Step (Subsampled)')
        plt.tight_layout()
        plt.savefig(os.path.join(out_dir, "8_time_correlation_heatmap.png"))
        plt.close()
    except Exception as e:
        print(f"Correlation plot failed: {e}")

    # Append explanations to summary.txt
    print("Appending explanations to summary.txt...")
    explanation_text = """
=== 图像详细解释与统计信息 ===

1. 1_label_distribution.png (标签分布柱状图)
   - 统计信息：柱状图上方标注了准确的样本数量，展示了四个类别的极度不平衡（如类别0的样本数远超其他）。
   - 业务解释：这反映了现实中大部分采集到的心跳信号可能属于“正常”类，而代表疾病的少数类较为罕见。模型训练时需关注长尾效应。

2. 2_sample_waveforms.png (单样本波形对比图)
   - 统计信息：横坐标是0-204的205个时间步，纵坐标是归一化振幅。展示的是真实的单条心跳记录。
   - 业务解释：帮助我们直观感受原始数据的起伏状态和噪音情况。可以看出不同类别的波峰形态存在明显视觉差异。

3. 3_mean_waveforms.png (类别平均波形图)
   - 统计信息：对每个类别计算各时间步的平均振幅。
   - 业务解释：平滑了单一记录中的随机白噪声，揭示了不同类别心电图信号的“宏观共性特征”。这对判断算法能否学习到类别差异至关重要。

4. 4_signal_variance_boxplot.png (信号方差箱线图)
   - 统计信息：计算了每条信号自身205个数值的方差，并按标签绘制箱线图。展示了中位数、四分位距和异常值。
   - 业务解释：方差反映了心电信号波动的剧烈程度。箱线图可用于观察不同类别的心跳波动是否有显著的能量差异，有助于特征工程。

5. 5_signal_max_hist.png (信号最大振幅分布直方图)
   - 统计信息：计算了每个样本序列中的最大值（波峰高度），并绘制密度直方图。
   - 业务解释：心电图的R波波峰高度常常是判别某些心脏异常的重要指标。此图能够揭示不同类别样本在极限振幅上的统计学分布差异。

6. 6_peak_location_hist.png (峰值出现位置分布图)
   - 统计信息：计算每个样本产生最大值的横坐标（时间步索引），并进行密度统计。
   - 业务解释：此图非常关键，它能展示心跳最高峰的出现“时机”。如果某些疾病导致心跳延迟或早搏，这个直方图的分布中心（或多峰特征）就会不同。

7. 7_pca_scatter.png (PCA 2D 降维散点图)
   - 统计信息：使用主成分分析 (PCA) 将205维的数据压缩到2维。图轴标注了保留的方差解释率。
   - 业务解释：降维可以帮我们在平面上直观观察数据的“可分性”。如果在2D散点图中不同颜色的点自然聚成独立的簇，说明数据很容易被分类器区分。

8. 8_time_correlation_heatmap.png (时间步相关性热力图)
   - 统计信息：每隔5个时间步采样一次，计算特征之间的皮尔逊相关系数矩阵。
   - 业务解释：揭示了心电信号在不同时刻的自相关性。通常相邻时刻会呈现出高度正相关，该图有助于判断信号是否具有明显的周期循环或前后依赖效应。
"""
    with open(summary_path, 'a', encoding='utf-8') as f:
        f.write(explanation_text)

    print("All tasks completed.")

if __name__ == "__main__":
    main()
