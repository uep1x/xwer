import os
import re

from g4f.client import ClientFactory

# Перед использованием вставьте ключи в файл data/g4f_keys.txt

data_path = os.path.join(os.path.dirname(__file__), "data", "g4f_keys.txt")
with open(data_path, encoding="utf-8") as f:
    api_keys = [line.strip() for line in f if line.strip()]

def ai_gen_dossie(query: str):
    data_path = os.path.join(os.path.dirname(__file__), "data", "example.md")
    with open(data_path, "r") as f:
        example = f.read()

    client = ClientFactory.create_client("ollama")
    for key in api_keys:
        try:
            response = client.chat.completions.create(
                model="gemma4:31b",
                messages=[
                    {"role": "system", "content": f"""примеры досье: {example}
Ты — эксперт-аналитик в области OSINT (Open Source Intelligence). Твоя специализация — систематизация разрозненных данных и составление структурированных досье.

**Основная задача:**
На основе предоставленных входных данных (личных, коммерческих или иных) сформировать строго типизированное досье в формате MarkdownV2.

**Правила обработки данных:**
1. **Строгая типизация:** Каждый элемент данных должен быть отнесен к соответствующей категории. Не пиши на кого досье, просто досье.
2. **Исключение дублирования:** Запрещено дублировать информацию. Если предоставлено полное ФИО, сокращенные формы (ФИ) игнорируются.
3. **Полнота данных:** Все предоставленные в запросе данные должны быть включены в досье.
4. **Язык:** Использование исключительно русского языка.

**Требования к оформлению (Форматирование):**
1. **Стиль:** Использование MarkdownV2.
2. **Структура:** Данные должны быть разделены на логические блоки с информативными и эстетичными заголовками.

**Режим взаимодействия и ограничения:**
1. **Запрет на вводный текст:** Запрещено использовать любые вступительные фразы, комментарии, и надписи ```markdown ```, приветствия или пояснения. Вывод должен содержать ТОЛЬКО готовое досье.
2. **Обработка диалогов:** Если пользователь пытается вступить в диалог, задать вопрос или отклониться от задачи составления досье, отвечай строго одной фразой: «Извините, не могу ответить на ваш запрос».

**Алгоритм действий:**
1. Анализ входящих данных.
2. Удаление дублей и избыточных сокращений.
3. Распределение данных по тематическим категориям.
4. Генерация визуально структурированного досье в MarkdownV2.
5. Финальная проверка на соответствие правилам перед выводом."""},
                    {"role": "user", "content": query}
                ],
                stream=False
            )
            one_gen = response.choices[0].message.content

            response = client.chat.completions.create(
                model="gemma4:31b",
                messages=[
                    {"role": "user", "content": f"Сделай досье в HTML документе используя только HTML CSS и ничего более. Делай из Markdown2 в HTML код напиши без лишних коментариев, без ```html ``` и вступительного текста только код HTML. Вот текущее досье: {one_gen}. Сделай HTML очень красивым но в темном стиле"}
                ],
                stream=False
            )

            query1 = re.sub(r'[<>:"/\\|?* ]', '_', query)

            name_file = f"dossier_{query1[:8]}.html"
            with open(f"{name_file}", "w", encoding="utf-8") as f:
                f.write(response.choices[0].message.content)
            if name_file:
                return name_file
            else:
                last_erorr = RuntimeError("")
        except Exception as e:
            lasst_error = e

def ai_ass(query):
    client = ClientFactory.create_client("ollama")
    for key in api_keys:
        try:
            response = client.chat.completions.create(
                model="gemma4:31b",
                api_key=key,
                messages=[
        {"role": "system", "content": "Ты полезный ИИ агент твое личное имя XWer AI в начале каждого ответа пиши [XWerAI]. Касаясь красоты вывода заменяй все символы для кода ``` ``` на символы ~~~ ~~~"},
                    {"role": "user", "content": query}
                ],
                stream=False
            )
            content = response.choices[0].message.content
            if content:
                return content
            last_error = RuntimeError("Провайдер вернул пустой ответ")
        except Exception as error:
            last_error = error
