from django.urls import path
from . import views

urlpatterns = [
    path('', views.exam_list, name='exam_list'),
    path('create/', views.exam_create, name='exam_create'),
    path('<int:pk>/', views.exam_detail, name='exam_detail'),
    path('<int:exam_pk>/question/add/', views.question_create, name='question_create'),
    path('<int:pk>/take/', views.take_exam, name='take_exam'),
    path('result/<int:pk>/', views.exam_result, name='exam_result'),
]
