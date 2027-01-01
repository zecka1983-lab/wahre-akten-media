# Автопилот 2–11 января 2027

Пользователь разрешил: 10 дней делать и выкладывать без него, по одному ролику каждый вечер в 18:00 (Europe/Paris) на YouTube Shorts и Facebook Reels через Metricool (blogId 6476147). TikTok он грузит сам.
Голос: ElevenLabs Helmut; если квота кончилась — бесплатный стандартный голос. Платить ни за что нельзя.

## Как делать ролик
1. Картинки: только PD (до ~1925, автор умер до 1956). Internet Archive (`/download/ID/page/nN_w1600.jpg`, curl -L), слайды Tekniska museet `arkivkopia.se-digmus-tek-TEKA0…` (Германия 1901–1910). Никаких ИИ-картинок, никакой жести (казни, пытки не показывать).
2. `tools/stories/<name>.json`: lines (8 фраз, ~950 знаков → 70–74 с), shots, cap, key, stamp, tag, credits.
3. `python3 tools/make_short.py tools/stories/<name>.json WORKDIR` (WORKDIR/up/*.jpg) → `shorts/short_<name>.mp4`.
4. Проверить кадры, закоммитить и запушить в ветку `videos` (Metricool берёт raw-ссылку GitHub).
5. Поставить в Metricool на 18:00: YouTube (type short, madeForKids false, title) + Facebook (REEL).

## Очередь тем (реальные известные немецкие истории, без войны/нацизма)
- [x] ludwig — смерть Людвига II (2 янв)
- [x] bamberg — ведьмы Бамберга, письмо Юниуса (3 янв)
- [ ] faust — настоящий доктор Фауст, Штауфен 1541
- [ ] eiserne_jungfrau — «Железная дева» Нюрнберга — подделка XIX века
- [ ] loreley — Лорелея, скала на Рейне (tag «Deutsche Sage»)
- [ ] maeuseturm — Мышиная башня в Бингене, епископ Хатто (Sage)
- [ ] erfurt — Эрфуртское падение в отхожее место 1184
- [ ] richmodis — Рихмодис из Кёльна, погребённая заживо 1357 (Sage)
- [ ] hoelderlin — Гёльдерлин, 36 лет в башне в Тюбингене
- [ ] dippel — Иоганн Конрад Диппель, замок Франкенштейн
- [ ] tanzwut — Танцевальная чума 1518
