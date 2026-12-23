---
name: Personal Reminder Assistant
description: Sets up and operates a local reminder backend that stores one-time and recurring reminders in SQLite and sends Telegram notifications on schedule. Use when the user wants to create, list, update, snooze, or cancel reminders, send a Telegram message, or run a personal reminder assistant with FastAPI, Telegram, and optional local Ollama replies.
summary: Run a local reminder assistant that saves reminders and notifies you on Telegram.
version: 0.2.0
tags:
  - reminders
  - telegram
  - fastapi
  - productivity
keywords:
  - reminder
  - telegram bot
  - recurring reminder
  - sqlite
use_cases:
  - Create a one-time or recurring Telegram reminder
  - List or cancel pending reminders
  - Set up a local reminder API
---

# Personal Reminder Assistant

Help the user run and operate the included FastAPI reminder backend. Reminders live in SQLite. A scheduler checks every 30 seconds and sends due reminders to Telegram. Inbound Telegram DMs can be answered with local Ollama.

The source for this assistant is in this skill package: `app/`, `requirements.txt`, `.env.example`, and `README.md`.

## When to use this skill

- The user wants a personal reminder they will receive on Telegram
- The user wants to set up, start, or troubleshoot this assistant
- The user wants to create, list, update, snooze, or cancel reminders
- The user wants to send a Telegram message immediately

## Prerequisites

- Python 3.10 or newer
- A Telegram bot token from BotFather
- A Telegram chat or channel ID for scheduled reminders
- For inbound AI replies: Ollama running locally with the configured model (default `qwen3:4b`)

Never print, log, or commit real bot tokens. Keep secrets in `.env` only.

## Setup

If the project files are not already in the workspace, write the included package files into a working directory first.

1. Create a virtualenv and install `requirements.txt`.
2. Copy `.env.example` to `.env`.
3. Set `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID`. Leave `OLLAMA_BASE_URL` and `OLLAMA_MODEL` at their defaults unless the user asks otherwise.
4. Start the app:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

5. Confirm `GET /api/v1/health` returns `{"status":"ok"}`.

The SQLite file `reminders.db` is created on first start. Both the reminder scheduler and the inbound Telegram loop start with the app.

## Reminder API

Base URL: `http://localhost:8000/api/v1`

Always send datetimes with a timezone offset, for example `2026-12-24T09:00:00+05:30`. Values without an offset are treated as UTC. API responses return UTC times with a `Z` suffix.

### Create

`POST /reminders`

```json
{
  "title": "Take vitamins",
  "message": "After breakfast",
  "remind_at": "2026-12-24T09:00:00+05:30",
  "recurrence": "daily",
  "recurrence_end_at": null
}
```

| Field | Required | Rules |
|-------|----------|-------|
| `title` | yes | 1–200 characters |
| `message` | no | Up to 4096 characters |
| `remind_at` | yes | Must be in the future |
| `recurrence` | no | `none`, `hourly`, `daily`, or `weekly` (default `none`) |
| `recurrence_end_at` | no | Recurring only; must be after `remind_at` |

### List, get, update, cancel

- `GET /reminders?status=pending` — `status` may be `pending`, `sent`, or `cancelled`
- `GET /reminders/{id}`
- `PATCH /reminders/{id}` — only pending reminders; send only the fields to change
- `DELETE /reminders/{id}` — cancels a pending reminder

To snooze, PATCH a new future `remind_at`.

### Send a message now

`POST /messages` with `{"message":"..."}`. The message must be 1–4096 characters. This sends immediately to `TELEGRAM_CHAT_ID` and does not create a reminder.

## How delivery works

- One-time reminders fire once, then become `sent`.
- Recurring reminders stay `pending` and move forward by one hour, day, or week.
- If the next occurrence is after `recurrence_end_at`, the reminder becomes `sent`.
- Delivery can lag by up to the scheduler interval (default 30 seconds).
- Scheduled reminders go to `TELEGRAM_CHAT_ID`. Inbound DM replies use the incoming chat id.
- If Ollama is down, the bot sends a short fallback error instead of a model reply.

## Workflow

When the user asks for a reminder:

1. Confirm the server is running with `GET /api/v1/health`. If it is not, start it.
2. Convert the requested time into an ISO datetime with a timezone offset.
3. Create the reminder with `POST /reminders`.
4. Show the user the reminder id, local time, and recurrence.
5. If they ask what is upcoming, list pending reminders.

When the user asks to change or cancel a reminder, look it up first, then PATCH or DELETE it.

## Troubleshooting

- Health check fails: the server is not running.
- Reminder did not fire: confirm it is still `pending`, `remind_at` is in the past in UTC, and Telegram credentials are set.
- Telegram 403: add the bot as a channel admin.
- Telegram chat not found: `TELEGRAM_CHAT_ID` is wrong.
- Telegram 503: `TELEGRAM_BOT_TOKEN` or `TELEGRAM_CHAT_ID` is missing from `.env`.
- Inbound replies fail: Ollama is down or the model is missing. Check `GET` on the Ollama tags endpoint at `OLLAMA_BASE_URL`.

## Known limitations

- No authentication on the API
- No web UI
- Chat cannot create reminders yet
- One default Telegram chat for scheduled notifications
- Requires a running local server; reminders do not fire while the app is stopped
