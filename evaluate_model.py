import os
import time
import numpy as np
import pandas as pd
import torch
import matplotlib.pyplot as plt
import seaborn as sns
from torch.utils.data import Dataset, DataLoader
from sklearn.metrics import classification_report, confusion_matrix

# 设置随机种子保证复现
np.random.seed(42)
torch.manual_seed(42)

# 重用模型定义，确保和 train_model.py 一致
# 1D 残差块实现
class ResidualBlock1D(torch.nn.Module):
    def __init__(self, in_channels, out_channels, stride=1, downsample=None):
        super(ResidualBlock1D, self).__init__()
        self.conv1 = torch.nn.Conv1d(in_channels, out_channels, kernel_size=3, stride=stride, padding=1, bias=False)
        self.bn1 = torch.nn.BatchNorm1d(out_channels)
        self.relu = torch.nn.ReLU(inplace=True)
        self.conv2 = torch.nn.Conv1d(out_channels, out_channels, kernel_size=3, stride=1, padding=1, bias=False)
        self.bn2 = torch.nn.BatchNorm1d(out_channels)
        self.downsample = downsample
        
    def forward(self, x):
        residual = x
        out = self.conv1(x)
        out = self.bn1(out)
        out = self.relu(out)
        out = self.conv2(out)
        out = self.bn2(out)
        if self.downsample is not None:
            residual = self.downsample(x)
        out += residual
        out = self.relu(out)
        return out

# 1D-ResNet 模型实现
class ResNet1D(torch.nn.Module):
    def __init__(self, num_classes=4):
        super(ResNet1D, self).__init__()
        self.in_channels = 32
        self.conv = torch.nn.Conv1d(1, 32, kernel_size=7, stride=2, padding=3, bias=False)
        self.bn = torch.nn.BatchNorm1d(32)
        self.relu = torch.nn.ReLU(inplace=True)
        self.maxpool = torch.nn.MaxPool1d(kernel_size=3, stride=2, padding=1)
        self.layer1 = self._make_layer(32, 2, stride=1)
        self.layer2 = self._make_layer(64, 2, stride=2)
        self.layer3 = self._make_layer(128, 2, stride=2)
        self.avgpool = torch.nn.AdaptiveAvgPool1d(1)
        self.fc = torch.nn.Sequential(
            torch.nn.Flatten(),
            torch.nn.Linear(128, 64),
            torch.nn.ReLU(inplace=True),
            torch.nn.Dropout(0.3),
            torch.nn.Linear(64, num_classes)
        )
        
    def _make_layer(self, out_channels, blocks, stride=1):
        downsample = None
        if stride != 1 or self.in_channels != out_channels:
            downsample = torch.nn.Sequential(
                torch.nn.Conv1d(self.in_channels, out_channels, kernel_size=1, stride=stride, bias=False),
                torch.nn.BatchNorm1d(out_channels)
            )
        layers = []
        layers.append(ResidualBlock1D(self.in_channels, out_channels, stride, downsample))
        self.in_channels = out_channels
        for _ in range(1, blocks):
            layers.append(ResidualBlock1D(self.in_channels, out_channels))
        return torch.nn.Sequential(*layers)
        
    def forward(self, x):
        x = self.conv(x)
        x = self.bn(x)
        x = self.relu(x)
        x = self.maxpool(x)
        x = self.layer1(x)
        x = self.layer2(x)
        x = self.layer3(x)
        x = self.avgpool(x)
        x = self.fc(x)
        return x

class ECGDataset(Dataset):
    def __init__(self, csv_path):
        print(f"Loading data from {csv_path}...")
        df = pd.read_csv(csv_path)
        print("Parsing signals...")
        signals_list = []
        for signal_str in df['heartbeat_signals']:
            signals_list.append(np.fromstring(signal_str, sep=',', dtype=np.float32))
        self.signals = np.stack(signals_list)
        self.signals = self.signals[:, np.newaxis, :]
        self.labels = df['label'].values.astype(np.int64)
        
    def __len__(self):
        return len(self.labels)
    
    def __getitem__(self, idx):
        return torch.tensor(self.signals[idx], dtype=torch.float32), torch.tensor(self.labels[idx], dtype=torch.long)

