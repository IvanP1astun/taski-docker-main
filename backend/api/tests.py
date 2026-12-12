# backend/api/tests.py
from http import HTTPStatus

from api import models
from django.test import Client, TestCase


class TaskiAPITestCase(TestCase):
    def setUp(self):
        self.guest_client = Client()

    def test_list_exists(self):
        """Проверка доступности списка задач."""
        response = self.guest_client.get('/api/tasks/')
        self.assertEqual(response.status_code, HTTPStatus.OK)

    def test_task_creation(self):
        """Проверка создания задачи."""
        data = {'title': 'Test', 'description': 'Test'}
        response = self.guest_client.post('/api/tasks/', data=data)
        self.assertEqual(response.status_code, HTTPStatus.CREATED)
        self.assertTrue(models.Task.objects.filter(title='Test').exists())

    def test_task_str(self):
        """Строковое представление задачи — её заголовок."""
        task = models.Task.objects.create(title='Title', description='d')
        self.assertEqual(str(task), 'Title')

    def test_task_update(self):
        """Проверка частичного обновления задачи."""
        task = models.Task.objects.create(title='Old', description='d')
        response = self.guest_client.patch(
            f'/api/tasks/{task.id}/',
            data={'completed': True},
            content_type='application/json',
        )
        self.assertEqual(response.status_code, HTTPStatus.OK)
        task.refresh_from_db()
        self.assertTrue(task.completed)

    def test_task_delete_returns_deleted_task(self):
        """Удаление возвращает 200 и данные удалённой задачи."""
        task = models.Task.objects.create(title='Del', description='d')
        response = self.guest_client.delete(f'/api/tasks/{task.id}/')
        self.assertEqual(response.status_code, HTTPStatus.OK)
        self.assertEqual(response.json()['title'], 'Del')
        self.assertFalse(models.Task.objects.filter(id=task.id).exists())

    def test_task_creation_requires_title(self):
        """Без заголовка задача не создаётся."""
        response = self.guest_client.post(
            '/api/tasks/', data={'description': 'x'}
        )
        self.assertEqual(response.status_code, HTTPStatus.BAD_REQUEST)
