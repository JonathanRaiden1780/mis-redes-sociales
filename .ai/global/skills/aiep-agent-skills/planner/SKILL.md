---
name: planner
description: AIEP Planner - decompose projects into vertical slices.
tags:
  - planning
  - task-breakdown
  - aiep
  - vertical-slicing
  - estimation
triggers:
  - "plan project"
  - "break down tasks"
  - "ai plan"
  - "plan implementation"
  - "create task list"
  - "split into tasks"
  - "project roadmap"
  - "feature breakdown"
---

# AIEP Planner - Project Planning & Task Breakdown

## Overview

The **Planner** skill provides a reusable framework for decomposing AIEP project work into small, vertically-sliced, verifiable tasks. It follows AIEP best practices for architecture-first planning, dependency-aware ordering, and checkpoint-driven development.

## When to Use

- Starting a new AIEP project or feature from a specification
- Breaking down a large, vague, or multi-phase task into implementable units
- Estimating scope and timeline for parallel agent work
- Preparing for implementation with explicit acceptance criteria
- Creating a roadmap that can be tracked across sessions
- Needing to communicate scope and dependencies to stakeholders

**When NOT to use:** Single-file changes with obvious scope, or when the spec already contains well-defined tasks with clear acceptance criteria.

## The Planning Process

### Step 1: Enter Plan Mode (Read-Only)

Before writing any code:

- [ ] Read the complete specification and project context
- [ ] Identify existing patterns, conventions, and technical debt
- [ ] Map the dependency graph between components
- [ ] Note risks, unknowns, and external dependencies
- [ ] Review the Definition of Done (see `references/definition-of-done.md`)

**Do NOT write code during planning.** The output is a plan document saved to `docs/planning/` and a task list in `tasks/todo.md`.

### Step 2: Identify the Dependency Graph

Map what depends on what using AIEP's standard architecture layers:

```
┌─────────────────────────────────────────────────────────┐
│                    INTERFACE LAYER                     │
│  UI Components  │  API Endpoints  │  CLI Commands      │
└─────────────────────────────────────────────────────────┘
                           │
┌─────────────────────────────────────────────────────────┐
│                    APPLICATION LAYER                   │
│  Services       │  Use Cases      │  Business Logic   │
└─────────────────────────────────────────────────────────┘
                           │
┌─────────────────────────────────────────────────────────┐
│                    DOMAIN LAYER                        │
│  Entities       │  Value Objects │  Domain Events     │
└─────────────────────────────────────────────────────────┘
                           │
┌─────────────────────────────────────────────────────────┐
│                    INFRASTRUCTURE LAYER               │
│  Repositories   │  Gateways      │  External APIs     │
└─────────────────────────────────────────────────────────┘
                           │
┌─────────────────────────────────────────────────────────┐
│                    DATA LAYER                          │
│  Database Schema │  Migrations  │  Seed Data         │
└─────────────────────────────────────────────────────────┘
```

Implementation order follows the dependency graph: build foundations first (bottom-up).

### Step 3: Slice Vertically

Instead of building layers sequentially (database → API → UI), build complete feature paths:

#### ❌ Horizontal Slicing (Avoid)
```
Task 1: Build entire database schema
Task 2: Build all API endpoints
Task 3: Build all UI components
Task 4: Connect everything (integration hell)
```

#### ✅ Vertical Slicing (AIEP Best Practice)
```
Task 1: User can create an account (schema + API + UI)
Task 2: User can log in (auth schema + API + UI)
Task 3: User can create a document (domain + API + UI)
Task 4: User can list documents (query + API + UI)
```

Each vertical slice delivers working, testable functionality end-to-end.

### Step 4: Write Tasks with Acceptance Criteria

Every task must follow this structure:

```markdown
## Task [N]: [Short descriptive title]

**Description:** One paragraph explaining what this task accomplishes.

**Acceptance criteria:**
- [ ] [Specific, testable condition 1]
- [ ] [Specific, testable condition 2]
- [ ] [Specific, testable condition 3 - max 3 for clarity]

**Verification:**
- [ ] Tests pass: [repository's test command]
- [ ] Build succeeds: [repository's build command]
- [ ] Manual check: [what to verify in runtime]

**Dependencies:** [Task numbers or "None"]

**Files likely touched:**
- `src/path/to/file.ts`
- `tests/path/to/test.ts`

**Estimated scope:** [XS: 1 file | S: 1-2 files | M: 3-5 files | L: 5-8 files]

**Risk level:** [Low/Medium/High]
```

### Step 5: Order and Configure Checkpoints

Arrange tasks so that:

1. Dependencies are satisfied (foundation first)
2. Each task leaves the system in a working state
3. Verification checkpoints occur after every 2-3 tasks
4. High-risk tasks are scheduled early (fail fast)

#### Checkpoints Structure
```markdown
### Checkpoint: After Tasks 1-3
- [ ] All tests pass
- [ ] Application builds without errors
- [ ] Core user flow works end-to-end
- [ ] Human review before proceeding
```

## Task Sizing Guidelines (AIEP)

| Size | Files | Scope | Example |
|------|-------|-------|---------|
| **XS** | 1 | Single function or config change | Add a validation rule |
| **S** | 1-2 | One component or endpoint | Add a new API endpoint |
| **M** | 3-5 | One feature slice | User registration flow |
| **L** | 5-8 | Multi-component feature | Search with filtering |
| **XL** | 8+ | **Too large** — break down further | — |

