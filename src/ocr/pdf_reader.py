import os
import fitz  # PyMuPDF
from pdf2image import convert_from_path

def extract_text_from_pdf(pdf_path, ocr_reader=None):
    """
    Универсальная функция извлечения текста из PDF.
    1. Проверяет наличие цифрового текстового слоя.
    2. Если слой найден — мгновенно извлекает текст напрямую.
    3. Если слой отсутствует (скан) — конвертирует PDF в изображение и применяет EasyOCR.
    """
    if not os.path.exists(pdf_path):
        raise FileNotFoundError(f"Файл не найден по пути: {pdf_path}")
        
    doc = fitz.open(pdf_path)
    full_text = ""
    
    # Извлекаем текст с первой страницы для проверки цифрового слоя
    first_page_text = doc[0].get_text().strip()
    
    # Если на первой странице больше 10 символов, работаем как с цифровым PDF
    if len(first_page_text) > 10:
        for page in doc:
            full_text += page.get_text() + "\n"
        doc.close()
        return full_text.strip(), 100.0
    
    doc.close()
    
    # Если это скан-PDF и текстового слоя нет
    if ocr_reader is None:
        raise ValueError("Обнаружен скан-PDF, но OCR-ридер не был передан в функцию.")
        
    try:
        # Конвертируем первую страницу PDF во временную картинку
        images = convert_from_path(pdf_path, first_page=1, last_page=1)
        temp_img_path = "temp_pipeline_page.png"
        images[0].save(temp_img_path, "PNG")
        
        # Распознаем текст с помощью EasyOCR
        ocr_result = ocr_reader.readtext(temp_img_path)
        
        # Собираем текст и рассчитываем среднюю уверенность
        full_text = "\n".join([line[1] for line in ocr_result])
        confidences = [line[2] for line in ocr_result]
        avg_confidence = (sum(confidences) / len(confidences)) * 100 if confidences else 0.0
        
        # Удаляем временную картинку за собой
        if os.path.exists(temp_img_path):
            os.remove(temp_img_path)
            
        return full_text.strip(), round(avg_confidence, 1)
        
    except Exception as e:
        raise RuntimeWarning(f"Ошибка при OCR-обработке скан-PDF: {e}")
    