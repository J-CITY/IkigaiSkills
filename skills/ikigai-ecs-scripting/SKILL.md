---
name: ikigai-ecs-scripting
description: >
  Игры, демосцены и прототипы IkigaiEngine на готовых компонентах, Lua и IkigaiScript. Для согласованных изменений движка охватывает ECS, регистрацию и жизненный цикл компонентов.
---

# IkigaiEngine · Игровая логика и ECS

## Игра, демосцена или прототип

1. Найди близкую сцену в `assets/game` или `assets_packs`. Собери объекты из готовых компонентов и префабов. Настройки храни в ресурсах, поведение и правила игры опиши через [Lua или IkigaiScript](references/scripts.md).
2. Для каждой нужной операции проверь флаги сборки, общую регистрацию в `src/engine/coreModule/scripting/scriptApiRegistry.cpp`, файлы `scriptApi*.cpp`, метаданные `ScriptName` и привязки выбранного языка. Наличие C++ сервиса в движке ещё не даёт скриптам доступ к нему.
3. Если конкретная операция недоступна, покажи владельцу, что проверено, какую часть игры это блокирует и какой минимальный общий API можно добавить. Дождись решения до изменений C++, биндингов, точки входа или сборки. Передавай это ограничение исполнителям до разделения задачи.
4. Проверь запуск сцены в обычной сборке. Для демо не создавай отдельные нативные компоненты, собственный режим запуска или дублирующие системы.

## Согласованная работа над движком

### Выбери точку интеграции

Сначала найди действующий объект в сцене и того, кто вызывает его код. Для основ ECS см. `src/EcsDemo.h`, для отражения типов — `src/ReflectionDemo.h`. Интеграцию со сценой сверяй с `src/engine/coreModule/ecs/`.

| Задача | С чего начать |
|---|---|
| Состояние объекта и обработка набора компонентов | `components/directionalSpriteAnimationComponent.h` и `systems/directionalSpriteAnimationSystem.cpp` |
| Обработка сцены на определённой фазе | `sceneSimulationHost.cpp` и `src/engine/sceneModule/scene.cpp` |
| Поведение из файла на объекте | [Lua и IkigaiScript](references/scripts.md) |
| Явно запрошенная нативная интеграция отдельной десктопной игры | `GameModule` в `src/engine/coreModule/core/platformStartup.h`. Подключи системы через `game.registerSystems`. `game.update` вызывается из `App::preUpdate` до симуляции кадра |

### Добавь компонент, который переживёт сохранение

1. Раздели данные компонента и код системы по файлам. Для сценового типа проверь `ComponentBase`, `Descriptor`, конструкторы с владельцем и с дескриптором, `getDescriptor()`, `GetComponentName<T>()` и `GetType<T>()`. Для ручной схемы serdepp см. `components/navObstacleComponent.h`, для генерируемой — `components/inputComponent.h`.
2. Зарегистрируй тип один раз в его `.cpp`. Пример из `navObstacleComponent.cpp` внутри `IKIGAI::ECS` при включённом AI.

```cpp
namespace {
[[maybe_unused]] const bool registered = ComponentCatalog::enroll<NavObstacleComponent>();
}
```

3. Проверь `componentCatalog.h`. Регистрация связывает хранилище, создание, чтение, запись, ссылки и reflection. `applyStorage` вызывается при создании мира в `coreModule/core/core.cpp`. Добавь исходники в `cmake/modules/coreModule.cmake` и проверь условия `cmake/EngineFeatures.cmake`. Если тип не найден, проверь попадание единицы трансляции в конечную цель.
4. Для компонента с ресурсами или изменением схемы открой `ikigai-data-assets`. Поле дескриптора и отображение в инспекторе проверяй отдельно.

### Назначь систему и фазу

- Для обычной `ECS::System` задай `mName`, `setPhases` и реальные множества `mReads` и `mWrites`. Объяви доступ ко всем затрагиваемым компонентам, чтобы планировщик видел конфликты. Проверь `registerSystem` в `core.cpp` либо регистрацию внешней игры.
- Для зависимых операций со сценой используй `RegisterSceneSystem` и `registerAfter` по образцу `sceneSimulationHost.cpp`. Бери сцену из `ScenePhaseContext`. Мир может быть общим у нескольких сцен.
- `Scene::simulateFixedStep` запускает `ObjectFixedUpdate`, `FixedUpdate`, доступные шаги физики и `FinishFixedUpdate`. `Scene::simulateFrame` начинает с `Update`, затем выполняет обновления объектов и поздние фазы. Время `dt.count()` дано в секундах. У `LogicComponent` уже есть вызовы из жизненного цикла объекта.
- Для структурных изменений при обходе ECS используй выданный `CommandBuffer`. В `src/engine/ecsModule/commandBuffer.h` результат `createEntity()` действителен только в записывающем буфере. Для объекта сцены сохрани её механизм владения и иерархии. Для отложенных обработчиков см. `attachFileWatch` в `ikigaiScriptComponent.cpp` с повторным разрешением handle.

### Проверь

Загрузи объект с двумя разными наборами настроек, проверь независимость экземпляров и число вызовов за шаг. Отключи один, удали его во время работы, перезагрузи сцену. Проверь отсутствие повторных подписок и сохранение настроек. Для изменённых C++ файлов примени `clang-format --style=file`. Сборку и границы тестового модуля см. в `ikigai-build-pipeline`.
