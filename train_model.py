import os
import time
import numpy as np
import pandas as pd
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader

# 设置随机种子以保证实验可复现
def set_seed(seed=42):
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)
    torch.backends.cudnn.deterministic = True
    torch.backends.cudnn.benchmark = False

class ECGDataset(Dataset):
    def __init__(self, csv_path):
        print(f"Loading data from {csv_path}...")
        df = pd.read_csv(csv_path)
        
        # 解析 heartbeat_signals
        print("Parsing signals, this may take a moment...")
        start_time = time.time()
        # 使用 numpy 高效解析逗号分隔的字符串
        signals_list = []
        for signal_str in df['heartbeat_signals']:
            signals_list.append(np.fromstring(signal_str, sep=',', dtype=np.float32))
        
        self.signals = np.stack(signals_list)
        # 增加通道维度，输入 shape 需为 (batch, channels, seq_len)，这里 channels=1
        self.signals = self.signals[:, np.newaxis, :] 
        
        self.labels = df['label'].values.astype(np.int64)
        print(f"Loaded {len(self.labels)} samples in {time.time() - start_time:.2f} seconds.")
        
    def __len__(self):
        return len(self.labels)
    
    def __getitem__(self, idx):
        return torch.tensor(self.signals[idx], dtype=torch.float32), torch.tensor(self.labels[idx], dtype=torch.long)

# 1D 残差块实现
class ResidualBlock1D(nn.Module):
    def __init__(self, in_channels, out_channels, stride=1, downsample=None):
        super(ResidualBlock1D, self).__init__()
        self.conv1 = nn.Conv1d(in_channels, out_channels, kernel_size=3, stride=stride, padding=1, bias=False)
        self.bn1 = nn.BatchNorm1d(out_channels)
        self.relu = nn.ReLU(inplace=True)
        self.conv2 = nn.Conv1d(out_channels, out_channels, kernel_size=3, stride=1, padding=1, bias=False)
        self.bn2 = nn.BatchNorm1d(out_channels)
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
class ResNet1D(nn.Module):
    def __init__(self, num_classes=4):
        super(ResNet1D, self).__init__()
        self.in_channels = 32
        
        # 输入投影层
        self.conv = nn.Conv1d(1, 32, kernel_size=7, stride=2, padding=3, bias=False)
        self.bn = nn.BatchNorm1d(32)
        self.relu = nn.ReLU(inplace=True)
        self.maxpool = nn.MaxPool1d(kernel_size=3, stride=2, padding=1)
        
        # 残差块组
        self.layer1 = self._make_layer(32, 2, stride=1)
        self.layer2 = self._make_layer(64, 2, stride=2)
        self.layer3 = self._make_layer(128, 2, stride=2)
        
        # 全局池化与分类器
        self.avgpool = nn.AdaptiveAvgPool1d(1)
        self.fc = nn.Sequential(
            nn.Flatten(),
            nn.Linear(128, 64),
            nn.ReLU(inplace=True),
            nn.Dropout(0.3),
            nn.Linear(64, num_classes)
        )
        
    def _make_layer(self, out_channels, blocks, stride=1):
        downsample = None
        if stride != 1 or self.in_channels != out_channels:
            downsample = nn.Sequential(
                nn.Conv1d(self.in_channels, out_channels, kernel_size=1, stride=stride, bias=False),
                nn.BatchNorm1d(out_channels)
            )
            
        layers = []
        layers.append(ResidualBlock1D(self.in_channels, out_channels, stride, downsample))
        self.in_channels = out_channels
        for _ in range(1, blocks):
            layers.append(ResidualBlock1D(self.in_channels, out_channels))
            
        return nn.Sequential(*layers)
        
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

def calculate_class_weights(labels):
    unique_classes, class_counts = np.unique(labels, return_counts=True)
    num_classes = len(unique_classes)
    total_samples = len(labels)
    # 权重计算公式：w = N / (C * Nc)
    weights = total_samples / (num_classes * class_counts)
    return weights

