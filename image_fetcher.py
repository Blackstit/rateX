"""
Модуль для поиска и скачивания изображений через Unsplash API.
"""
import os
import requests
from typing import Optional
from dotenv import load_dotenv

load_dotenv()


class ImageFetcher:
    """Класс для поиска и скачивания изображений через Unsplash API."""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Инициализация ImageFetcher.
        
        Args:
            api_key: API ключ Unsplash. Если не указан, берется из переменной окружения.
        """
        self.api_key = api_key or os.getenv('UNSPLASH_ACCESS_KEY')
        if not self.api_key:
            raise ValueError(
                "Необходим API ключ Unsplash. "
                "Установите переменную окружения UNSPLASH_ACCESS_KEY или передайте ключ в конструктор."
            )
        self.base_url = "https://api.unsplash.com"
        self.headers = {"Authorization": f"Client-ID {self.api_key}"}
    
    def search_image(self, keyword: str) -> Optional[str]:
        """
        Поиск изображения по ключевому слову.
        
        Args:
            keyword: Ключевое слово для поиска
            
        Returns:
            URL изображения или None, если не найдено
        """
        try:
            url = f"{self.base_url}/search/photos"
            params = {
                "query": keyword,
                "per_page": 1,
                "orientation": "landscape",
                "content_filter": "high"
            }
            
            response = requests.get(url, headers=self.headers, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            if data.get("results") and len(data["results"]) > 0:
                # Берем первое изображение, которое имеет лицензию для коммерческого использования
                photo = data["results"][0]
                # Unsplash предоставляет изображения с лицензией Unsplash License (бесплатная для коммерческого использования)
                return photo["urls"]["regular"]  # regular размер обычно хорош для веб-сайтов
            
            return None
        except requests.exceptions.RequestException as e:
            print(f"Ошибка при поиске изображения для '{keyword}': {e}")
            return None
    
    def download_image(self, image_url: str, save_path: str) -> bool:
        """
        Скачивание изображения по URL.
        
        Args:
            image_url: URL изображения
            save_path: Путь для сохранения
            
        Returns:
            True если успешно, False в противном случае
        """
        try:
            response = requests.get(image_url, timeout=30)
            response.raise_for_status()
            
            os.makedirs(os.path.dirname(save_path), exist_ok=True)
            
            with open(save_path, 'wb') as f:
                f.write(response.content)
            
            return True
        except requests.exceptions.RequestException as e:
            print(f"Ошибка при скачивании изображения: {e}")
            return False
    
    def fetch_and_download(self, keyword: str, save_path: str) -> bool:
        """
        Поиск и скачивание изображения в одном вызове.
        
        Args:
            keyword: Ключевое слово для поиска
            save_path: Путь для сохранения
            
        Returns:
            True если успешно, False в противном случае
        """
        image_url = self.search_image(keyword)
        if not image_url:
            print(f"Не удалось найти изображение для '{keyword}'")
            return False
        
        return self.download_image(image_url, save_path)

