from django.urls import path
from .views import RegisterView, LoginView, UserInfoView, AvatarUploadView, FoodImageUploadView, FoodRecognitionView, FoodRecognitionHistoryView, BloodSugarRecordView, HealthRecordView, TaskView, PasswordUpdateView

urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('login/', LoginView.as_view(), name='login'),
    path('user/info/', UserInfoView.as_view(), name='user-info'),
    path('user/password/', PasswordUpdateView.as_view(), name='password-update'),
    path('upload/avatar/', AvatarUploadView.as_view(), name='avatar-upload'),
    path('upload/food-image/', FoodImageUploadView.as_view(), name='food-image-upload'),
    path('food/recognize/', FoodRecognitionView.as_view(), name='food-recognition'),
    path('food/history/', FoodRecognitionHistoryView.as_view(), name='food-history'),
    path('blood-sugar/', BloodSugarRecordView.as_view(), name='blood-sugar-record'),
    path('health-record/', HealthRecordView.as_view(), name='health-record'),
    path('tasks/', TaskView.as_view(), name='tasks'),
]
