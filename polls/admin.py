# Часть 2: Настройка административного интерфейса Django
# Админ-панель позволяет управлять данными через веб-интерфейс

from django.contrib import admin

from .models import Question, Choice


# Часть 2: Базовая регистрация модели Question
# admin.site.register(Question)

# Часть 7: Кастомизация админ-панели
# Создаем класс для настройки отображения Choice внутри Question
class ChoiceInline(admin.TabularInline):
    """
    Inline-редактор для вариантов ответов.
    Позволяет редактировать варианты ответов прямо на странице вопроса.
    """
    model = Choice
    extra = 3  # Количество пустых форм для новых вариантов ответа


class QuestionAdmin(admin.ModelAdmin):
    """
    Кастомизированная админ-панель для модели Question.
    Позволяет настроить отображение и редактирование вопросов.
    """
    # Часть 7: Настройка полей для отображения в списке
    fieldsets = [
        (None, {'fields': ['question_text']}),
        ('Информация о дате', {
            'fields': ['pub_date'],
            'classes': ['collapse']  # Сворачиваемый раздел
        }),
    ]
    
    # Часть 7: Добавляем inline-редактор для вариантов ответов
    inlines = [ChoiceInline]
    
    # Часть 7: Настройка отображения списка вопросов
    list_display = ('question_text', 'pub_date', 'was_published_recently')
    
    # Часть 7: Добавляем фильтры для списка
    list_filter = ['pub_date']
    
    # Часть 7: Добавляем поле поиска
    search_fields = ['question_text']


# Регистрируем модели с кастомизированными настройками
admin.site.register(Question, QuestionAdmin)
# Choice не регистрируем отдельно, так как редактируется через inline в Question
