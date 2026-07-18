import requests
import json

def extract_entities_with_llm(text, model_name="qwen2.5:3b"):
    """
    Отправляет распознанный текст в локальную LLM Qwen через Ollama API.
    Форматирует результат в строгую схему JSON.
    """
    url = "http://localhost:11434/api/generate"
    
    prompt = f"""
    Ты — профессиональный ИИ-ассистент для распознавания и структурирования российских бухгалтерских документов.
    Твоя задача — извлечь реквизиты из предоставленного текста.

    Правила извлечения:
    - "doc_type": тип документа. Может принимать значения: "invoice" (счет), "act" (акт), "waybill" (накладная) или "unknown".
    - "doc_number": номер документа (строка). 
      *ВАЖНО:* Если перед числом идет пробел или спецсимвол после слов "СЧЕТ", "СЧЕТ НА ОПЛАТУ", "СЧЕТ-ФАКТУРА" или "АКТ" — считай это число номером документа (например, "СЧЕТ НА ОПЛАТУ 901" означает номер "901"). Очищай номер от мусора вроде "Ng", "No", "№".
    - "date": дата документа в формате ДД.ММ.ГГГГ.
    - "supplier": официальное название поставщика/получателя (например, ООО "РОМАШКА").
    - "inn": ИНН организации (строка из 10 или 12 цифр).
    - "kpp": КПП организации (строка из 9 цифр).
    - "total_amount": итоговая сумма к оплате. Верни строго как ЧИСЛО (integer или float), очистив от пробелов и валюты.
    - "currency": валюта документа. По умолчанию "RUB".

    Верни строго валидный JSON. Не пиши никакого текста, кроме JSON. Не используй разметку markdown (не пиши ```json ... ```).

    Текст документа для анализа:
    \"\"\"
    {text}
    \"\"\"
    """
    
    payload = {
        "model": model_name,
        "prompt": prompt,
        "stream": False,
        "format": "json",
        "options": {
            "temperature": 0  # Нулевая температура гарантирует точность и исключает фантазии ИИ
        }
    }
    
    try:
        response = requests.post(url, json=payload, timeout=120)
        response.raise_for_status()
        
        result_text = response.json()["response"]
        return json.loads(result_text)
    except requests.exceptions.ConnectionError:
        raise ConnectionError("Не удалось подключиться к Ollama. Убедитесь, что приложение Ollama запущено.")
    except Exception as e:
        raise RuntimeError(f"Ошибка при запросе к LLM: {e}")