"""
Вспомогательные утилиты для работы с файлами и транслитерацией.
"""
import os
import csv
from typing import List, Dict
from transliterate import translit


def transliterate_keyword(keyword: str) -> str:
    """
    Транслитерация ключевого слова для использования в имени файла.
    
    Args:
        keyword: Исходное ключевое слово
        
    Returns:
        Транслитерированное ключевое слово с дефисами вместо пробелов
    """
    # Транслитерируем в латиницу
    transliterated = translit(keyword, 'ru', reversed=True)
    # Заменяем пробелы на дефисы и приводим к нижнему регистру
    filename = transliterated.lower().replace(' ', '-')
    # Удаляем все символы, кроме букв, цифр и дефисов
    filename = ''.join(c if c.isalnum() or c == '-' else '' for c in filename)
    # Убираем множественные дефисы
    while '--' in filename:
        filename = filename.replace('--', '-')
    return filename.strip('-')


def read_csv(file_path: str) -> List[Dict[str, str]]:
    """
    Чтение CSV файла с ключевыми словами и названиями статей.
    
    Args:
        file_path: Путь к CSV файлу
        
    Returns:
        Список словарей с ключами 'keyword' и 'article_title'
    """
    articles = []
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                articles.append({
                    'keyword': row['keyword'].strip(),
                    'article_title': row['article_title'].strip()
                })
    except FileNotFoundError:
        print(f"Файл '{file_path}' не найден.")
    except Exception as e:
        print(f"Ошибка при чтении CSV файла: {e}")
    
    return articles


def save_metadata(keyword: str, article_title: str, alt_text: str, 
                  image_filename: str, output_dir: str) -> bool:
    """
    Сохранение метаданных в JSON файл.
    
    Args:
        keyword: Ключевое слово
        article_title: Название статьи
        alt_text: Alt-текст изображения
        image_filename: Имя файла изображения
        output_dir: Директория для сохранения
        
    Returns:
        True если успешно, False в противном случае
    """
    import json
    
    metadata = {
        'keyword': keyword,
        'article_title': article_title,
        'image_filename': image_filename,
        'alt_text': alt_text
    }
    
    try:
        metadata_dir = os.path.join(output_dir, 'metadata')
        os.makedirs(metadata_dir, exist_ok=True)
        
        filename = transliterate_keyword(keyword) + '.json'
        filepath = os.path.join(metadata_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(metadata, f, ensure_ascii=False, indent=2)
        
        return True
    except Exception as e:
        print(f"Ошибка при сохранении метаданных: {e}")
        return False

