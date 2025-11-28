"""
Главный скрипт для автоматизации подготовки медиафайлов и метаданных для SEO-блога.
"""
import os
import sys
from colorama import init, Fore, Style

# Инициализация colorama
init(autoreset=True)

from article_processor import ArticleProcessor
from menu import Menu
from utils import read_csv


def process_all_articles():
    """Обработка всех статей из CSV файла."""
    input_csv = 'input.csv'
    output_dir = 'output'
    temp_dir = 'temp'
    
    # Проверяем наличие входного файла
    if not os.path.exists(input_csv):
        print(Fore.RED + f"Ошибка: файл '{input_csv}' не найден." + Style.RESET_ALL)
        return
    
    # Читаем данные из CSV
    print(Fore.CYAN + "Чтение данных из CSV файла..." + Style.RESET_ALL)
    articles = read_csv(input_csv)
    
    if not articles:
        print(Fore.YELLOW + "Не найдено статей для обработки." + Style.RESET_ALL)
        return
    
    print(Fore.GREEN + f"Найдено статей: {len(articles)}\n" + Style.RESET_ALL)
    
    # Инициализируем процессор
    try:
        processor = ArticleProcessor(output_dir=output_dir, temp_dir=temp_dir)
    except ValueError as e:
        print(Fore.RED + f"Ошибка: {e}" + Style.RESET_ALL)
        return
    
    # Обрабатываем каждую статью
    success_count = 0
    failed_count = 0
    
    for i, article in enumerate(articles, 1):
        keyword = article['keyword']
        article_title = article['article_title']
        
        print(f"\n{Fore.CYAN}[{i}/{len(articles)}] {Fore.YELLOW}Обработка: {keyword}{Style.RESET_ALL}")
        print(f"  {Fore.CYAN}Статья: {Fore.WHITE}{article_title}{Style.RESET_ALL}")
        
        if processor.process_article(keyword, article_title, replace_existing=False):
            success_count += 1
        else:
            failed_count += 1
    
    # Итоговая статистика
    print("\n" + Fore.YELLOW + "=" * 60 + Style.RESET_ALL)
    print(Fore.GREEN + "Обработка завершена!" + Style.RESET_ALL)
    print(Fore.GREEN + f"Успешно обработано: {success_count}" + Style.RESET_ALL)
    if failed_count > 0:
        print(Fore.RED + f"Ошибок: {failed_count}" + Style.RESET_ALL)
    print(f"\n{Fore.CYAN}Результаты сохранены в директории: {Fore.YELLOW}{output_dir}/{Style.RESET_ALL}")
    print(f"  {Fore.YELLOW}- Изображения: {output_dir}/images/{Style.RESET_ALL}")
    print(f"  {Fore.YELLOW}- Метаданные: {output_dir}/metadata/{Style.RESET_ALL}")
    print()


def main():
    """Основная функция с интерактивным меню."""
    menu = Menu()
    processor = None
    
    while True:
        try:
            menu.clear_screen()
            menu.show_main_menu()
            
            choice = menu.get_user_choice(1, 5)
            
            if choice == 0:  # Ctrl+C
                break
            
            if choice == 1:
                # Обработка всех статей
                process_all_articles()
                input("\nНажмите Enter для продолжения...")
            
            elif choice == 2:
                # Просмотр обработанных статей
                menu.show_processed_articles()
            
            elif choice == 3:
                # Замена изображения
                article = menu.select_article_to_replace()
                if article:
                    if processor is None:
                        try:
                            processor = ArticleProcessor()
                        except ValueError as e:
                            print(f"\nОшибка: {e}\n")
                            input("Нажмите Enter для продолжения...")
                            continue
                    
                    keyword = article.get('keyword')
                    article_title = article.get('article_title')
                    
                    if keyword and article_title:
                        processor.replace_image(keyword, article_title)
                    else:
                        print(Fore.RED + "Ошибка: не удалось получить данные статьи" + Style.RESET_ALL)
                    
                    input("\nНажмите Enter для продолжения...")
            
            elif choice == 4:
                # Обработка конкретной статьи
                article = menu.select_article_from_csv()
                if article:
                    if processor is None:
                        try:
                            processor = ArticleProcessor()
                        except ValueError as e:
                            print(f"\nОшибка: {e}\n")
                            input("Нажмите Enter для продолжения...")
                            continue
                    
                    keyword = article.get('keyword')
                    article_title = article.get('article_title')
                    
                    if keyword and article_title:
                        processor.process_article(keyword, article_title)
                    else:
                        print(Fore.RED + "Ошибка: не удалось получить данные статьи" + Style.RESET_ALL)
                    
                    input("\nНажмите Enter для продолжения...")
            
            elif choice == 5:
                # Выход
                print(Fore.YELLOW + "\nДо свидания!" + Style.RESET_ALL)
                break
        
        except KeyboardInterrupt:
            print(Fore.YELLOW + "\n\nВыход из программы..." + Style.RESET_ALL)
            break
        except Exception as e:
            print(Fore.RED + f"\nПроизошла ошибка: {e}" + Style.RESET_ALL)
            input("Нажмите Enter для продолжения...")


if __name__ == '__main__':
    main()

