---
name: ikigai-navmesh
description: >
  Навигация NPC в IkigaiEngine. Используй для NavMeshComponent, VoxelGrid, FollowPath, MoveTo, динамических препятствий, застрявших агентов и маршрутов полёта.
---

# IkigaiEngine · Маршруты и движение NPC

## Выбери пространство поиска

Проверь `USE_AI` и `src/engine/aiModule/README.md`. В `src/engine/coreModule/ecs/systems/behaviorTreeSystem.cpp` проследи фиксированный шаг от `NavigationSystem::update` через восприятие до `SteeringSystem::update`. Сцена поддерживает один активный `NavMeshComponent`. Второй приводит к исключению.

| Задача | Настройка в `components/navMeshComponent.cpp` |
|---|---|
| Плоская площадка | `Surface` с `Size.X` и `Size.Z` без геометрии создаёт два треугольника |
| Склоны и этажи | Задай локальные `Vertices` и тройки индексов `Indices` с отсчётом от нуля. Проверь общее ребро в мировых координатах, `MaxSlope` в градусах и допуск по Y в `Projection` |
| Полёт | `Volume` создаёт `AI::VoxelGrid` вокруг позиции. Укажи мировые `Size` и `CellSize` без треугольников. Поворот и масштаб владельца не меняют размеры объёма |

Визуальная модель сама не создаёт навигацию. Для поверхности оставь запас до внешних краёв под радиус агента. При вырезании препятствий учитываются `Radius` и `Height`. Для разных размеров агентов проверь ширину самого узкого прохода.

## Проведи агента через дверь

На отдельном объекте с трансформом задай препятствие. Для прозрачной двери независимо настрой обзор.

```json
{
  "NavObstacleComponentType": "NavObstacleComponent",
  "Size": { "X": 2, "Y": 3, "Z": 0.4 },
  "Offset": { "X": 0, "Y": 1.5, "Z": 0 },
  "BlocksPath": true, "BlocksSight": false
}
```

1. На агенте выбери `SteeringComponent` с `Mode = FollowPath`. По умолчанию стоит `Arrive`, он движется напрямую. Проверь источник цели в `steeringSystem.cpp`. `setGoal` переопределяет слежение через `UsePerception` или `TargetId`.
2. Выбери владельца перемещения. `Transform` подходит корневому объекту без физики, `Motor` передаёт горизонтальное движение в `CharacterMotorComponent` при включённой 3D-физике. `Manual` оставляет применение скорости игровому коду. Для объёма используй `Transform` или `Manual`.
3. В дереве поведения различай `MoveTo` и `MoveDirectlyTo`. Проверь используемый `PathQuery` в `aiModule/tasks/builtinTasks.cpp`. Не отправляй команды мотору из двух контроллеров сразу.

## Локализуй остановку

- Нет `frame.query` — проверь активность поверхности и наличие трансформа. Нет результата `findPath(from, to)` — проверь проекцию обоих концов, связность и мировые границы блокировщиков. Одного совпадения вершин недостаточно.
- Есть путь, скорость нулевая — проверь `Drive`, `active`, `reached`, `Tolerance` и наличие цели. В `aiModule/steering.cpp` метод `PathFollower::next` хранит путь и учитывает `revision()`. Ежекадровый поиск в скрипте продублирует работу.
- Проверь закрытый проход без обхода, открытие и повторное закрытие. Сопоставь ревизию, путевые точки, действительное движение и остановку в пределах допуска. Для проверки с установленным паком `demo_navigation` используй `--scene=scenes/navigation-gate.json` и `--scene=scenes/navigation-flight.json`.

Для клеточной 2D-карты см. `ikigai-tilemap-2d`, для логики выбора цели — `ai-behavior-trees-utility-ai`.
