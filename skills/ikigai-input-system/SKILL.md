---
name: ikigai-input-system
description: >
  Ввод в IkigaiEngine. Используй для .input, InputActions, InputComponent, геймпада, смены раскладки, перехвата UI и пропущенных или повторных нажатий.
---

# IkigaiEngine · Ввод и действия

## Найди получателя

Проследи конкретную кнопку до потребителя. `coreModule/ecs/components/thirdPersonController.cpp` читает клавиши и мышь непосредственно через `InputManager`. Изменение `assets/engine/Configs/input.input` само по себе такие вызовы не затронет. Для переназначаемой команды проведи её через `InputActions` и убери двойную обработку этой команды при миграции.

В `src/engine/windowModule/inputManager/` сверяй схему с `inputActions.h`, разрешение путей с `inputControlPath.cpp`, а обработку состояний с `inputActions.cpp`. Образцы в карте `Player` — кнопка `Jump` и вектор `Move` с `2DVector` и мёртвой зоной стика.

## Добавь действие

Пример элемента `actions` для карты игрока. Проверь конфликт клавиши с существующим управлением.

```json
{
  "name": "Dash",
  "type": "Button",
  "bindings": [{ "path": "<Keyboard>/f", "interaction": "Press" }]
}
```

1. Проверь путь через `ResolveBinding`. При построении таблицы неразрешённая привязка может быть пропущена, хотя само действие имеет ID.
2. При загрузке получи `actions.findActionId("Dash")`, сравни с `INPUT_SYSTEM::InvalidActionId`. Ноль допустим. Таблица ищет по имени без префикса карты. Для одноимённых команд перебирай `getActionIds(mapName)` и сравнивай `getActionName(id)`. После смены конфигурации разреши ID заново.
3. Для оси читай `readValue2(moveId)`, для удержания `isPressed(id)`. Для событий компонента задай `MapName` и `setActionCallback`. В `coreModule/ecs/systems/inputSystem.cpp` проверь фазы `Started`, `Performed`, `Canceled`. Не выполняй одну команду одновременно из опроса и callback.

## Передай нажатие в симуляцию

В `src/engine/coreModule/core/app.cpp` цикл фиксированных шагов предшествует `beginInputFrame → prepareMaps → resolve → simulateFrame`. В кадровом обработчике сохрани фронт на владельце команды. В фиксированном обработчике забери его один раз.

```cpp
// Update, dashPending — поле экземпляра с начальным значением false
dashPending |= actions.wasPressedThisFrame(dashId);

// FixedUpdate, <utility>
if (std::exchange(dashPending, false)) {
    // Передать команду мотору
}
```

Флаг объединяет несколько нажатий между шагами. Если важна последовательность, используй очередь. При выходе из игрового режима сбрось ожидающие команды.

## Диагностика и проверка

- Меню пропускает ввод. `prepareMaps` начинает с `assetEnabled` и дополнительно активирует карты активных `InputComponent`. Проверь оба источника, захват клавиатуры в редакторе и прямые чтения мыши. Отключение одной карты может оказаться недостаточным.
- Переназначение исчезает. Сверь тройку карта, действие, индекс привязки в `rebindBinding`. Проверь `SaveInputBindingOverrides` и `LoadInputBindingOverrides` в `coreModule/core/inputActionStorage.cpp` на тестовом профиле. Перестановка элементов массива меняет смысл индекса.
- Проверь короткое нажатие, удержание, отпускание, потерю фокуса и возврат из меню. Сопоставь число команд с фронтами при нуле и нескольких шагах за кадр. Отдельно отметь, какие устройства проверены физически.

Для потребителя команды см. `ikigai-physics`. Для выбора схемы управления см. `input-systems`.
