# Пайплайн

## Дефект 1. Відсутність checkout у lint

### Що було не так

Job lint не містив кроку actions/checkout.
Ранер не отримував файли репозиторію перед запуском
make lint.

### Як побачив

Під час аналізу початкового ci.yml виявив, що job lint
починається з налаштування Python, на відміну від
job test і build.

Без checkout команда make lint не має доступу до Makefile.

### Як полагодив

Додав actions/checkout@v7 перед налаштуванням Python.

Коміт: ad09b69.

## Дефект 2. CI не запускався на pull request

### Що було не так

У секції on був лише push до гілки main.
Pull request не запускав lint, test і build.

### Як побачив

Після створення PR #22 відображалися лише mutants
і course-check. Основні перевірки CI були відсутні.

### Як полагодив

Додав тригер pull_request до ci.yml.

Коміт: ad09b69.

Успішний прогін після виправлення:
https://github.com/Sque1ze/department-helpdesk/actions/runs/49324744709

## Дефект 3. Ігнорування падіння тестів

### Що було не так

У job test було встановлено continue-on-error: true.
Через це падіння pytest не робило job червоним.

### Як побачив

Навмисно змінив очікуваний HTTP-статус із 404 на 200
у власному інтеграційному тесті.

Локально отримав 1 failed, 60 passed.

У GitHub Actions job test залишився зеленим,
хоча build завершився помилкою.

Демонстраційний коміт: fb1864e.

Прогін:
https://github.com/Sque1ze/department-helpdesk/actions/runs/49325084594

### Як полагодив

Повернув правильний тест та видалив continue-on-error.
Тепер помилка pytest призводить до падіння job test.

## Мутаційне тестування

Додано 38 тестових сценаріїв для calculate_order_total
та 4 інтеграційні тести API.

Загальна кількість тестів: 61.

Публічні мутанти: 4 з 4 спіймано.

Звіт:
https://github.com/Sque1ze/department-helpdesk/actions/runs/49323980781

AI: ChatGPT допоміг проаналізувати конфігурацію CI,
підготувати тести та оформити документацію.
