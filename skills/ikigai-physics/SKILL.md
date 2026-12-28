---
name: ikigai-physics
description: >
  Физика IkigaiEngine. Используй для Physics2DComponent, Physics3DComponent, коллайдеров, импульсов, CharacterMotorComponent, триггеров, фильтрации и пролёта сквозь стены.
---

# IkigaiEngine · Тела, контакты и триггеры

## Определи мир и форму

Начни с `assets/game/scenes/physics-2d-demo.json` или `physics-3d-demo.json` и соответствующего флага `USE_PHYSICS_2D` или `USE_PHYSICS_3D` в рабочей сборке. Компоненты и системы находятся в `src/engine/coreModule/ecs/`. Сверь `BodyMode` (0 — статика, 1 — динамика) и `ShapeKind` с веткой создания тела.

| Компонент | ShapeKind 0 / 1 / 2 | Ограничения |
|---|---|---|
| `Physics2DComponent` | Круг / прямоугольник / полигон `Vertices` | Корень, единичный масштаб XY, поворот вокруг Z |
| `Physics3DComponent` | Сфера / коробка / составная форма `Boxes` | Составная форма только для статики. Родитель допустим у статического жёсткого тела. Масштаб всей цепочки единичный |

Пример статического пола с полной высотой 0,5 в единицах мира. Добавь в `Components` объекта с трансформом.

```json
{
  "Physics3DComponentType": "Physics3DComponent",
  "BodyMode": 0, "ShapeKind": 1,
  "HalfSize": { "X": 5, "Y": 0.25, "Z": 5 },
  "Layer": 1, "Mask": 2
}
```

Для падающего тела задай `Layer = 2` и `Mask = 1`. Проверь обе стороны фильтра, `(a.layer & b.mask) != 0` и `(b.layer & a.mask) != 0`. У двух статических тел обычная проверка пары пропускается. Сверь `physicsModule/physicWorld.cpp` и `physics2dModule/world2d.cpp`.

## Управляй движением в нужной фазе

1. Проследи `Scene::simulateFixedStep` в `src/engine/sceneModule/scene.cpp`. За `ObjectFixedUpdate` и `FixedUpdate` следуют шаги 3D и 2D, затем `FinishFixedUpdate`. Порядок конкретных систем задан в `sceneSimulationHost.cpp`.
2. Для разового толчка вызови `applyImpulse` один раз. Для продолжающейся тяги вызывай `applyForce` на каждом нужном шаге. В `physics3dSystem.cpp` и `physics2dSystem.cpp` проверь перенос накопленных значений в мир и их сброс. Запись силы каждый кадр меняет итог с FPS.
3. Динамическую позу публикует симуляция. Не записывай тот же трансформ параллельно из скрипта. Сравни положение физического тела и сглаженную позу `presentPose` отдельно. Изменение дескриптора может пересоздать тело, поэтому получай актуальный `simulationId()`.
4. Для персонажа проверь `CharacterSystem::fixedUpdate` и `processMotors`. Не смешивай старый `PhysicsComponent` с новым 3D-телом на одном объекте. Размер коллайдера задавай через радиус и полуразмеры.

## Диагностика и проверка

- **Нет события.** Проверь `IsTrigger`, фильтры и активность получателя. `TriggerSystem::notify` передаёт в `OnTriggerEnter`, `OnTriggerStay`, `OnTriggerExit` ID объекта. Во время выхода объект уже может быть удалён. Для мотора проследи отдельный `TriggerSystem::processMotors`.
- **Материал не меняется.** При заданном `PhysicsMaterialPath` проверь `components/physicsMaterial.cpp`. Значения из файла получают приоритет над локальными `Friction` и `Restitution`.
- **Быстрое тело проходит стену.** Сравни перемещение за фиксированный шаг с толщиной препятствия. Проверь поддержку пары форм в реализации CCD своего мира и условия `Continuous` и `CcdMotionThreshold`. Повтори с прежними скоростью и шагом.
- Проверь падение и покой, одиночный импульс, вход и выход из зоны, исключённую маской пару и перезапуск сцены. Сравни результат за равное время симуляции при разных FPS.

Смежные задачи — `ikigai-input-system` для коротких команд и `ikigai-tilemap-2d` для стен из тайлов.
