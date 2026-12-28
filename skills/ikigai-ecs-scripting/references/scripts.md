# Поведение объекта из файла

Проверь флаги целевой сборки, элемент массива `Components` и путь в `src/engine/scriptModule/scriptVfsPath.h`. Для сравнения есть два контроллера в `assets/game/scripts/`. Подключай только нужный вариант.

| Движок скриптов | Флаг | Компонент и путь |
|---|---|---|
| Lua | `USE_LUA` | `{"ScriptComponentType":"ScriptComponent","Path":"Controller.lua"}` |
| IkigaiScript | `USE_IKIGAI_SCRIPT` | `{"IkigaiScriptComponentType":"IkigaiScriptComponent","Path":"Controller.ik"}` |

## Lua

`src/engine/coreModule/ecs/systems/scriptSystem.cpp` ожидает от файла одну таблицу и записывает в неё `owner`. Объявляй методы с двоеточием. Минимальный пример независимого таймера на объекте.

```lua
local Timer = { elapsed = 0 }

function Timer:OnUpdate(dt)
    self.elapsed = self.elapsed + dt
end

return Timer
```

При `missing return expression` проверь результат загрузки до отладки события. Для горячей перезагрузки проверь `invokeOnReload` и фактический набор зарегистрированных фаз `ScriptSystem`. Наличие метода в C++ само по себе не гарантирует его вызов планировщиком.

## IkigaiScript

У `IkigaiScriptComponent` свой runtime. Функции объявляются на верхнем уровне. Сверяй доступные методы с `src/engine/coreModule/scripting/ikigaiScriptBinder.cpp`, а вызовы — с `components/ikigaiScriptComponent.cpp`.

```text
var elapsed = 0.0;

fun OnUpdate(dt) {
    elapsed = elapsed + dt;
}

fun OnDisable() {
    elapsed = 0.0;
}
```

Для байткода собери цель `IkigaiScriptCompiler` и передай ей входной файл `.ik` и выходной `.ikbc` по образцу `README.md`. Для компонента задай `Path` с расширением `.ikbc`. Каталог сборки не монтируется автоматически. Проверь доступность результата через `/scripts/` в целевом контенте.

## Проверка жизненного цикла

- Разделяй `OnFixedUpdate` и `OnUpdate`. У IkigaiScript вызовы идут через объект, у Lua — через систему. Сравни порядок с `Scene::simulateFixedStep` и `Scene::simulateFrame`.
- Для события триггера проверь `TriggerSystem::notify` и ID второго объекта. Не предполагай одинаковый набор привязок у двух языков.
- Проверь два объекта с одним файлом, отключение, исправную и ошибочную перезагрузку, удаление объекта. Для IkigaiScript см. `isScriptOk()` и `reloadScript()`. Для Lua проверь журнал загрузки и возвращаемую таблицу.
