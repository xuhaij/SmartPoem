"""
训练风格分析模型
"""
import torch
import torch.nn as nn
from torch.utils.data import DataLoader
from transformers import AdamW
import numpy as np
from sklearn.metrics import classification_report, confusion_matrix
import matplotlib.pyplot as plt
import seaborn as sns

from data_preparation import PoetryDataset, load_poems_from_json
from style_analysis_model import PoetryStyleAnalyzer

class StyleTrainer:
    def __init__(self, model, device='cuda' if torch.cuda.is_available() else 'cpu'):
        self.model = model.to(device)
        self.device = device
        self.criterion = nn.CrossEntropyLoss()
        
    def train_epoch(self, dataloader, optimizer):
        self.model.train()
        total_loss = 0
        correct = 0
        total = 0
        
        for batch in dataloader:
            input_ids = batch['input_ids'].to(self.device)
            attention_mask = batch['attention_mask'].to(self.device)
            labels = batch['style_label'].to(self.device)
            
            optimizer.zero_grad()
            
            outputs = self.model(input_ids, attention_mask)
            loss = self.criterion(outputs['style_logits'], labels)
            
            loss.backward()
            optimizer.step()
            
            total_loss += loss.item()
            
            # 计算准确率
            _, predicted = torch.max(outputs['style_logits'], 1)
            total += labels.size(0)
            correct += (predicted == labels).sum().item()
            
        return total_loss / len(dataloader), correct / total
    
    def evaluate(self, dataloader):
        self.model.eval()
        total_loss = 0
        all_preds = []
        all_labels = []
        
        with torch.no_grad():
            for batch in dataloader:
                input_ids = batch['input_ids'].to(self.device)
                attention_mask = batch['attention_mask'].to(self.device)
                labels = batch['style_label'].to(self.device)
                
                outputs = self.model(input_ids, attention_mask)
                loss = self.criterion(outputs['style_logits'], labels)
                
                total_loss += loss.item()
                
                _, predicted = torch.max(outputs['style_logits'], 1)
                all_preds.extend(predicted.cpu().numpy())
                all_labels.extend(labels.cpu().numpy())
        
        return total_loss / len(dataloader), all_preds, all_labels

def train_model():
    """训练主函数"""
    # 加载数据
    poems = load_poems_from_json('poems_dataset.json')  # 你需要准备这个文件
    
    # 创建数据集
    dataset = PoetryDataset(poems)
    train_size = int(0.8 * len(dataset))
    val_size = len(dataset) - train_size
    train_dataset, val_dataset = torch.utils.data.random_split(dataset, [train_size, val_size])
    
    train_loader = DataLoader(train_dataset, batch_size=16, shuffle=True)
    val_loader = DataLoader(val_dataset, batch_size=16)
    
    # 创建模型
    model = PoetryStyleAnalyzer(num_styles=len(dataset.style_to_id))
    trainer = StyleTrainer(model)
    
    # 优化器
    optimizer = AdamW(model.parameters(), lr=2e-5)
    
    # 训练
    epochs = 10
    for epoch in range(epochs):
        train_loss, train_acc = trainer.train_epoch(train_loader, optimizer)
        val_loss, val_preds, val_labels = trainer.evaluate(val_loader)
        
        print(f"Epoch {epoch+1}/{epochs}")
        print(f"Train Loss: {train_loss:.4f}, Train Acc: {train_acc:.4f}")
        print(f"Val Loss: {val_loss:.4f}")
        
    # 保存模型
    torch.save(model.state_dict(), 'poetry_style_model.pth')
    
    # 生成分类报告
    target_names = list(dataset.style_to_id.keys())
    print("\nClassification Report:")
    print(classification_report(val_labels, val_preds, target_names=target_names))
    
    return model, val_labels, val_preds

if __name__ == '__main__':
    model, y_true, y_pred = train_model()