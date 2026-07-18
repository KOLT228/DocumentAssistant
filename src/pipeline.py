import os
import sys
import time
import json
import easyocr

# Автоматически добавляем корень проекта в системные пути Python, чтобы не ломались импорты
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.ocr.pdf_reader import extract_text_from_pdf
from src.extractors.llm_extractor import extract_entities_with_llm

def process_document(file_path):
    """
    Основной управляющий пайплайн обработки документа.
    """
    if not os.path.exists(file_path):
        print(f"❌ Ошибка: Файл {file_path} не найден!")
        return None

    print("\n" + "="*60)
    print(f"🚀 СТАРТ ОБРАБОТКИ ДОКУМЕНТА: {os.path.basename(file_path)}")
    print("="*60)
    
    # Шаг 1: Инициализация EasyOCR (для сканов)
    print("[1/3] Инициализация OCR-движка EasyOCR...")
    ocr_reader = easyocr.Reader(['ru', 'en'], gpu=False)
    
    # Шаг 2: Извлечение текстового слоя (цифровой импорт или OCR)
    print("[2/3] Извлечение текстового слоя из файла...")
    try:
        text, confidence = extract_text_from_pdf(file_path, ocr_reader)
        print(f"✅ Текст извлечен успешно! (Оценка уверенности слоя: {confidence}%)")
    except Exception as e:
        print(f"❌ Ошибка на этапе извлечения текста: {e}")
        return None

    # Шаг 3: Анализ текста с помощью локальной LLM
    print("[3/3] Интеллектуальный анализ реквизитов (Локальная LLM Qwen)...")
    start_time = time.time()
    
    try:
        structured_data = extract_entities_with_llm(text)
        elapsed_time = time.time() - start_time
        
        # Шаг 4: Вывод красивого финального отчета
        print("\n" + " ОБРАБОТКА ДОКУМЕНТА ЗАВЕРШЕНА УСПЕШНО!")
        print("="*60)
        print("=== СТРУКТУРИРОВАННЫЙ JSON ОТ АССИСТЕНТА ===")
        print(json.dumps(structured_data, ensure_ascii=False, indent=4))
        print("="*60)
        print("=== МЕТРИКИ ЭФФЕКТИВНОСТИ ===")
        print(f" Время работы ИИ-анализа: {elapsed_time:.2f} сек.")
        print(f" Надежность текстового слоя: {confidence}%")
        print("="*60 + "\n")
        
        return structured_data
        
    except Exception as e:
        print(f"❌ Ошибка на этапе ИИ-анализа: {e}")
        return None

if __name__ == "__main__":
    # По умолчанию запускаем тест на нашем цифровом PDF-счете
    default_test_file = "data/digital_invoice.pdf"
    
    # Корректируем путь, если запуск производится из папки src/
    if not os.path.exists(default_test_file) and os.path.exists("../data/digital_invoice.pdf"):
        default_test_file = "../data/digital_invoice.pdf"
        
    process_document(default_test_file)