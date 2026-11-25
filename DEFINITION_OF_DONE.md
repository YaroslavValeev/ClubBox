# Definition of Done — MyWave Club Box v1.0

Club Box завершён как версия 1.0 только если одновременно выполнены все условия:

- [ ] существует самостоятельный deployable package;
- [ ] новый клуб запускается без изменения application code;
- [ ] все club-specific данные задаются configuration;
- [ ] internal booking gateway является каноном коммерческой брони катера;
- [ ] внешний CRM-adapter не обязателен для v1 (резерв, OFF by default);
- [ ] Ruza / Club Ops является эксплуатационным контуром;
- [ ] Site и Telegram работают как интерфейсы через согласованный gateway;
- [ ] нет двух независимых writer одной брони;
- [ ] работает fresh deployment на фиктивный Club B;
- [ ] Fresh Club B запущен с **ZERO CODE CHANGES**;
- [ ] есть автоматическая инициализация standard data pack;
- [ ] есть setup / validate / seed / test / launch;
- [ ] есть backup;
- [ ] restore реально проверен;
- [ ] smoke suite проходит полностью;
- [ ] новый клуб может быть запущен по `START_HERE.md`;
- [ ] ежедневная эксплуатация не требует разработчика;
- [ ] существует хотя бы один настоящий внешний клуб Powered by MyWave;
- [ ] внешний клуб работает на том же codebase;
- [ ] внешний клуб прошёл 7 дней реальной эксплуатации;
- [ ] P0 blockers после pilot = 0.

## Не являются частью DoD v1

- Boat Guard AI;
- face recognition;
- сложный AI-manager;
- **полный Site MyWave** (gym, camp, safari, coaching, competitions и др.) — см. `docs/CLUB_BOX_PRODUCT_SCOPE.md`;
- **обязательный deploy Ruza** для внешнего клуба (Ruza = Owner internal ops, optional в пакете).