def train():
    set_seed(42)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Using device: {device}")
    
    # 1. 准备数据集和数据加载器
    train_dataset = ECGDataset("data/TrainSet.csv")
    test_dataset = ECGDataset("data/TestSet.csv")
    
    # 计算类别权重
    train_weights = calculate_class_weights(train_dataset.labels)
    class_weights = torch.tensor(train_weights, dtype=torch.float32).to(device)
    print(f"Calculated class weights: {train_weights}")
    
    train_loader = DataLoader(train_dataset, batch_size=128, shuffle=True, num_workers=0)
    test_loader = DataLoader(test_dataset, batch_size=128, shuffle=False, num_workers=0)
    
    # 2. 实例化模型、损失函数、优化器和学习率调整策略
    model = ResNet1D(num_classes=4).to(device)
    criterion = nn.CrossEntropyLoss(weight=class_weights)
    optimizer = optim.AdamW(model.parameters(), lr=1e-3, weight_decay=1e-4)
    scheduler = optim.lr_scheduler.ReduceLROnPlateau(optimizer, mode='min', factor=0.5, patience=3)
    
    # 3. 训练与验证循环
    epochs = 40
    best_val_loss = float('inf')
    epochs_no_improve = 0
    patience = 8  # 早停轮数
    
    # 记录历史指标用于绘图
    history = {
        'train_loss': [], 'val_loss': [],
        'train_acc': [], 'val_acc': []
    }
    
    os.makedirs("models", exist_ok=True)
    
    print("Starting training...")
    for epoch in range(epochs):
        model.train()
        running_loss = 0.0
        correct_train = 0
        total_train = 0
        
        for signals, labels in train_loader:
            signals, labels = signals.to(device), labels.to(device)
            
            optimizer.zero_grad()
            outputs = model(signals)
            loss = criterion(outputs, labels)
            loss.backward()
            optimizer.step()
            
            running_loss += loss.item() * signals.size(0)
            _, predicted = torch.max(outputs.data, 1)
            total_train += labels.size(0)
            correct_train += (predicted == labels).sum().item()
            
        epoch_train_loss = running_loss / total_train
        epoch_train_acc = correct_train / total_train
        
        # 验证阶段
        model.eval()
        running_val_loss = 0.0
        correct_val = 0
        total_val = 0
        
        with torch.no_grad():
            for signals, labels in test_loader:
                signals, labels = signals.to(device), labels.to(device)
                outputs = model(signals)
                loss = criterion(outputs, labels)
                
                running_val_loss += loss.item() * signals.size(0)
                _, predicted = torch.max(outputs.data, 1)
                total_val += labels.size(0)
                correct_val += (predicted == labels).sum().item()
                
        epoch_val_loss = running_val_loss / total_val
        epoch_val_acc = correct_val / total_val
        
        history['train_loss'].append(epoch_train_loss)
        history['val_loss'].append(epoch_val_loss)
        history['train_acc'].append(epoch_train_acc)
        history['val_acc'].append(epoch_val_acc)
        
        print(f"Epoch [{epoch+1}/{epochs}] - "
              f"Train Loss: {epoch_train_loss:.4f}, Train Acc: {epoch_train_acc*100:.2f}% | "
              f"Val Loss: {epoch_val_loss:.4f}, Val Acc: {epoch_val_acc*100:.2f}%")
        
        # 学习率调整
        scheduler.step(epoch_val_loss)
        
        # 早停与最佳模型权重保存
        if epoch_val_loss < best_val_loss:
            best_val_loss = epoch_val_loss
            torch.save(model.state_dict(), "models/best_model.pth")
            print(f" => Saved new best model at epoch {epoch+1} with Val Loss: {best_val_loss:.4f}")
            epochs_no_improve = 0
        else:
            epochs_no_improve += 1
            if epochs_no_improve >= patience:
                print(f"Early stopping triggered after {epoch+1} epochs! Best Val Loss was: {best_val_loss:.4f}")
                break
                
    # 将训练历史指标保存，供后续分析绘图使用
    history_df = pd.DataFrame(history)
    history_df.to_csv("analysis_data/training_history.csv", index=False)
    print("Training history saved to analysis_data/training_history.csv")

if __name__ == "__main__":
    train()
