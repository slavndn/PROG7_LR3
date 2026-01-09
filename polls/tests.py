# Часть 5: Написание тестов для приложения
# Тесты помогают убедиться, что код работает правильно и предотвращают регрессии

from django.test import TestCase
from django.utils import timezone
from django.urls import reverse
import datetime

from .models import Question, Choice


class QuestionModelTests(TestCase):
    """
    Тесты для модели Question.
    Проверяем корректность работы методов модели.
    """
    
    def test_was_published_recently_with_future_question(self):
        """
        was_published_recently() возвращает False для вопросов,
        дата публикации которых в будущем.
        """
        time = timezone.now() + datetime.timedelta(days=30)
        future_question = Question(pub_date=time)
        self.assertIs(future_question.was_published_recently(), False)
    
    def test_was_published_recently_with_old_question(self):
        """
        was_published_recently() возвращает False для вопросов,
        дата публикации которых старше 1 дня.
        """
        time = timezone.now() - datetime.timedelta(days=1, seconds=1)
        old_question = Question(pub_date=time)
        self.assertIs(old_question.was_published_recently(), False)
    
    def test_was_published_recently_with_recent_question(self):
        """
        was_published_recently() возвращает True для вопросов,
        дата публикации которых в пределах последних 24 часов.
        """
        time = timezone.now() - datetime.timedelta(hours=23, minutes=59, seconds=59)
        recent_question = Question(pub_date=time)
        self.assertIs(recent_question.was_published_recently(), True)


def create_question(question_text, days):
    """
    Вспомогательная функция для создания вопроса с заданным текстом
    и смещением даты публикации (отрицательное для прошлого, положительное для будущего).
    """
    time = timezone.now() + datetime.timedelta(days=days)
    return Question.objects.create(question_text=question_text, pub_date=time)


class QuestionIndexViewTests(TestCase):
    """
    Тесты для представления списка вопросов (IndexView).
    """
    
    def test_no_questions(self):
        """
        Если вопросов нет, отображается соответствующее сообщение.
        """
        response = self.client.get(reverse('polls:index'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Нет доступных опросов.")
        self.assertQuerySetEqual(response.context['latest_question_list'], [])
    
    def test_past_question(self):
        """
        Вопросы с датой публикации в прошлом отображаются на странице индекса.
        """
        question = create_question(question_text="Прошлый вопрос.", days=-30)
        response = self.client.get(reverse('polls:index'))
        self.assertQuerySetEqual(
            response.context['latest_question_list'],
            [question],
        )
    
    def test_future_question(self):
        """
        Вопросы с датой публикации в будущем не отображаются на странице индекса.
        """
        create_question(question_text="Будущий вопрос.", days=30)
        response = self.client.get(reverse('polls:index'))
        self.assertContains(response, "Нет доступных опросов.")
        self.assertQuerySetEqual(response.context['latest_question_list'], [])
    
    def test_future_question_and_past_question(self):
        """
        Даже если существуют и прошлые, и будущие вопросы, отображаются только прошлые.
        """
        question = create_question(question_text="Прошлый вопрос.", days=-30)
        create_question(question_text="Будущий вопрос.", days=30)
        response = self.client.get(reverse('polls:index'))
        self.assertQuerySetEqual(
            response.context['latest_question_list'],
            [question],
        )
    
    def test_two_past_questions(self):
        """
        На странице индекса может отображаться несколько вопросов.
        """
        question1 = create_question(question_text="Прошлый вопрос 1.", days=-30)
        question2 = create_question(question_text="Прошлый вопрос 2.", days=-5)
        response = self.client.get(reverse('polls:index'))
        self.assertQuerySetEqual(
            response.context['latest_question_list'],
            [question2, question1],
        )


class QuestionDetailViewTests(TestCase):
    """
    Тесты для представления деталей вопроса (DetailView).
    """
    
    def test_future_question(self):
        """
        DetailView вопроса с датой публикации в будущем возвращает 404.
        """
        future_question = create_question(question_text='Будущий вопрос.', days=5)
        url = reverse('polls:detail', args=(future_question.id,))
        response = self.client.get(url)
        self.assertEqual(response.status_code, 404)
    
    def test_past_question(self):
        """
        DetailView вопроса с датой публикации в прошлом отображает текст вопроса.
        """
        past_question = create_question(question_text='Прошлый вопрос.', days=-5)
        url = reverse('polls:detail', args=(past_question.id,))
        response = self.client.get(url)
        self.assertContains(response, past_question.question_text)


class VoteViewTests(TestCase):
    """
    Тесты для представления голосования (vote).
    """
    
    def test_vote_without_choice(self):
        """
        Голосование без выбора варианта возвращает форму с ошибкой.
        """
        question = create_question(question_text='Тестовый вопрос.', days=-1)
        url = reverse('polls:vote', args=(question.id,))
        response = self.client.post(url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Вы не выбрали вариант ответа.")
    
    def test_vote_with_choice(self):
        """
        Голосование с выбором варианта увеличивает счетчик и перенаправляет на результаты.
        """
        question = create_question(question_text='Тестовый вопрос.', days=-1)
        choice = Choice.objects.create(question=question, choice_text='Вариант 1', votes=0)
        url = reverse('polls:vote', args=(question.id,))
        response = self.client.post(url, {'choice': choice.id})
        self.assertEqual(response.status_code, 302)  # Редирект
        choice.refresh_from_db()
        self.assertEqual(choice.votes, 1)
