import re


def extract_keywords(title: str, min_length: int = 4) -> set[str]:
    """
    Разделяет заголовок на слова в нижнем регистре,
    исключая знаки препинания и слова короче min_length символов.
    """
    if not title:
        return set()
    # Извлекаем только буквенно-цифровые последовательности (без знаков препинания)
    words = re.findall(r'\w+', title.lower())
    return {word for word in words if len(word) >= min_length}


def find_related_entries(current_entry, all_entries, limit: int = 3, min_length: int = 4) -> list[dict]:
    """
    Находит до `limit` похожих публикаций по числу общих слов в заголовке.
    Текущая статья исключается. При равном числе совпадений первыми идут более новые статьи.
    """
    current_keywords = extract_keywords(current_entry['title'], min_length=min_length)
    if not current_keywords:
        return []

    scored_entries = []
    for entry in all_entries:
        # Исключаем текущую статью
        if entry['id'] == current_entry['id']:
            continue

        entry_keywords = extract_keywords(entry['title'], min_length=min_length)
        common_words = current_keywords & entry_keywords
        matches_count = len(common_words)

        if matches_count > 0:
            scored_entries.append({
                'id': entry['id'],
                'title': entry['title'],
                'text': entry['text'],
                'created_at': entry['created_at'],
                'matches': matches_count,
            })

    # Сортируем: 1) по убыванию совпадений, 2) по убыванию даты создания, 3) по убыванию id (если дата до секунды совпала)
    scored_entries.sort(
        key=lambda item: (item['matches'], item['created_at'], item['id']),
        reverse=True
    )

    return scored_entries[:limit]
