# Часть 2: Создание моделей данных
# Модели определяют структуру данных в базе данных

from django.db import models
from django.utils import timezone
import datetime


class Question(models.Model):
    """
    Модель вопроса для опроса.
    Содержит текст вопроса и дату публикации.
    """
    question_text = models.CharField(max_length=200)  # Текст вопроса (максимум 200 символов)
    pub_date = models.DateTimeField('date published')  # Дата публикации
    
    def __str__(self):
        """
        Строковое представление объекта.
        Полезно для отображения в админ-панели и shell.
        """
        return self.question_text
    
    def was_published_recently(self):
        """
        Проверяет, был ли вопрос опубликован в последний день.
        Используется в админ-панели и шаблонах.
        """
        now = timezone.now()
        return now - datetime.timedelta(days=1) <= self.pub_date <= now
    
    # Часть 7: Улучшаем отображение в админ-панели
    was_published_recently.admin_order_field = 'pub_date'
    was_published_recently.boolean = True
    was_published_recently.short_description = 'Опубликовано недавно?'


class Choice(models.Model):
    """
    Модель варианта ответа для вопроса.
    Связана с Question через ForeignKey (многие к одному).
    """
    question = models.ForeignKey(Question, on_delete=models.CASCADE)  # Связь с вопросом
    choice_text = models.CharField(max_length=200)  # Текст варианта ответа
    votes = models.IntegerField(default=0)  # Количество голосов (по умолчанию 0)
    
    def __str__(self):
        """
        Строковое представление объекта.
        """
        return self.choice_text
