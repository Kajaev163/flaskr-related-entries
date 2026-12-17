import os
import tempfile
import unittest
from flaskr import flaskr
from flaskr.related import extract_keywords, find_related_entries


class RelatedModuleTestCase(unittest.TestCase):
    def setUp(self):
        self.db_fd, flaskr.app.config['DATABASE'] = tempfile.mkstemp()
        flaskr.app.testing = True
        self.client = flaskr.app.test_client()
        with flaskr.app.app_context():
            flaskr.init_db()

    def tearDown(self):
        os.close(self.db_fd)
        os.unlink(flaskr.app.config['DATABASE'])

    def test_extract_keywords_filtering(self):
        """Проверка очистки знаков препинания, регистра и фильтрации слов короче 4 символов."""
        title = "Код, API и Web: разработка на Python для всех!"
        keywords = extract_keywords(title)
        self.assertEqual(keywords, {'разработка', 'python', 'всех'})

    def test_find_related_limit_and_sorting(self):
        """Проверка исключения текущей статьи, лимита в 3 записи и сортировки по дате при равных баллах."""
        entries = [
            {'id': 1, 'title': 'Изучаем язык Python и базы данных', 'text': 't1', 'created_at': '2026-12-01 10:00:00'},
            {'id': 2, 'title': 'Python для начинающих', 'text': 't2', 'created_at': '2026-12-02 10:00:00'},
            {'id': 3, 'title': 'Базы данных и язык SQL', 'text': 't3', 'created_at': '2026-12-05 10:00:00'},
            {'id': 4, 'title': 'Проектирование баз данных', 'text': 't4', 'created_at': '2026-12-04 10:00:00'},
            {'id': 5, 'title': 'Язык Python: продвинутый курс', 'text': 't5', 'created_at': '2026-12-06 10:00:00'},
        ]
        related = find_related_entries(entries[0], entries)

        self.assertEqual(len(related), 3)
        self.assertEqual(related[0]['id'], 3)
        self.assertEqual(related[1]['id'], 5)
        self.assertEqual(related[2]['id'], 4)

    def test_web_page_related_block_visibility(self):
        """Проверка отображения и скрытия блока 'Похожие материалы' на странице статьи."""
        with flaskr.app.app_context():
            db = flaskr.get_db()
            db.execute(
                'INSERT INTO entries (title, text, created_at) VALUES (?, ?, ?)',
                ['Разработка веб-приложений на Flask', 'Текст 1', '2026-12-10 10:00:00']
            )
            db.execute(
                'INSERT INTO entries (title, text, created_at) VALUES (?, ?, ?)',
                ['Основы разработки и тестирования', 'Текст 2', '2026-12-11 10:00:00']
            )
            db.execute(
                'INSERT INTO entries (title, text, created_at) VALUES (?, ?, ?)',
                ['Рецепт яблочного пирога', 'Текст 3', '2026-12-12 10:00:00']
            )
            db.execute(
                'INSERT INTO entries (title, text, created_at) VALUES (?, ?, ?)',
                ['Быстрая разработка на Python', 'Текст 4', '2026-12-13 10:00:00']
            )
            db.commit()

        # Статья 1: должна найти статью 4 и показать блок
        resp_with_related = self.client.get('/entry/1')
        html_with = resp_with_related.data.decode('utf-8')
        self.assertEqual(resp_with_related.status_code, 200)
        self.assertIn('Похожие материалы', html_with)
        self.assertIn('Быстрая разработка на Python', html_with)

        # Статья 3 (пирог): совпадений нет, блок должен быть скрыт
        resp_no_related = self.client.get('/entry/3')
        html_without = resp_no_related.data.decode('utf-8')
        self.assertEqual(resp_no_related.status_code, 200)
        self.assertNotIn('Похожие материалы', html_without)

    def test_nonexistent_entry_returns_404(self):
        """Проверка обработки запроса несуществующей статьи."""
        resp = self.client.get('/entry/999')
        self.assertEqual(resp.status_code, 404)


if __name__ == '__main__':
    unittest.main()