def plot_curves(history_path, save_path):
    print(f"Plotting training curves from {history_path}...")
    if not os.path.exists(history_path):
        print("History file not found, skipping curve plotting.")
        return
    history = pd.read_csv(history_path)
    epochs = range(1, len(history) + 1)
    
    plt.figure(figsize=(14, 5))
    
    # 损失曲线
    plt.subplot(1, 2, 1)
    plt.plot(epochs, history['train_loss'], 'o-', label='Train Loss', color='#3498db', linewidth=2)
    plt.plot(epochs, history['val_loss'], 's-', label='Val Loss', color='#e74c3c', linewidth=2)
    plt.title('Training & Validation Loss', fontsize=12, fontweight='bold', pad=10)
    plt.xlabel('Epochs', fontsize=10)
    plt.ylabel('Loss', fontsize=10)
    plt.grid(True, linestyle='--', alpha=0.6)
    plt.legend(frameon=True, facecolor='white', edgecolor='none')
    
    # 准确率曲线
    plt.subplot(1, 2, 2)
    plt.plot(epochs, history['train_acc'] * 100, 'o-', label='Train Acc', color='#2ecc71', linewidth=2)
    plt.plot(epochs, history['val_acc'] * 100, 's-', label='Val Acc', color='#f39c12', linewidth=2)
    plt.title('Training & Validation Accuracy', fontsize=12, fontweight='bold', pad=10)
    plt.xlabel('Epochs', fontsize=10)
    plt.ylabel('Accuracy (%)', fontsize=10)
    plt.grid(True, linestyle='--', alpha=0.6)
    plt.legend(frameon=True, facecolor='white', edgecolor='none')
    
    plt.tight_layout()
    plt.savefig(save_path, dpi=300)
    plt.close()
    print(f"Training curves saved to {save_path}")

def plot_confusion_matrix(y_true, y_pred, save_path):
    print("Plotting confusion matrix...")
    cm = confusion_matrix(y_true, y_pred)
    cm_percent = cm.astype('float') / cm.sum(axis=1)[:, np.newaxis] * 100
    
    labels = ['Class 0', 'Class 1', 'Class 2', 'Class 3']
    
    plt.figure(figsize=(8, 6.5))
    # 组装数量和百分比标签
    annot = np.empty_like(cm, dtype=object)
    for i in range(cm.shape[0]):
        for j in range(cm.shape[1]):
            annot[i, j] = f"{cm[i, j]}\n({cm_percent[i, j]:.2f}%)"
            
    sns.heatmap(cm, annot=annot, fmt='', cmap='Blues', xticklabels=labels, yticklabels=labels,
                cbar=True, square=True, annot_kws={"size": 10, "weight": "bold"})
    
    plt.title('Confusion Matrix (Normalized & Counts)', fontsize=14, fontweight='bold', pad=15)
    plt.xlabel('Predicted Label', fontsize=11, labelpad=10)
    plt.ylabel('True Label', fontsize=11, labelpad=10)
    plt.tight_layout()
    plt.savefig(save_path, dpi=300)
    plt.close()
    print(f"Confusion matrix saved to {save_path}")

def evaluate():
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Using device: {device}")
    
    # 1. 加载测试集
    test_dataset = ECGDataset("data/TestSet.csv")
    test_loader = DataLoader(test_dataset, batch_size=256, shuffle=False, num_workers=0)
    
    # 2. 实例化模型并加载权重
    model = ResNet1D(num_classes=4).to(device)
    model_path = "models/best_model.pth"
    if not os.path.exists(model_path):
        print(f"Error: Model weights not found at {model_path}")
        return
        
    model.load_state_dict(torch.load(model_path, map_location=device))
    model.eval()
    print(f"Loaded best model weights from {model_path}")
    
    # 3. 在测试集上进行推理
    y_true = []
    y_pred = []
    
    start_time = time.time()
    with torch.no_grad():
        for signals, labels in test_loader:
            signals = signals.to(device)
            outputs = model(signals)
            _, predicted = torch.max(outputs, 1)
            y_true.extend(labels.numpy())
            y_pred.extend(predicted.cpu().numpy())
            
    total_time = time.time() - start_time
    y_true = np.array(y_true)
    y_pred = np.array(y_pred)
    
    avg_inference_time_ms = (total_time / len(y_true)) * 1000
    print(f"Evaluation completed. Total evaluation time: {total_time:.2f}s.")
    print(f"Average inference latency per heartbeat: {avg_inference_time_ms:.4f} ms")
    
    # 4. 生成分类报告
    report = classification_report(y_true, y_pred, target_names=['Class 0', 'Class 1', 'Class 2', 'Class 3'], digits=4)
    print("\n================ Classification Report ================")
    print(report)
    print("========================================================\n")
    
    # 将报告和统计结果输出为文本以备写入 summary.txt
    summary_metrics_path = "analysis_data/test_metrics.txt"
    with open(summary_metrics_path, "w", encoding="utf-8") as f:
        f.write("=== Test Dataset Performance Metrics ===\n")
        f.write(f"Average inference latency per heartbeat: {avg_inference_time_ms:.4f} ms\n")
        f.write("\nClassification Report:\n")
        f.write(report)
        
    # 5. 绘制混淆矩阵和训练曲线
    plot_curves("analysis_data/training_history.csv", "analysis_data/10_training_curves.png")
    plot_confusion_matrix(y_true, y_pred, "analysis_data/11_confusion_matrix.png")

if __name__ == "__main__":
    evaluate()
