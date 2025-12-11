#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Comprehensive tests for interest.py utility functions.
Tests cover: _strip_photo_prefix, _pick_model_heuristic, format_author_info
"""

import pytest
from unittest.mock import Mock
from interest import _strip_photo_prefix, _pick_model_heuristic, format_author_info


class TestStripPhotoPrefix:
    """Tests for _strip_photo_prefix function"""

    def test_strip_basic_photo_prefix(self):
        """Should remove standard photo prefix"""
        text = "📷 Фото. Подпись: Красивый закат"
        result = _strip_photo_prefix(text)
        assert result == "Красивый закат"

    def test_strip_photo_prefix_with_whitespace(self):
        """Should handle extra whitespace in prefix"""
        text = "📷  Фото.  Подпись:  Тестовый текст"
        result = _strip_photo_prefix(text)
        assert result == "Тестовый текст"

    def test_strip_photo_prefix_case_insensitive(self):
        """Should work case-insensitively"""
        text = "📷 ФОТО. ПОДПИСЬ: Текст в разных регистрах"
        result = _strip_photo_prefix(text)
        assert result == "Текст в разных регистрах"

    def test_no_photo_prefix(self):
        """Should return text unchanged when no prefix present"""
        text = "Обычное сообщение без префикса"
        result = _strip_photo_prefix(text)
        assert result == "Обычное сообщение без префикса"

    def test_empty_string(self):
        """Should handle empty string"""
        result = _strip_photo_prefix("")
        assert result == ""

    def test_none_input(self):
        """Should handle None input"""
        result = _strip_photo_prefix(None)
        assert result == ""

    def test_partial_prefix(self):
        """Should not strip partial prefix"""
        text = "Фото. Подпись: без эмодзи"
        # Without the emoji, it shouldn't match the pattern
        result = _strip_photo_prefix(text)
        # Since the regex specifically looks for "📷\s*Фото\.\s*Подпись:\s*"
        # this should remain unchanged
        assert "Фото" in result

    def test_multiline_text_with_prefix(self):
        """Should strip prefix from multiline text"""
        text = "📷 Фото. Подпись: Первая строка\nВторая строка"
        result = _strip_photo_prefix(text)
        assert result == "Первая строка\nВторая строка"


class TestPickModelHeuristic:
    """Tests for _pick_model_heuristic function"""

    # --- Test cases for FUN model ---

    def test_empty_text_returns_fun(self):
        """Empty text should return FUN model"""
        assert _pick_model_heuristic("") == "FUN"
        assert _pick_model_heuristic(None) == "FUN"

    def test_short_text_returns_fun(self):
        """Short text (<=6 words) should return FUN"""
        text = "Привет как дела?"
        assert _pick_model_heuristic(text) == "FUN"

    def test_humor_markers_return_fun(self):
        """Text with humor markers should return FUN"""
        humor_texts = [
            "Это очень смешно ))",
            "Ахаха какой прикол 😂",
            "Лол это супер 🤣",
            "Кек, шутка зашла)))",
            "Какой дурачок 😅",
        ]
        for text in humor_texts:
            assert _pick_model_heuristic(text) == "FUN", f"Failed for: {text}"

    def test_casual_message_returns_fun(self):
        """Casual conversational text should return FUN"""
        text = "Привет всем! Как настроение сегодня?"
        assert _pick_model_heuristic(text) == "FUN"

    def test_photo_prefix_text_short_returns_fun(self):
        """Text with photo prefix that's short should return FUN"""
        text = "📷 Фото. Подпись: красиво"
        assert _pick_model_heuristic(text) == "FUN"

    # --- Test cases for SMART model ---

    def test_complex_keywords_return_smart(self):
        """Text with complex technical keywords AND sufficient length should return SMART"""
        # Requires >20 words AND complex keywords/question
        complex_texts = [
            "Почему работает этот алгоритм оптимизации и как его можно применить в контексте машинного обучения для улучшения производительности нейронных сетей при решении задач классификации?",
            "Объясни теорию градиентного спуска и её применение в современных алгоритмах оптимизации включая адаптивные методы типа Adam и RMSprop для обучения глубоких нейронных сетей",
            "Как работает архитектура трансформеров в NLP и почему она показывает лучшие результаты чем рекуррентные нейронные сети в задачах обработки естественного языка?",
            "Докажи корреляцию между этими переменными используя статистические методы анализа данных и объясни почему причинно следственная связь не всегда следует из корреляции",
        ]
        for text in complex_texts:
            assert _pick_model_heuristic(text) == "SMART", f"Failed for: {text}"

    def test_long_text_with_question_returns_smart(self):
        """Long text (>20 words) with a question should return SMART"""
        text = "Можешь объяснить почему алгоритм машинного обучения " \
               "с градиентным спуском работает лучше чем простой " \
               "линейный регрессор в задачах классификации изображений " \
               "и какие преимущества он дает при работе с большими данными?"
        assert _pick_model_heuristic(text) == "SMART"

    def test_code_markers_return_smart(self):
        """Text with code markers should return SMART"""
        code_texts = [
            "Вот код для решения:\n```\ndef foo():\n    pass\n```",
            "Используй функцию def calculate_sum(a, b): для вычисления",
            "Создай новый class MyClass с методами для обработки",
            "Выполни запрос SELECT * FROM users для получения данных",
            "Добавь данные через INSERT INTO table VALUES",
            "Смотри документацию https://example.com для деталей",
            "Проверь на http://test.ru полную информацию",
        ]
        for text in code_texts:
            assert _pick_model_heuristic(text) == "SMART", f"Failed for: {text}"

    def test_mathematical_content_returns_smart(self):
        """Mathematical or theoretical content should return SMART"""
        text = "Объясни асимптотическую сложность NP-полных задач " \
               "и их связь с теорией вычислительной сложности особенно " \
               "в контексте современных алгоритмов и методов решения " \
               "комбинаторных оптимизационных задач в компьютерных науках"
        assert _pick_model_heuristic(text) == "SMART"

    def test_complex_question_returns_smart(self):
        """Complex analytical questions should return SMART"""
        text = "Сравни производительность различных подходов к " \
               "распознаванию образов и оцени их применимость в " \
               "реальных системах машинного зрения учитывая факторы " \
               "точности скорости обработки и требований к вычислительным " \
               "ресурсам для промышленного использования"
        assert _pick_model_heuristic(text) == "SMART"

    # --- Edge cases ---

    def test_mixed_signals_prioritizes_correctly(self):
        """Test text with both humor and complex keywords"""
        # Humor should win if it's present
        text = "Ахаха, объясни мне квантовую механику))"
        assert _pick_model_heuristic(text) == "FUN"

    def test_medium_length_simple_returns_fun(self):
        """Medium-length simple text without complex markers should return FUN"""
        text = "Сегодня был хороший день. Погода отличная. Солнце светит."
        assert _pick_model_heuristic(text) == "FUN"

    def test_long_casual_text_returns_fun(self):
        """Long casual text without complex keywords should return FUN"""
        text = "Привет всем! Как ваши дела? У меня всё отлично. " \
               "Вчера ходил гулять, было классно. Встретил старого друга."
        # No complex keywords, no question marks - should be FUN
        result = _pick_model_heuristic(text)
        assert result == "FUN"


