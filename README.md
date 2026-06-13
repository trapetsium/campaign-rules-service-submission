# Campaign Rules Service

Тестовое задание: сервис управления рекламными кампаниями с rules engine на FastAPI.

## Что реализовано

### Кампании
- `POST /campaigns` — создать кампанию
- `GET /campaigns` — список кампаний
- `GET /campaigns/{campaign_id}` — получить кампанию
- `PATCH /campaigns/{campaign_id}` — частично обновить кампанию
- `DELETE /campaigns/{campaign_id}` — удалить кампанию

### Расписание
- `GET /campaigns/{campaign_id}/schedule` — получить расписание
- `PUT /campaigns/{campaign_id}/schedule` — заменить расписание
- `DELETE /campaigns/{campaign_id}/schedule` — удалить расписание

### Вычисление правил
- `POST /campaigns/{campaign_id}/evaluate` — вычислить target_status одной кампании
- `POST /campaigns/evaluate-all` — вычислить target_status всех кампаний
- `GET /campaigns/{campaign_id}/evaluation-history` — история вычислений

## Бизнес-правила

Порядок проверки правил:
1. `management_disabled`
2. `schedule`
3. `low_stock`
4. `budget_exceeded`

Если ни одно правило не сработало, `target_status = active`.

## Архитектура rules engine

Движок правил построен как набор отдельных компонентов с единым интерфейсом.

Каждое правило вынесено в отдельный класс:
- `ManagedDisabledRule`
- `ScheduleRule`
- `LowStockRule`
- `BudgetExceededRule`

`RuleEngine` принимает список правил, проверяет их строго по порядку и возвращает результат первого сработавшего правила.  
Такой подход упрощает расширение логики и позволяет тестировать правила изолированно, без БД.

## Технологии
- Python 3.13
- FastAPI
- SQLAlchemy 2.0
- Pydantic v2
- pytest
- SQLite для локальной разработки

## Структура проекта

```text
app/
  api/
    campaigns.py
  core/
    config.py
    db.py
    deps.py
  models/
    campaign.py
    schedule.py
    evaluation_log.py
    enums.py
  rules/
    base.py
    managed.py
    schedule.py
    low_stock.py
    budget.py
    engine.py
  schemas/
    campaign.py
    campaign_api.py
    schedule_api.py
    evaluation_api.py
  services/
    evaluator.py

tests/
  unit/
    test_rules.py


Как запустить!

py -3.13 -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m pytest tests/unit -q
uvicorn app.main:app --host 127.0.0.1 --port 8010

Swagger - http://127.0.0.1:8010/docs