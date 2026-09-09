# Planner - AIEP Project Planning Skill

## Skill Location
`~/.hermes/skills/aiep-agent-skills/planner/`

## Usage

Load this skill when you need to plan any AIEP project:

```
@planner
```

## Triggers

Say one of these to activate the planner:
- "plan project"
- "break down tasks" 
- "ai plan"
- "plan implementation"
- "create task list"
- "split into tasks"
- "project roadmap"
- "feature breakdown"

## Resource Links

- [PLAN.md](docs/planning/plan-template.md) - Full plan document template
- [TODO.md template](tasks/todo-template.md) - Task checklist template
- [best-practices.md](docs/planning/best-practices.md) - AIEP planning principles
- [Definition of Done](../references/definition-of-done.md) - AIEP standard checklist

## Quick Start

1. **Read specification** - Go read-only mode
2. **Map dependencies** - Identify the dependency graph
3. **Vertical slicing** - Break into feature slices
4. **Write tasks** - Create tasks with acceptance criteria
5. **Order tasks** - Put dependencies first, high-risk early
6. **Add checkpoints** - Verify after every 2-3 tasks

## Integration

This skill integrates with:
- `planning-and-task-breakdown` - Original AIEP framework
- `spec-driven-development` - Write specs before coding
- `test-driven-development` - Tests drive design
- `incremental-implementation` - Implement in small increments