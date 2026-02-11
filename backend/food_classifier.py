import os
import torch
import torch.nn as nn
from torchvision import transforms, models
from PIL import Image
import torch.nn.functional as F


# ==========================================
# 1. 模型结构定义 (需与训练时保持一致)
# ==========================================
class MobileNetV3Optimized(nn.Module):
    def __init__(self, num_classes=175):
        super(MobileNetV3Optimized, self).__init__()
        self.backbone = models.mobilenet_v3_large(weights=None)
        in_features = self.backbone.classifier[3].in_features
        self.backbone.classifier[3] = nn.Sequential(
            nn.Linear(in_features, 1024),
            nn.Hardswish(inplace=True),
            nn.Dropout(p=0.3, inplace=True),
            nn.Linear(1024, num_classes)
        )

    def forward(self, x):
        return self.backbone(x)


# ==========================================
# 2. 封装推理类
# ==========================================
class FoodClassifier:
    def __init__(self, model_path, labels_path, num_classes=175):
        """
        初始化分类器
        :param model_path: .pth 模型文件路径
        :param labels_path: labels.txt 标签文件路径
        :param num_classes: 类别总数，默认为 175
        """
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

        # 加载标签映射
        self.labels = self._load_labels(labels_path)

        # 初始化模型并加载权重
        self.model = MobileNetV3Optimized(num_classes=num_classes)
        state_dict = torch.load(model_path, map_location=self.device, weights_only=True)
        self.model.load_state_dict(state_dict)
        self.model.to(self.device)
        self.model.eval()

        # 定义预处理
        self.transform = transforms.Compose([
            transforms.Resize(256),
            transforms.CenterCrop(224),
            transforms.ToTensor(),
            transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
        ])

    def _load_labels(self, path):
        if not os.path.exists(path):
            return [str(i) for i in range(175)]
        with open(path, 'r', encoding='utf-8') as f:
            return [line.strip() for line in f.readlines()]

    def predict(self, image_path):
        """
        输入图片路径，输出 [分类名称, 置信度]
        :param image_path: 图片的磁盘路径
        :return: list -> [class_name, confidence]
        """
        try:
            # 读取并预处理图片
            img = Image.open(image_path).convert('RGB')
            img_tensor = self.transform(img).unsqueeze(0).to(self.device)

            # 推理
            with torch.no_grad():
                outputs = self.model(img_tensor)
                probabilities = F.softmax(outputs, dim=1)
                conf, pred = torch.max(probabilities, 1)

            # 格式化输出
            class_idx = pred.item()
            class_name = self.labels[class_idx] if class_idx < len(self.labels) else f"ID_{class_idx}"
            confidence = round(float(conf.item()), 2)  # 保留两位小数

            return [class_name, confidence]

        except Exception as e:
            return [f"Error: {str(e)}", 0.0]


# ==========================================
# 使用示例
# ==========================================
if __name__ == "__main__":
    # 初始化（建议在程序启动时只初始化一次）
    classifier = FoodClassifier(
        model_path='chinese_food_best_model.pth',
        labels_path='labels.txt'
    )

    # 调用推理
    result = classifier.predict('白切鸡.png')
    print(result)  # 输出示例: ['宫保鸡丁', 0.98]
