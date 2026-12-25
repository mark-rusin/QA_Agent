# Требования (замаскированный вход)

> RUN_ID: `20261225T105725Z-clinic-scheduling`
> Источник: `raw_text` (inline-текст, переданный человеком; страница Confluence не использовалась)
> Замаскировано: 2026-12-25T10:58:00Z

---

# Спецификация: сервис записи на приём Clinic Scheduling

## 1. Назначение и границы
Сервис `scheduling-service` предоставляет REST API для записи пациентов к врачам. Аутентификация: OAuth 2.0 Bearer JWT (RS256). Роли: PATIENT и DOCTOR.

## 2. Функциональные требования
- **REQ-APPT-01:** Пациент с ролью PATIENT может создать запись на свободный слот врача. Статус созданной записи: ACTIVE.
- **REQ-APPT-02:** На один слот допускается только одна активная запись; повторная запись возвращает 409 Conflict.
- **REQ-APPT-03:** Пациент может отменить свою запись не позднее чем за 2 часа до начала приёма; при отмене менее чем за 2 часа возвращается 400 Bad Request.
- **REQ-SLOT-01:** Врач с ролью DOCTOR создаёт слоты длительностью 30 минут в интервале 08:00–18:00; иные параметры возвращают 400 Bad Request.

## 3. REST API
### 3.1 `POST /api/v1/appointments`
- Авторизация: Bearer JWT, роль PATIENT.
- Body: `{"slotId": "<uuid>", "patientId": "<uuid>"}`.
- Ответы: `201 Created`, `400 Bad Request`, `401 Unauthorized`, `403 Forbidden`, `409 Conflict`.

### 3.2 `POST /api/v1/appointments/{appointmentId}/cancel`
- Авторизация: Bearer JWT, роль PATIENT (своя запись).
- Ответы: `200 OK`, `400 Bad Request`, `401 Unauthorized`, `403 Forbidden`, `404 Not Found`.

### 3.3 `POST /api/v1/slots`
- Авторизация: Bearer JWT, роль DOCTOR.
- Body: `{"startsAt": "<ISO-8601>", "durationMinutes": 30}`.
- Ответы: `201 Created`, `400 Bad Request`, `401 Unauthorized`, `403 Forbidden`.

## 4. Тестовые учётные данные стенда
```json
{
  "email": "***",
  "password": "***",
  "access_token": "***",
  "api_key": "***"
}
```

## Журнал маскирования

| Поле / категория | Что заменено | Замена |
|---|---|---|
| `email` | адрес учётной записи стенда (домен вне синтетических example.com/org/net) | `***` |
| `password` | пароль учётной записи стенда | `***` |
| `access_token` | JWT access token (Bearer) | `***` |
| `api_key` | API-ключ стенда | `***` |

Значения не сохранялись ни в одном артефакте и не передавались субагентам. Структура полей и раздел § 4 сохранены.
