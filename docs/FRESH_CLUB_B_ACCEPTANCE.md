# Fresh Club B — Acceptance Test

Главный критерий:

# ZERO CODE CHANGES

Только configuration.

## Precondition

- чистый environment;
- новый `club.yaml`;
- новые credentials;
- новый Spreadsheet / data namespace;
- новый Telegram bot;
- отдельный internal booking gateway mapping;
- новый domain/subdomain.

## PASS checklist

- [ ] validate config PASS
- [ ] setup PASS
- [ ] seed PASS
- [ ] Site opens
- [ ] branding соответствует Club B
- [ ] services/prices соответствуют Club B
- [ ] internal booking gateway slots читаются
- [ ] booking создаётся
- [ ] Telegram booking создаётся через тот же gateway
- [ ] cancel работает
- [ ] reschedule работает
- [ ] booking появляется в Club Ops
- [ ] check-in работает
- [ ] ready → in_progress → done работает
- [ ] pilot queue работает
- [ ] KPI обновляется
- [ ] audit сохраняется
- [ ] backup создаётся
- [ ] restore PASS
- [ ] application code diff после запуска = 0

## Final evidence

Сохранить:
- commit/tag;
- sanitized config;
- smoke logs;
- screenshots;
- booking IDs;
- restore proof;
- `git diff --exit-code` evidence.