**Task sizing rules:**
- Agent performs best on S and M tasks
- If >2 hours of focused work, break it down
- Cannot describe acceptance criteria in 3 bullets → too vague
- Touches multiple independent subsystems → split by subsystem
- Title contains "and" → two tasks

## Output Files Structure

```
project-root/
├── docs/
│   └── planning/
│       └── plan.md           # Implementation plan document
├── tasks/
│   └── todo.md               # Task checklist
└── references/
    └── definition-of-done.md # AIEP standard checklist
```

### Plan Document Template (docs/planning/plan.md)

```markdown
# Implementation Plan: [Feature/Project Name]

**Created:** [Date]
**Author:** [Agent name / AIEP Workflow]
**Project:** [Project name]

## Overview

[One paragraph summary of what we're building and why]

## Architecture Decisions

- **[Decision 1]** — [Rationale and alternatives considered]
- **[Decision 2]** — [Rationale]

## Task List

### Phase 1: Foundation
- [ ] Task 1: [Title]
- [ ] Task 2: [Title]
...

### Checkpoint: Foundation
- [ ] Tests pass, builds clean
- [ ] Core dependency verified

### Phase 2: Core Features
- [ ] Task N: [Title]
...

### Checkpoint: Core Features
- [ ] End-to-end flow works
- [ ] Integration verified

### Phase 3: Polish & Release
- [ ] Task N: [Title]
...

### Checkpoint: Complete
- [ ] All acceptance criteria met
- [ ] Definition of Done satisfied
- [ ] Ready for review

## Risks and Mitigations

| Risk | Impact | Mitigation |
|------|--------|------------|
| [Risk] | High/Med/Low | [Strategy] |

## Open Questions

- [Question needing human input]
- [Question about requirements]

## Parallelization Opportunities

- **Safe to parallelize:** [Independent feature slices]
- **Must be sequential:** [Database migrations, shared state]
- **Needs coordination:** [API contracts → define first]
```

### Task List Template (tasks/todo.md)

```markdown
# AIEP Task List

## Active Tasks

- [ ] Task 1: [Title]
- [ ] Task 2: [Title] (depends on: Task 1)
- [ ] Task 3: [Title]

## Checkpoints

- [ ] CP1: Foundation complete
- [ ] CP2: Core features integrated

## Completed Tasks

- [x] Task 0: [Title]

## Archived Tasks

(Pre-existing incomplete plan - do not overwrite without user confirmation)
```

## AIEP Best Practices Reference

### Planning Principles

1. **Architecture First** — Design before implementation
2. **Vertical by Default** — Slices trump layers
3. **Fail Fast** — High-risk tasks early
4. **Verify Often** — Checkpoints every 2-3 tasks
5. **Scope Right** — S/M tasks, not L/XL

### Definition of Done Integration

Every task must satisfy the AIEP Definition of Done (`../../references/definition-of-done.md`):

- **Correctness:** Tests pass, no regressions, edge cases handled
- **Quality:** Clean code, no dead code, proper naming
- **Integration:** Works with the system, not in isolation
- **Documentation:** Public interfaces and decisions recorded
- **Ship-ready:** Security reviewed, observability added

### Verification Checklist (Pre-Implementation)

Before starting implementation:

- [ ] Every task has clear acceptance criteria
- [ ] Every task has verification steps
- [ ] Dependencies are identified and ordered
- [ ] Tasks recorded in task list target
- [ ] No pre-existing incomplete plan overwritten
- [ ] No task > 5 files
- [ ] Checkpoints between major phases
- [ ] Plan reviewed and approved

## Common Pitfalls to Avoid

| Pitfall | Why It Fails | Correct Approach |
|---------|--------------|------------------|
| "I'll figure it out as I go" | Tangled implementation, rework | Plan first, then implement |
| "The tasks are obvious" | Hidden dependencies missed | Write them down explicitly |
| Horizontal slicing | Integration nightmare | Vertical feature slices |
| Big tasks (L/XL) | Context drops during work | Break into S/M chunks |
| No checkpoints | No way to verify progress | Plan verification points |

## Example Usage

### Quick Plan Command

When user says "plan project":
1. Read specification and context
2. Create `docs/planning/plan.md` with architecture decisions
3. Create `tasks/todo.md` with task list
4. Return plan for review before implementation

### Feature Breakdown Example

For "User Authentication" feature:

```
Phase 1: Foundation
- Task 1: Define User entity and password hashing (M)
- Task 2: Create user repository interface (S)
- Checkpoint: Schema and domain ready

Phase 2: API Layer
- Task 3: Implement register endpoint (S)
- Task 4: Implement login endpoint (S)
- Checkpoint: Auth API functional

Phase 3: Integration
- Task 5: Add JWT authentication middleware (S)
- Task 6: Create auth service (M)
- Checkpoint: Full auth flow works

Phase 4: UI
- Task 7: Build registration form (S)
- Task 8: Build login form (S)
```

## Related Skills

- `planning-and-task-breakdown` — Original planning framework
- `spec-driven-development` — Write specs before coding
- `incremental-implementation` — Implement in small increments
- `test-driven-development` — Tests drive design
- `shipping-and-launch` — Prepare for production

## References

- [AIEP Definition of Done](../../references/definition-of-done.md)
- [Testing Patterns](../../references/testing-patterns.md)
- [Orchestration Patterns](../../references/orchestration-patterns.md)
- [Security Checklist](../../references/security-checklist.md)
- [Observability Checklist](../../references/observability-checklist.md)