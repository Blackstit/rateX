"""
Модуль для генерации alt-текста с помощью LLM API (OpenAI).
"""
import os
from typing import Optional
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()


class LLMClient:
    """Класс для работы с LLM API для генерации alt-текста."""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Инициализация LLMClient.
        
        Args:
            api_key: API ключ OpenAI. Если не указан, берется из переменной окружения.
        """
        self.api_key = api_key or os.getenv('OPENAI_API_KEY')
        if not self.api_key:
            raise ValueError(
                "Необходим API ключ OpenAI. "
                "Установите переменную окружения OPENAI_API_KEY или передайте ключ в конструктор."
            )
        self.client = OpenAI(api_key=self.api_key)
    
    def generate_alt_text(self, keyword: str, article_title: str) -> Optional[str]:
        """
        Генерация alt-текста для изображения.
        
        Args:
            keyword: Ключевое слово
            article_title: Название статьи
            
        Returns:
            Сгенерированный alt-текст или None в случае ошибки
        """
        try:
            prompt = (
                f"Сгенерируй краткий и информативный alt-текст для изображения, "
                f"которое будет использоваться в статье с названием '{article_title}'. "
                f"Ключевое слово статьи: '{keyword}'. "
                f"Alt-текст должен быть на русском языке, "
                f"быть описательным, но кратким (не более 150 символов), "
                f"и содержать ключевое слово естественным образом. "
                f"Не используй слова 'изображение', 'картинка', 'фото' в начале текста."
            )
            
            response = self.client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {
                        "role": "system",
                        "content": "Ты помощник для создания SEO-оптимизированных alt-текстов для изображений."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                max_tokens=100,
                temperature=0.7
            )
            
            alt_text = response.choices[0].message.content.strip()
            return alt_text
        except Exception as e:
            print(f"Ошибка при генерации alt-текста для '{keyword}': {e}")
            return None

