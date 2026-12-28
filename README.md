# IkigaiSkills

This collection contains 92 agent skills for game development. Each skill
lives in `skills/<name>/` and starts with `SKILL.md`. Read
[router](skills/router/SKILL.md) to select a skill for your engine and task.

In an IkigaiEngine checkout, initialize the collection from the project root.

```sh
git submodule update --init -- .agents
```

The nine `ikigai-*` skills use the engine checkout for API and build details.
Keep each skill's references, scripts and assets beside its instructions.

## Sources and licenses

[skills-lock.json](skills-lock.json) records the source paths and pinned
revision for 83 skills from
[awesome-gamedev-agent-skills](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/tree/4a1a306d4edd3b7668012d3f5a2849246ed5be10).
These skills use [Apache 2.0](LICENSE). The [NOTICE](NOTICE) identifies the
local changes to the router. The lock file describes the upstream snapshot.

The Ebitengine starter includes a separate [Go Fonts license](skills/ebitengine-game/assets/starter/licenses/Go-Fonts.txt).
The nine `ikigai-*` skills were developed for IkigaiEngine.