class TestFormatAuthorInfo:
    """Tests for format_author_info function"""

    def test_format_channel_with_username(self):
        """Should format channel info with username"""
        msg = Mock()
        msg.sender_chat = Mock()
        msg.sender_chat.title = "Новостной канал"
        msg.sender_chat.username = "news_channel"
        msg.sender_chat.id = -1001234567890
        msg.from_user = None

        result = format_author_info(msg)

        assert "Канал: Новостной канал" in result
        assert "@news_channel" in result
        assert "ID: -1001234567890" in result

    def test_format_channel_without_username(self):
        """Should format channel info without username"""
        msg = Mock()
        msg.sender_chat = Mock()
        msg.sender_chat.title = "Приватный канал"
        msg.sender_chat.username = None
        msg.sender_chat.id = -1009876543210
        msg.from_user = None

        result = format_author_info(msg)

        assert "Канал: Приватный канал" in result
        assert "@None" in result
        assert "ID: -1009876543210" in result

    def test_format_channel_no_title(self):
        """Should handle channel without title"""
        msg = Mock()
        msg.sender_chat = Mock()
        msg.sender_chat.title = None
        msg.sender_chat.username = "untitled_channel"
        msg.sender_chat.id = -1001111111111
        msg.from_user = None

        result = format_author_info(msg)

        assert "Канал: Без названия" in result
        assert "@untitled_channel" in result

    def test_format_user_with_username(self):
        """Should format user info with username"""
        msg = Mock()
        msg.sender_chat = None
        msg.from_user = Mock()
        msg.from_user.first_name = "Иван"
        msg.from_user.username = "ivan_ivanov"
        msg.from_user.id = 123456789

        result = format_author_info(msg)

        assert "Пользователь: Иван" in result
        assert "@ivan_ivanov" in result
        assert "ID: 123456789" in result

    def test_format_user_without_username(self):
        """Should format user info without username"""
        msg = Mock()
        msg.sender_chat = None
        msg.from_user = Mock()
        msg.from_user.first_name = "Мария"
        msg.from_user.username = None
        msg.from_user.id = 987654321

        result = format_author_info(msg)

        assert "Пользователь: Мария" in result
        assert "@None" in result
        assert "ID: 987654321" in result

    def test_format_user_no_first_name(self):
        """Should handle user without first name"""
        msg = Mock()
        msg.sender_chat = None
        msg.from_user = Mock()
        msg.from_user.first_name = None
        msg.from_user.username = "mystery_user"
        msg.from_user.id = 111222333

        result = format_author_info(msg)

        assert "Пользователь: ?" in result
        assert "@mystery_user" in result

    def test_format_unknown_sender(self):
        """Should handle message with no identifiable sender"""
        msg = Mock()
        msg.sender_chat = None
        msg.from_user = None

        result = format_author_info(msg)

        assert "❓ Неизвестный отправитель" in result

    def test_format_none_message(self):
        """Should handle None message"""
        result = format_author_info(None)
        assert "❓ Неизвестный отправитель" in result

    def test_sender_chat_priority_over_from_user(self):
        """When both sender_chat and from_user exist, sender_chat should take priority"""
        msg = Mock()
        msg.sender_chat = Mock()
        msg.sender_chat.title = "Тестовый канал"
        msg.sender_chat.username = "test_channel"
        msg.sender_chat.id = -1001234567890
        msg.from_user = Mock()
        msg.from_user.first_name = "Иван"
        msg.from_user.username = "ivan"
        msg.from_user.id = 123456789

        result = format_author_info(msg)

        # Should format as channel, not user
        assert "Канал:" in result
        assert "Пользователь:" not in result
        assert "Тестовый канал" in result


class TestEdgeCases:
    """Additional edge case tests"""

    def test_strip_photo_prefix_with_special_characters(self):
        """Should handle text with special characters"""
        text = "📷 Фото. Подпись: Тест с символами !@#$%^&*()"
        result = _strip_photo_prefix(text)
        assert "!@#$%^&*()" in result
        assert "📷" not in result

    def test_pick_model_with_unicode(self):
        """Should handle Unicode text correctly"""
        text = "Это сообщение на русском языке 🇷🇺"
        result = _pick_model_heuristic(text)
        assert result in ["FUN", "SMART"]

    def test_pick_model_with_urls(self):
        """URLs should trigger SMART model"""
        text = "Посмотри на https://github.com/example/repo"
        assert _pick_model_heuristic(text) == "SMART"

    def test_pick_model_with_multiple_markers(self):
        """Should handle multiple code markers"""
        text = "def foo(): pass\nSELECT * FROM users\nhttps://example.com"
        assert _pick_model_heuristic(text) == "SMART"


if __name__ == "__main__":
    # Run tests with pytest
    pytest.main([__file__, "-v", "--tb=short"])
