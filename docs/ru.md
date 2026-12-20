# От фронта к экономике

**Кирилл Гарькавцев** · Две рабочие статьи об экономике России в 2022–2025 годах  
[English](../README.md) · [Как повторить расчёты](replication.md) · [Обе ссылки для BibTeX](papers.bib)

Первая работа сопоставляет изменение контроля над территорией Украины с инфляцией в следующем месяце. Вторая исследует, насколько оценка восстановления экономики зависит от прогноза, с которым мы сравниваем фактическую динамику.

| Статья | Текст и исходники | Проверка |
| :--- | :--- | :--- |
| **01 From Battlefield to Economy**<br>Изменения на фронте и инфляция в России и Москве | [PDF](../from-battlefield-to-economy/paper/From_Battlefield_to_Economy.pdf) · [Word](../from-battlefield-to-economy/paper/From_Battlefield_to_Economy.docx) · [LaTeX](../from-battlefield-to-economy/paper/LaTeX.zip) | [Методика](../from-battlefield-to-economy/README.md) · [Таблицы](../from-battlefield-to-economy/paper/README.md) · [Оценки](../from-battlefield-to-economy/results/estimates.csv) |
| **02 Better Russia**<br>Потребительские цены и реальный ВВП в сравнении с прогнозами | [PDF](../better-russia/paper/Better_Russia_v0.2.pdf) · [LaTeX](../better-russia/paper/Better_Russia_v0.2_LaTeX.zip) | [Результаты](../better-russia/README.md) · [Модели](../better-russia/code/models.R) · [Таблицы](../better-russia/paper/README.md) |

## Как проверить выводы

| Вопрос | Результат | Статья | Данные | Расчёт |
| --- | --- | --- | --- | --- |
| Есть ли устойчивая связь изменений на фронте с инфляцией через месяц? | Устойчивой связи не обнаружено. Оба диагностических интервала включают ноль. | [Статья 1, с. 3–4](../from-battlefield-to-economy/paper/From_Battlefield_to_Economy.pdf) | [Россия](../from-battlefield-to-economy/baseline/reference.json#L33-L61) · [Москва](../from-battlefield-to-economy/baseline/reference.json#L3-L31) | [Код](../from-battlefield-to-economy/baseline/reproduce.py#L101-L114) |
| Почему важен апрель 2022 года? | Из 44 пар только исключение апреля–мая меняет знак обеих оценок. В основном расчёте сохранены все пары. | [Статья 1, с. 3](../from-battlefield-to-economy/paper/From_Battlefield_to_Economy.pdf) | [beta / drop_first](../from-battlefield-to-economy/baseline/reference.json#L3-L61) | [Код](../from-battlefield-to-economy/baseline/reproduce.py#L124-L147) |
| Восстановился ли реальный ВВП? | В 2023 году ВВП превысил уровень 2021 года на 2,57%, но остался ниже всех четырёх прогнозов с общей базой 2021 года. | [Табл. 2, с. 5](../better-russia/paper/README.md#table-2) | [GDP](../better-russia/results/statistics.json#L44-L50) · [Отношения](../better-russia/results/statistics.json#L489-L519) | [Код](../better-russia/code/tables.py#L29-L33) |
| Почему меняется знак отклонения ВВП? | ВВП за 2025 год на 8,00% ниже прогноза Хьюбера при обучении с 1999 года и на 5,30% выше при обучении с 2014-го. | [Табл. 6, с. 8](../better-russia/paper/README.md#table-6) | [1999](../better-russia/results/statistics.json#L522-L527) · [2014](../better-russia/results/statistics.json#L549-L554) | [Код](../better-russia/code/tables.py#L58-L60) |
| Насколько необычны ошибки прогноза цен в 2025 году? | У сезонной медианы все семь прошлых ошибок были меньше, у Ridge шесть из семи были не меньше. Сравниваем модули логарифмических ошибок при исходной базе. | [Табл. 5, с. 7](../better-russia/paper/README.md#table-5) | [Прошлые ошибки](../better-russia/results/statistics.json#L51-L376) | [Код](../better-russia/code/tables.py#L39-L43) |

При общей базе 2021 года [цены в декабре 2025 года](../better-russia/paper/README.md#table-1) превысили все четыре прогноза на 2,48–16,28%. Годовой ВВП превысил два из четырёх прогнозов. Эти сравнения не позволяют оценить причинный ущерб от войны.

[Модели, единицы и статусы](../docs/models.md) · [Все семь таблиц Better Russia](../better-russia/paper/README.md)

## Проверка за один запуск

Выполняйте все команды из общей папки, где рядом лежат `verify.py`, `from-battlefield-to-economy/` и `better-russia/`. Достаточно Python 3.11 или новее. Интернет и дополнительные библиотеки для обычной проверки не требуются.

```sh
python3 -I -S -B verify.py
```

В Windows с установленным Python Launcher используйте `py -3 -I -S -B verify.py`. Если Python доступен через PATH, подойдёт `python -I -S -B verify.py`. Та же замена `python3` на `py -3` или `python` действует и для остальных команд.

В конце появится `REPLICATION SUMMARY` с оценками для России и Москвы и сравнениями цен и ВВП с прогнозами. Последняя строка успешной проверки начинается с `PASS`. Добавьте `--tables` для подробного вывода. Объём проверок одинаков.

- **Первая статья.** Повторно оцениваются 152 из 212 контрастов в 140 уравнениях. Контраст здесь означает коэффициент или сумму коэффициентов. Также сверяются 54 строки в Word и LaTeX. Для девяти контрастов нужны [дополнительные файлы](../from-battlefield-to-economy/ACCESS.csv), для 51 нужен архив.
- **Вторая статья.** По сохранённым сводным величинам пересчитываются 32 строки семи таблиц. Для обучения моделей нужны R и [17 подготовленных файлов](../better-russia/inputs.csv). После полного запуска личного архива укажите общую папку с `input` и `results` в команде `python3 -I -S -B better-russia/refit.py "/путь/к/папке"`.

[Команды для каждой статьи](replication.md) выполняются из той же общей папки. [Все материалы первой работы](../from-battlefield-to-economy/README.md) находятся в её папке. Для перепроверки сохраните идентификатор коммита и укажите, какие дополнительные данные использовались.

Это отдельная закрытая копия для рецензирования. [Условия использования](../RIGHTS.md) описывают проект лицензий для возможной публикации. Публичные лицензии на эту копию пока не предоставлены. [Лицензии первой работы](../from-battlefield-to-economy/RIGHTS.md) относятся только к ней. У [сторонних источников](../from-battlefield-to-economy/DATA_RIGHTS.md) и [Better Russia](../better-russia/RIGHTS.md) отдельные условия. Личные архивы, дополнительные данные и рабочие копии документов храните вне репозитория.
