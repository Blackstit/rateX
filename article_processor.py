"""
Модуль для обработки отдельных статей.
"""
import os
from colorama import Fore, Style
from image_fetcher import ImageFetcher
from image_processor import ImageProcessor
from llm_client import LLMClient
from utils import transliterate_keyword, save_metadata


class ArticleProcessor:
    """Класс для обработки отдельных статей."""
    
    def __init__(self, output_dir: str = 'output', temp_dir: str = 'temp'):
        """
        Инициализация ArticleProcessor.
        
        Args:
            output_dir: Директория для сохранения результатов
            temp_dir: Директория для временных файлов
        """
        self.output_dir = output_dir
        self.images_dir = os.path.join(output_dir, 'images')
        self.temp_dir = temp_dir
        
        # Создаем необходимые директории
        os.makedirs(self.images_dir, exist_ok=True)
        os.makedirs(self.temp_dir, exist_ok=True)
        
        # Инициализируем компоненты
        try:
            self.image_fetcher = ImageFetcher()
            self.image_processor = ImageProcessor(max_width=800)
            self.llm_client = LLMClient()
        except ValueError as e:
            raise ValueError(
                f"Ошибка инициализации: {e}\n"
                "Убедитесь, что вы установили необходимые API ключи в файле .env"
            )
    
    def process_article(self, keyword: str, article_title: str, 
                       replace_existing: bool = False) -> bool:
        """
        Обработка одной статьи.
        
        Args:
            keyword: Ключевое слово
            article_title: Название статьи
            replace_existing: Заменить существующее изображение, если оно есть
            
        Returns:
            True если успешно, False в противном случае
        """
        print(f"\n{Fore.CYAN}Обработка статьи: {Fore.YELLOW}{keyword}{Style.RESET_ALL}")
        print(f"{Fore.CYAN}Название: {Fore.WHITE}{article_title}{Style.RESET_ALL}\n")
        
        # Генерируем имя файла
        filename_base = transliterate_keyword(keyword)
        temp_image_path = os.path.join(self.temp_dir, f"{filename_base}_temp.jpg")
        final_image_path = os.path.join(self.images_dir, f"{filename_base}.webp")
        
        # Проверяем существование файла
        if os.path.exists(final_image_path) and not replace_existing:
            response = input(
                f"{Fore.YELLOW}Изображение {filename_base}.webp уже существует. "
                f"{Fore.WHITE}Заменить? (y/n): {Style.RESET_ALL}"
            ).strip().lower()
            if response not in ('y', 'yes', 'да', 'д'):
                print(Fore.YELLOW + "Операция отменена." + Style.RESET_ALL)
                return False
        
        # Шаг 1: Поиск и скачивание изображения
        print(Fore.CYAN + "→ Поиск изображения..." + Style.RESET_ALL)
        if not self.image_fetcher.fetch_and_download(keyword, temp_image_path):
            print(Fore.RED + "✗ Не удалось найти/скачать изображение" + Style.RESET_ALL)
            return False
        print(Fore.GREEN + "✓ Изображение найдено и скачано" + Style.RESET_ALL)
        
        # Шаг 2: Обработка изображения
        print(Fore.CYAN + "→ Обработка изображения..." + Style.RESET_ALL)
        if not self.image_processor.process_image(temp_image_path, final_image_path):
            print(Fore.RED + "✗ Не удалось обработать изображение" + Style.RESET_ALL)
            if os.path.exists(temp_image_path):
                os.remove(temp_image_path)
            return False
        print(Fore.GREEN + "✓ Изображение обработано и сохранено" + Style.RESET_ALL)
        
        # Удаляем временный файл
        if os.path.exists(temp_image_path):
            os.remove(temp_image_path)
        
        # Шаг 3: Генерация alt-текста
        print(Fore.CYAN + "→ Генерация alt-текста..." + Style.RESET_ALL)
        alt_text = self.llm_client.generate_alt_text(keyword, article_title)
        
        if not alt_text:
            print(Fore.RED + "✗ Не удалось сгенерировать alt-текст" + Style.RESET_ALL)
            return False
        
        print(Fore.GREEN + f"✓ Alt-текст сгенерирован: {Fore.WHITE}{alt_text}{Style.RESET_ALL}")
        
        # Шаг 4: Сохранение метаданных
        print(Fore.CYAN + "→ Сохранение метаданных..." + Style.RESET_ALL)
        if save_metadata(keyword, article_title, alt_text, 
                        f"{filename_base}.webp", self.output_dir):
            print(Fore.GREEN + "✓ Метаданные сохранены" + Style.RESET_ALL)
        
        print(f"\n{Fore.GREEN}✓ Статья успешно обработана!{Style.RESET_ALL}")
        print(f"  {Fore.YELLOW}Изображение:{Style.RESET_ALL} {final_image_path}")
        print(f"  {Fore.YELLOW}Alt-текст:{Style.RESET_ALL} {alt_text}\n")
        
        return True
    
    def replace_image(self, keyword: str, article_title: str) -> bool:
        """
        Замена изображения для существующей статьи.
        
        Args:
            keyword: Ключевое слово
            article_title: Название статьи
            
        Returns:
            True если успешно, False в противном случае
        """
        return self.process_article(keyword, article_title, replace_existing=True)

