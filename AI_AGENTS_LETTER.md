# Команде AI Agents проекта MyWave Club Box

Коллеги,

ваша задача принципиально отличается от разработки обычного приложения.

Необходимо взять уже существующие системы MyWave и доказать, что из них можно **развернуть второй независимый клуб без изменения application code**.

Сегодня примерно 60% компонентов коробки существуют, но самостоятельного deployable продукта Club Box пока нет. 

## Архитектурный контракт

Зафиксировать:

**internal booking gateway = master коммерческого бронирования катера.**

**Ruza / Club Ops = эксплуатационный контур.**

Site и Telegram — интерфейсы.

Не допускаются два независимых writer одной брони.

## Этап 1. Configuration extraction

Вынести из кода всё club-specific:

- название; 
- бренд; 
- logo; 
- цвета; 
- location; 
- boats; 
- staff; 
- prices; 
- schedules; 
- service IDs; 
- internal booking gateway; 
- Telegram; 
- legal; 
- timezone; 
- contacts; 
- season; 
- cancellation rules. 

В единый configuration contract, например `club.yaml`.

## Этап 2. Packaging repository

Создать самостоятельный deployment package:

- `START_HERE`; 
- compose; 
- `.env.example`; 
- configuration schema; 
- templates; 
- setup; 
- validate; 
- seed; 
- test; 
- launch; 
- backup; 
- restore. 

## Этап 3. Standard data pack

Новый клуб должен автоматически получать:

- Sheets/schema; 
- roles; 
- base configuration; 
- sample data; 
- smoke fixtures. 

## Этап 4. Provisioning

Автоматизировать насколько возможно:

- domain; 
- SSL; 
- bot; 
- credentials; 
- internal booking gateway; 
- Sheets; 
- Site; 
- Club Ops. 

## Этап 5. Fresh Club B

Создать фиктивный второй клуб.

Критерий:

**ZERO CODE CHANGES.**

Только configuration.

## Этап 6. External pilot

Настоящий сторонний клуб.

7 дней реальной эксплуатации.

## 100%

Club Box завершён только когда существует хотя бы один настоящий внешний клуб Powered by MyWave, который работает на том же codebase и не требует разработчика для ежедневной эксплуатации. Именно такой DoD зафиксирован в аудите. 

Не включать Boat Guard AI, face recognition и сложный AI-manager в критический путь Club Box v1.
