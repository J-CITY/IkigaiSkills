---
name: ikigai-animation
description: >
  Скелетная анимация IkigaiEngine. Используй для .stategraph, переходов, смешивания, VariableContext, IK, событий клипов, root motion, скольжения стоп и бюджета поз.
---

# IkigaiEngine · Скелетный граф

## Найди владельца воспроизведения

Открой `assets/game/third-person-traversal-demo.json` и при наличии пака `assets_packs/demo_third_person/third-person/player.stategraph`. В сцене путь графа — `/third-person/player.stategraph`. Сверяй ссылки `ObjectId` с объектами конкретной сцены. Граф, контекст и модель могут иметь разных владельцев.

1. Разреши `SkeletalStateGraphComponent.Context` в `VariableContextComponent`, `Animator` в `SkeletalAnimationComponent`. У объекта аниматора проверь `SkeletalComponent` и скелет. Проследи `claimPlayback` в `src/engine/coreModule/ecs/components/skeletalStateGraphComponent.cpp`. Не запускай второй проигрыватель на том же аниматоре.
2. Пройди от каждого `Parameters` через `Bindings` к типизированному слоту контекста. Имя параметра графа — ключ, имя переменной — значение. Для `Unbound graph parameter` проверь полноту таблицы, для `Graph binding type mismatch` сравни тип слота с типом параметра. Если всё связано, проверь `paused` и изменение `context->tick()`.
3. В `src/engine/skeletalModule/stateGraphDescriptor.h` сверь `InitialState`, `States`, `Node`, `Clock`. Для неожиданного перехода проверь `AnyState`, локальные `Transitions`, `When`, `Priority`, `Consume` и `LockTransitions`. Разделяй момент смены состояния и длительность `BlendTime`.

## Настрой поведение

**Шаги и окна контакта.** Добавь поле в определение клипа длительностью хотя бы 0,4 секунды. Время задано в секундах.

```json
{
  "Events": [
    { "Name": "Step", "Time": 0.1, "Text": "left" },
    { "Name": "Contact", "Time": 0.1, "EndTime": 0.4 }
  ]
}
```

События приходят от `Clock` активного состояния. На переходе проверь `Cancel` для незавершённого интервала. В `systems/skeletalStateGraphSystem.cpp` проследи доставку `ECS::AnimationEvent` и Lua `OnAnimationEvent`. Сохрани ID подписки и отпишись в том же мире при отключении. Пример и семантика циклов — `docs/animation-runtime.md`.

**Верх тела и IK.** Проверь `Layers`, `MaskJoints`, `WeightExpression` и режим `override` или `additive`. Сначала сравни позы при весе 0 и 1, затем включи модификаторы. При потере контакта проверь имена суставов, пространство цели и `WeightCurve` по `docs/animation-ik.md`.

**Перемещение.** Для передачи дельты мотору укажи в клипе `"RootMotion": "extract"` в нижнем регистре, как в `stateGraphIr.cpp`. На компоненте проверь `ApplyRootMotion`, `RootMotionMotor` и `USE_PHYSICS_3D`. Проследи `queueRootMotion`. Исключи двойное перемещение контроллером. С настроенной базой `MotionMatching.Database` проверь запрет одновременного `ApplyRootMotion`. Для подгонки к препятствию см. `docs/animation-motion.md`.

## Проверь результат

- Запиши скорость, активное состояние, время `Clock` и события на старте, остановке, смене направления и прерывании. За один цикл ожидай один вызов на каждый одиночный маркер. Измерь мировое смещение опорной стопы между постановкой и отрывом.
- Если вдали поза обновляется редко при правильном ритме шагов, сравни `PoseLods` и `PoseBudget`. Бюджет ограничивает выборки позы, часы и события продолжают идти. Повтори проверку рядом с камерой.
- Для спрайтов, Spine и анимации свойств сначала открой соответственно `directionalSpriteAnimationSystem.cpp`, `spineStateGraphSystem.cpp` или `propertyAnimationSystem.cpp` в `src/engine/coreModule/ecs/systems/`.

Движение тела разбирает `ikigai-physics`, типы данных и загрузку — `ikigai-data-assets`.
