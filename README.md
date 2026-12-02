# Wahre Akten Media – Video-Engine

Движок для роликов (горизонтальные 1920×1080 и вертикальные 1080×1920).

| Папка | Что |
|---|---|
| `engine/nl` | «Носферату» длинный + шорты (kopf, schreck) + шорты Хинтеркайфека |
| `engine/hk` | «Хинтеркайфек» длинный |
| `engine/nosf`, `engine/nosfH` | шорт «Dracula» (старый голос / Helmut) |
| `engine/stars3` | звёзды на фото (текущая версия) |
| `engine/gta`, `engine/gta2` | тесты в стиле GTA |
| `engine/fonts2` | шрифты (Anton, Bangers, Libre Baskerville, Roboto…) |
| `assets/` | ИИ-иллюстрации (FLUX) |
| `voices/` | готовые озвучки ElevenLabs (mp3) + тайминги слов (`cache.json`) |

Голоса ElevenLabs: Helmut Epic Trailer `g1jpii0iyvtRs8fqXsd1` (страшные истории), Tom Gloomy `xouqnknI7nCiPaJ9gwt8`, Liam `TX3LPaxmHKxFdv7VOQHJ` (звёзды).
Субтитры: вертикаль y=1360 (CapCut −800). Голову ничего не перекрывает (проверка `qa.js`).
Исходные фильмы (`nosf/src`, archive.org «Nosferatu_DVD_quality») и модели (Real-ESRGAN, Piper) в репозиторий не входят — скачиваются заново.
