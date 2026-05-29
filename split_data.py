import pandas as pd
import os
from sklearn.model_selection import train_test_split

def main():
    # 1. 确保输出目录存在
    out_dir = r"C:\Users\Ryan\Desktop\机器学习作业\data"
    os.makedirs(out_dir, exist_ok=True)
    
    # 2. 读取原始数据
    data_path = r"C:\Users\Ryan\Desktop\机器学习作业\train.csv"
    print(f"Loading data from {data_path}...")
    df = pd.read_csv(data_path)
    
    # 3. 按照 8:2 划分数据集，random_state=42，并使用 stratify 保证类别比例不变
    print("Splitting dataset into 80% Train and 20% Test (with stratification)...")
    train_df, test_df = train_test_split(
        df, 
        test_size=0.2, 
        random_state=42, 
        stratify=df['label']
    )
    
    # 4. 保存文件
    train_out_path = os.path.join(out_dir, "TrainSet.csv")
    test_out_path = os.path.join(out_dir, "TestSet.csv")
    
    print(f"Saving TrainSet to {train_out_path} (Shape: {train_df.shape})")
    train_df.to_csv(train_out_path, index=False)
    
    print(f"Saving TestSet to {test_out_path} (Shape: {test_df.shape})")
    test_df.to_csv(test_out_path, index=False)
    
    # 打印简要的数据分布校验
    print("\n--- Split Verification ---")
    print(f"TrainSet label distribution:\n{train_df['label'].value_counts(normalize=True)}")
    print(f"TestSet label distribution:\n{test_df['label'].value_counts(normalize=True)}")
    print("Done!")

if __name__ == "__main__":
    main()
