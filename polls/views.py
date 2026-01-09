# Часть 1: Создание простых представлений для отображения страниц
# Каждая функция представления принимает request и возвращает HttpResponse

from django.http import HttpResponse
from django.shortcuts import render, get_object_or_404
from django.http import HttpResponseRedirect
from django.urls import reverse
from django.views import generic
from django.utils import timezone

from .models import Question, Choice


# Часть 1: Простая функция представления для главной страницы
def index(request):
    """
    Отображает список последних 5 вопросов.
    Это простая функция-представление, которая возвращает HttpResponse.
    """
    latest_question_list = Question.objects.order_by('-pub_date')[:5]
    # Часть 3: Используем шаблон вместо прямого HTML
    context = {
        'latest_question_list': latest_question_list,
    }
    return render(request, 'polls/index.html', context)


# Часть 1: Представление для отображения деталей вопроса
def detail(request, question_id):
    """
    Отображает детали конкретного вопроса и варианты ответов.
    Используем get_object_or_404 для обработки несуществующих вопросов.
    """
    question = get_object_or_404(Question, pk=question_id)
    return render(request, 'polls/detail.html', {'question': question})


# Часть 1: Представление для отображения результатов голосования
def results(request, question_id):
    """
    Отображает результаты голосования для конкретного вопроса.
    """
    question = get_object_or_404(Question, pk=question_id)
    return render(request, 'polls/results.html', {'question': question})


# Часть 4: Представление для обработки голосования
def vote(request, question_id):
    """
    Обрабатывает POST-запрос при голосовании.
    После успешного голосования перенаправляет на страницу результатов.
    """
    question = get_object_or_404(Question, pk=question_id)
    try:
        # Получаем выбранный вариант ответа из POST-запроса
        selected_choice = question.choice_set.get(pk=request.POST['choice'])
    except (KeyError, Choice.DoesNotExist):
        # Если выбор не был сделан или не существует, показываем форму снова с ошибкой
        return render(request, 'polls/detail.html', {
            'question': question,
            'error_message': "Вы не выбрали вариант ответа.",
        })
    else:
        # Увеличиваем счетчик голосов
        selected_choice.votes += 1
        selected_choice.save()
        # Перенаправляем на страницу результатов, чтобы избежать повторной отправки формы
        return HttpResponseRedirect(reverse('polls:results', args=(question.id,)))


# Часть 4: Обобщенные представления (класс-представления)
# Эти классы упрощают код и следуют принципу DRY (Don't Repeat Yourself)

class IndexView(generic.ListView):
    """
    Обобщенное ListView для отображения списка вопросов.
    Автоматически использует шаблон polls/question_list.html
    """
    template_name = 'polls/index.html'
    context_object_name = 'latest_question_list'

    def get_queryset(self):
        """
        Возвращает последние 5 опубликованных вопросов
        (не включая те, что опубликованы в будущем).
        """
        return Question.objects.filter(
            pub_date__lte=timezone.now()
        ).order_by('-pub_date')[:5]


class DetailView(generic.DetailView):
    """
    Обобщенное DetailView для отображения деталей вопроса.
    Автоматически использует шаблон polls/question_detail.html
    """
    model = Question
    template_name = 'polls/detail.html'

    def get_queryset(self):
        """
        Исключает вопросы, которые еще не опубликованы.
        """
        return Question.objects.filter(pub_date__lte=timezone.now())


class ResultsView(generic.DetailView):
    """
    Обобщенное DetailView для отображения результатов голосования.
    """
    model = Question
    template_name = 'polls/results.html'
