# Ya Music Experiments

Исследовательские прототипы для Яндекс Станции Мини 3 (Bergamot).

Цель: независимый компактный музыкальный клиент с поиском, избранным, персональными рекомендациями и воспроизведением разрешённого контента. В перспективе — нативный Rust-демон и голосовой интерфейс штатной Алисы. Без подмены TLS, без обязательного ноутбука при эксплуатации.

## Этапы

1. Воспроизводимый статический анализ APK/APKM (инвентаризация, хеши, сравнение нативных библиотек).
2. Python-проба доступных аккаунту функций музыкального сервиса.
3. Rust-прототип и тест воспроизведения на устройстве.
4. Голосовой интерфейс, аудиофокус, устойчивость после перезагрузки.

## APK inventory

Python 3.10+, без сторонних зависимостей.

```powershell
python tools/apk_inventory.py "original.apkm" "modified.apk" --output inventory.json
python -m unittest discover -s tests -v
```

Отчёт не содержит APK, декомпилированный код, токены или персональные данные. Оригинальный APKM сравнивается по base.apk; библиотеки дополнительно сравниваются по всем split APK.

Исследование не предполагает обхода серверных прав доступа или извлечения учетных данных. Проверки сетевого клиента проводятся только с авторизованным аккаунтом; отсутствие доступа фиксируется как результат, а не исправляется подменой идентификаторов.

- [Первоначальные результаты](docs/apk-research.md)

## Station capability probe

- [Read-only SSH diagnostic](docs/station-probe.md)

## Native local MP3 test

- [Build and test on Station](docs/station-player.md)

## Voice coexistence / Quasar introspection

- [Read-only D-Bus diagnostic](docs/quasar-probe.md)

## Current research checkpoint

- [Confirmed device results and remaining playback decision](docs/research-checkpoint.md)

## Nyandex source review

- [Version-pinned source audit and Station architecture](docs/nyandex-source-audit.md)
