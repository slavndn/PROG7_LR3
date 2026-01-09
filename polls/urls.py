# Часть 1: Создание URL-конфигурации для приложения polls
# Это позволяет организовать URL-маршруты на уровне приложения

from django.urls import path

from . import views

# Часть 1: Определяем пространство имен для URL
# Это позволяет использовать polls:index вместо просто index
app_name = 'polls'

urlpatterns = [
    # Часть 1: Простые функции-представления
    # path('', views.index, name='index'),
    # path('<int:question_id>/', views.detail, name='detail'),
    # path('<int:question_id>/results/', views.results, name='results'),
    # path('<int:question_id>/vote/', views.vote, name='vote'),
    
    # Часть 4: Обобщенные представления (класс-представления)
    # Используем as_view() для преобразования класса в функцию
    path('', views.IndexView.as_view(), name='index'),
    path('<int:pk>/', views.DetailView.as_view(), name='detail'),
    path('<int:pk>/results/', views.ResultsView.as_view(), name='results'),
    path('<int:question_id>/vote/', views.vote, name='vote'),
]

