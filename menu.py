"""
Модуль для интерактивного меню в терминале.
"""
import os
import json
from typing import List, Dict, Optional
from pyfiglet import Figlet
from colorama import init, Fore, Style
from utils import transliterate_keyword, read_csv

# Инициализация colorama для поддержки цветов в терминале
init(autoreset=True)


class Menu:
    """Класс для управления интерактивным меню."""
    
    def __init__(self, input_csv: str = 'input.csv', output_dir: str = 'output'):
        """
        Инициализация меню.
        
        Args:
            input_csv: Путь к CSV файлу с данными
            output_dir: Директория с результатами
        """
        self.input_csv = input_csv
        self.output_dir = output_dir
        self.images_dir = os.path.join(output_dir, 'images')
        self.metadata_dir = os.path.join(output_dir, 'metadata')
        self.figlet = Figlet()
    
    def clear_screen(self):
        """Очистка экрана терминала."""
        os.system('clear' if os.name != 'nt' else 'cls')
    
    def print_logo(self):
        """Вывод ASCII art логотипа rateX."""
        try:
            # Пробуем разные шрифты, начиная с самых красивых
            fonts = ['slant', '3d', 'block', 'banner', 'doom', 'standard']
            logo_text = None
            
            for font_name in fonts:
                try:
                    self.figlet.setFont(font=font_name)
                    logo_text = self.figlet.renderText('rateX')
                    break
                except:
                    continue
            
            # Если ни один шрифт не сработал, используем стандартный
            if not logo_text:
                self.figlet.setFont(font='standard')
                logo_text = self.figlet.renderText('rateX')
            
            # Выводим цветной логотип
            print(Fore.CYAN + logo_text)
            print(Fore.YELLOW + "=" * 60)
            print(Fore.GREEN + "  SEO Media Automation Tool")
            print(Fore.YELLOW + "=" * 60 + Style.RESET_ALL + "\n")
        except Exception:
            # Если что-то пошло не так, выводим простой заголовок
            print(Fore.CYAN + "\n" + "=" * 60)
            print(Fore.CYAN + "  rateX - SEO Media Automation")
            print(Fore.CYAN + "=" * 60 + Style.RESET_ALL + "\n")
    
    def print_header(self, title: str):
        """Вывод заголовка меню."""
        print("\n" + Fore.YELLOW + "=" * 60)
        print(Fore.CYAN + f"  {title}")
        print(Fore.YELLOW + "=" * 60 + Style.RESET_ALL + "\n")
    
    def show_main_menu(self):
        """Отображение главного меню."""
        self.print_logo()
        print(Fore.WHITE + "1. " + Fore.GREEN + "Обработать все статьи из CSV")
        print(Fore.WHITE + "2. " + Fore.GREEN + "Просмотреть обработанные статьи")
        print(Fore.WHITE + "3. " + Fore.GREEN + "Заменить изображение для статьи")
        print(Fore.WHITE + "4. " + Fore.GREEN + "Обработать конкретную статью")
        print(Fore.WHITE + "5. " + Fore.RED + "Выход" + Style.RESET_ALL)
        print("\n" + Fore.YELLOW + "-" * 60 + Style.RESET_ALL)
    
    def get_user_choice(self, min_choice: int, max_choice: int) -> int:
        """
        Получение выбора пользователя.
        
        Args:
            min_choice: Минимальное значение
            max_choice: Максимальное значение
            
        Returns:
            Выбранное число
        """
        while True:
            try:
                choice = input(f"Выберите опцию ({min_choice}-{max_choice}): ").strip()
                choice = int(choice)
                if min_choice <= choice <= max_choice:
                    return choice
                else:
                    print(Fore.RED + f"Пожалуйста, введите число от {min_choice} до {max_choice}" + Style.RESET_ALL)
            except ValueError:
                print(Fore.RED + "Пожалуйста, введите корректное число" + Style.RESET_ALL)
            except KeyboardInterrupt:
                print(Fore.YELLOW + "\n\nВыход из программы..." + Style.RESET_ALL)
                return 0
    
    def get_articles_from_csv(self) -> List[Dict[str, str]]:
        """Получение списка статей из CSV файла."""
        if not os.path.exists(self.input_csv):
            return []
        return read_csv(self.input_csv)
    
    def get_processed_articles(self) -> List[Dict[str, str]]:
        """Получение списка уже обработанных статей."""
        processed = []
        
        if not os.path.exists(self.metadata_dir):
            return processed
        
        for filename in os.listdir(self.metadata_dir):
            if filename.endswith('.json'):
                try:
                    filepath = os.path.join(self.metadata_dir, filename)
                    with open(filepath, 'r', encoding='utf-8') as f:
                        metadata = json.load(f)
                        processed.append(metadata)
                except Exception:
                    continue
        
        return processed
    
    def show_processed_articles(self):
        """Отображение списка обработанных статей."""
        self.print_header("Обработанные статьи")
        
        processed = self.get_processed_articles()
        
        if not processed:
            print(Fore.YELLOW + "Нет обработанных статей.\n" + Style.RESET_ALL)
            input("Нажмите Enter для продолжения...")
            return
        
        print(Fore.CYAN + f"Найдено обработанных статей: {len(processed)}\n" + Style.RESET_ALL)
        
        for i, article in enumerate(processed, 1):
            keyword = article.get('keyword', 'N/A')
            title = article.get('article_title', 'N/A')
            image_file = article.get('image_filename', 'N/A')
            alt_text = article.get('alt_text', 'N/A')
            
            # Проверяем наличие файла изображения
            image_path = os.path.join(self.images_dir, image_file)
            image_exists = os.path.exists(image_path)
            status = Fore.GREEN + "✓" + Style.RESET_ALL if image_exists else Fore.RED + "✗" + Style.RESET_ALL
            
            print(Fore.WHITE + f"{i}. " + status + f" {Fore.CYAN}{keyword}{Style.RESET_ALL}")
            print(f"   {Fore.YELLOW}Статья:{Style.RESET_ALL} {title}")
            print(f"   {Fore.YELLOW}Изображение:{Style.RESET_ALL} {image_file} {Fore.GREEN + '(файл найден)' if image_exists else Fore.RED + '(файл отсутствует)'}{Style.RESET_ALL}")
            print(f"   {Fore.YELLOW}Alt-текст:{Style.RESET_ALL} {alt_text[:80]}{'...' if len(alt_text) > 80 else ''}")
            print()
        
        input("Нажмите Enter для продолжения...")
    
    def select_article_to_replace(self) -> Optional[Dict[str, str]]:
        """Выбор статьи для замены изображения."""
        self.print_header("Замена изображения")
        
        processed = self.get_processed_articles()
        
        if not processed:
            print(Fore.YELLOW + "Нет обработанных статей для замены.\n" + Style.RESET_ALL)
            input("Нажмите Enter для продолжения...")
            return None
        
        print(Fore.CYAN + "Выберите статью для замены изображения:\n" + Style.RESET_ALL)
        
        for i, article in enumerate(processed, 1):
            keyword = article.get('keyword', 'N/A')
            title = article.get('article_title', 'N/A')
            print(Fore.WHITE + f"{i}. " + Fore.CYAN + f"{keyword}" + Fore.WHITE + " - " + Fore.YELLOW + f"{title}" + Style.RESET_ALL)
        
        print(Fore.RED + f"{len(processed) + 1}. Отмена" + Style.RESET_ALL)
        print()
        
        choice = self.get_user_choice(1, len(processed) + 1)
        
        if choice == len(processed) + 1:
            return None
        
        return processed[choice - 1]
    
    def select_article_from_csv(self) -> Optional[Dict[str, str]]:
        """Выбор статьи из CSV для обработки."""
        self.print_header("Обработка конкретной статьи")
        
        articles = self.get_articles_from_csv()
        
        if not articles:
            print(Fore.RED + "CSV файл не найден или пуст.\n" + Style.RESET_ALL)
            input("Нажмите Enter для продолжения...")
            return None
        
        print(Fore.CYAN + "Выберите статью для обработки:\n" + Style.RESET_ALL)
        
        for i, article in enumerate(articles, 1):
            keyword = article.get('keyword', 'N/A')
            title = article.get('article_title', 'N/A')
            print(Fore.WHITE + f"{i}. " + Fore.CYAN + f"{keyword}" + Fore.WHITE + " - " + Fore.YELLOW + f"{title}" + Style.RESET_ALL)
        
        print(Fore.RED + f"{len(articles) + 1}. Отмена" + Style.RESET_ALL)
        print()
        
        choice = self.get_user_choice(1, len(articles) + 1)
        
        if choice == len(articles) + 1:
            return None
        
        return articles[choice - 1]
    
    def confirm_action(self, message: str) -> bool:
        """
        Подтверждение действия пользователем.
        
        Args:
            message: Сообщение для подтверждения
            
        Returns:
            True если подтверждено, False в противном случае
        """
        while True:
            response = input(f"{message} (y/n): ").strip().lower()
            if response in ('y', 'yes', 'да', 'д'):
                return True
            elif response in ('n', 'no', 'нет', 'н'):
                return False
            else:
                print(Fore.RED + "Пожалуйста, введите 'y' (да) или 'n' (нет)" + Style.RESET_ALL)

