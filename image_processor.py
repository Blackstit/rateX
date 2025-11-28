"""
Модуль для обработки изображений: конвертация в WebP и изменение размера.
"""
import os
from PIL import Image
from typing import Optional


class ImageProcessor:
    """Класс для обработки изображений."""
    
    def __init__(self, max_width: int = 800):
        """
        Инициализация ImageProcessor.
        
        Args:
            max_width: Максимальная ширина изображения в пикселях
        """
        self.max_width = max_width
    
    def process_image(self, input_path: str, output_path: str) -> bool:
        """
        Обработка изображения: изменение размера и конвертация в WebP.
        
        Args:
            input_path: Путь к исходному изображению
            output_path: Путь для сохранения обработанного изображения
            
        Returns:
            True если успешно, False в противном случае
        """
        try:
            # Открываем изображение
            with Image.open(input_path) as img:
                # Конвертируем в RGB, если необходимо (для PNG с прозрачностью)
                if img.mode in ('RGBA', 'LA', 'P'):
                    # Создаем белый фон для изображений с прозрачностью
                    rgb_img = Image.new('RGB', img.size, (255, 255, 255))
                    if img.mode == 'P':
                        img = img.convert('RGBA')
                    rgb_img.paste(img, mask=img.split()[-1] if img.mode in ('RGBA', 'LA') else None)
                    img = rgb_img
                elif img.mode != 'RGB':
                    img = img.convert('RGB')
                
                # Изменяем размер, сохраняя пропорции
                if img.width > self.max_width:
                    ratio = self.max_width / img.width
                    new_height = int(img.height * ratio)
                    img = img.resize((self.max_width, new_height), Image.Resampling.LANCZOS)
                
                # Создаем директорию для выходного файла
                os.makedirs(os.path.dirname(output_path), exist_ok=True)
                
                # Сохраняем в формате WebP
                img.save(output_path, 'WEBP', quality=85, optimize=True)
            
            return True
        except Exception as e:
            print(f"Ошибка при обработке изображения '{input_path}': {e}")
            return False
    
    def get_image_info(self, image_path: str) -> Optional[dict]:
        """
        Получение информации об изображении.
        
        Args:
            image_path: Путь к изображению
            
        Returns:
            Словарь с информацией об изображении или None
        """
        try:
            with Image.open(image_path) as img:
                return {
                    'width': img.width,
                    'height': img.height,
                    'format': img.format,
                    'mode': img.mode,
                    'size_bytes': os.path.getsize(image_path)
                }
        except Exception as e:
            print(f"Ошибка при получении информации об изображении: {e}")
            return None

