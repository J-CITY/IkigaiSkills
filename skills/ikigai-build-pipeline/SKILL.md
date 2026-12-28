---
name: ikigai-build-pipeline
description: >
  Сборка и запуск IkigaiEngine. Используй для run_vs.py, CMake presets, выбора платформы и графического бэкенда, генерации reflection, ошибок линковки, CI и render-smoke.
---

# IkigaiEngine · Сборка и проверка

## Определи цель

Из корня прочитай `README.md`, `CMakePresets.json` и `cmake/EngineOptions.cmake`. Сверь платформу, конфигурацию, генератор, флаги модулей, GPU-бэкенд и каталог вывода с `CMakeCache.txt` фактической сборки. Проверь локальные пресеты через `cmake --list-presets` и `cmake --list-presets=build`. В существующем дереве сохрани выбранные пользователем параметры.

| Задача | Маршрут |
|---|---|
| Приложение | `run_vs.py` через `run.cmd` или `run.sh`. С `--build` запускается сборка после конфигурирования |
| Только библиотеки | `core-windows`, `core-linux` или `core-mac` с `IKIGAI_BUILD_APPLICATION=OFF`. Это не проверяет приложение и рендер |
| Внешняя десктопная игра | Отдельное дерево с `-DIKIGAI_GAME_PROJECT=<абсолютный путь>`. Игра получает `IKIGAI_GAME_TARGET` и предоставляет main и контент |
| Сценарии render-smoke | Отдельное дерево с `IKIGAI_BUILD_TEST_MODULE=ON`, если присутствует `testModule/smoke/render/RenderSmoke.cmake` |

## Собери приложение

Примеры PowerShell для Windows, запускай следующий шаг после успеха предыдущего. Лаунчер может подготовить зависимости и контент. При уже подготовленном окружении доступен `--skip-setup`.

```powershell
.\run.cmd run_vs.py -p win -g opengl --build -t Release
.\out\windows\Release\IkigaiEngine.exe --render-backend=opengl
```

Пример через CMake для подготовленного окружения и отдельного дерева Vulkan. Задай собственные каталоги, если эти уже заняты.

```powershell
cmake --preset windows -B build/windows-vk -DENGINE_RUNTIME_OUTPUT_DIRECTORY="$PWD/out/windows-vk" -DUSE_OPENGL=OFF -DUSE_VULKAN=ON -DIKIGAI_BUILD_TEST_MODULE=OFF
cmake --build build/windows-vk --config Release --target IkigaiEngine
```

Для Linux см. `sh ./run.sh run_vs.py -p linux -g opengl --build -t Release`, для macOS — `-p mac -g metal`. У Quest проверь выбор одного из OpenGL и Vulkan, отключённые `USE_EDITOR` и `USE_FILE_WATCHER`. Лаунчер использует `--run` для Web. При переключении платформы или генератора разделяй деревья сборки и проверь путь вывода.

## Локализуй сбой

- **Конфигурация.** Сверь первый сбой с `utils/README.md`, пресетом и фактическими SDK. Не перезаписывай рабочий кеш ради эксперимента.
- **Компиляция и линковка.** Проверь `cmake/modules/<module>.cmake` и `cmake/EngineFeatures.cmake`. При ошибке reflection проследи входной заголовок и `utils/build/IkigaiHeaderTool.py`. Правь источник и повтори генерацию штатной сборкой.
- **Запуск.** `--render-backend` выбирает скомпилированный бэкенд. При ошибке сцены проверь `--scene`, активные модули и поставку ресурсов. Сравни запуск из корня и из поставки без доступа к дереву разработки. Для состава контента см. `ikigai-build-size`.

## Отдельная проверка рендера

На Windows используй новый временный каталог задачи. Пример рассчитан на подготовленный SDL, OpenGL и capture. Флаг заменяет точку входа и меняет имя бинарника на `IkigaiRenderSmoke`. Имя цели остаётся `IkigaiEngine`.

```powershell
cmake -S . -B build/check-render -DENGINE_RUNTIME_OUTPUT_DIRECTORY="$PWD/build/check-render/bin" -DIKIGAI_BUILD_TEST_MODULE=ON -DUSE_SDL=ON -DUSE_OPENGL=ON -DUSE_CAPTURE=ON
cmake --build build/check-render --config Debug --target IkigaiEngine
ctest --test-dir build/check-render -C Debug -L render-smoke --no-tests=error --output-on-failure
```

Сверь список выполненных сцен с `RenderSmoke.cmake`. Эти проверки не покрывают Vulkan или произвольную игровую сцену. Для production сохрани `IKIGAI_BUILD_TEST_MODULE=OFF` и независимость от `testModule/` и `utils/tests/`. Удали только созданные для проверки временные файлы. В отчёте разделяй успешную компиляцию, запуск и проверенное поведение.
