import pandas as pd
import matplotlib.pyplot as plt
import os
import numpy as np

def main():
    train_path = r"C:\Users\Ryan\Desktop\机器学习作业\data\TrainSet.csv"
    test_path = r"C:\Users\Ryan\Desktop\机器学习作业\data\TestSet.csv"
    out_dir = r"C:\Users\Ryan\Desktop\机器学习作业\analysis_data"
    
    print("Loading label data for visualization...")
    # 只加载 label 列，大幅提高速度并节省内存
    train_labels = pd.read_csv(train_path, usecols=['label'])['label']
    test_labels = pd.read_csv(test_path, usecols=['label'])['label']
    
    # 统计数量并按类别排序
    train_counts = train_labels.value_counts().sort_index()
    test_counts = test_labels.value_counts().sort_index()
    
    classes = train_counts.index.values
    x = np.arange(len(classes))
    width = 0.35  # 柱子宽度
    
    # 绘制分组柱状图
    fig, ax = plt.subplots(figsize=(10, 6))
    rects1 = ax.bar(x - width/2, train_counts.values, width, label='Train Set (80%)', color='skyblue', edgecolor='black')
    rects2 = ax.bar(x + width/2, test_counts.values, width, label='Test Set (20%)', color='salmon', edgecolor='black')
    
    # 图表装饰
    ax.set_ylabel('Number of Samples (Count)')
    ax.set_xlabel('Heartbeat Label Class')
    ax.set_title('Train vs Test Set Label Distribution (Stratified 8:2 Split)')
    ax.set_xticks(x)
    ax.set_xticklabels([f'Class {c}' for c in classes])
    ax.legend()
    
    # 在每个柱子上方标出具体数值
    for rects in [rects1, rects2]:
        for p in rects:
            height = p.get_height()
            ax.annotate(f'{int(height)}',
                        xy=(p.get_x() + p.get_width() / 2, height),
                        xytext=(0, 3),  # 垂直偏移3个像素
                        textcoords="offset points",
                        ha='center', va='bottom', fontsize=9)
                        
    plt.grid(axis='y', linestyle='--', alpha=0.7)
    plt.tight_layout()
    
    # 保存图片
    out_path = os.path.join(out_dir, "9_train_test_split.png")
    plt.savefig(out_path)
    plt.close()
    print(f"Visualization successfully saved to: {out_path}")

if __name__ == "__main__":
    main()
