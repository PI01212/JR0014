from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

# Create your models here.

class UserProfile(models.Model):
    """用户扩展信息模型"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    nickname = models.CharField(max_length=50, blank=True, null=True)
    age = models.IntegerField(blank=True, null=True)
    phone = models.CharField(max_length=20, blank=True, null=True)
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return self.user.username


class HealthRecord(models.Model):
    """用户健康档案模型"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='health_record')
    name = models.CharField(max_length=50, blank=True, null=True)
    gender = models.CharField(max_length=10, blank=True, null=True)  # 男/女
    height = models.FloatField(blank=True, null=True)  # cm
    weight = models.FloatField(blank=True, null=True)  # kg
    diabetes_type = models.CharField(max_length=10, blank=True, null=True)  # 1型/2型
    diagnosis_date = models.DateField(blank=True, null=True)
    fasting_blood_sugar_range = models.CharField(max_length=50, blank=True, null=True)
    postprandial_blood_sugar_range = models.CharField(max_length=50, blank=True, null=True)
    complications = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.user.username}的健康档案"


class BloodSugarRecord(models.Model):
    """血糖记录模型"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='blood_sugar_records')
    blood_sugar = models.FloatField()  # mmol/L
    insulin_dose = models.FloatField(blank=True, null=True)  # 胰岛素剂量
    record_time = models.DateTimeField(default=timezone.now)
    type = models.CharField(max_length=10, default='饭前')  # 饭前/饭后
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.user.username} - {self.record_time.strftime('%Y-%m-%d %H:%M')}"


class Task(models.Model):
    """近期任务模型"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='tasks')
    title = models.CharField(max_length=100)
    task_date = models.DateField()
    completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.title} - {self.task_date.strftime('%Y-%m-%d')}"


class FoodRecognitionRecord(models.Model):
    """食物识别记录模型"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='food_records')
    food_name = models.CharField(max_length=100)
    sugar_content_min = models.FloatField()
    sugar_content_max = models.FloatField()
    recommendation_score = models.IntegerField()
    recommendation_reason = models.TextField()
    image_path = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.food_name} - {self.created_at.strftime('%Y-%m-%d %H:%M')}"
