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

## Verification Checklist

- [ ] All tasks have acceptance criteria
- [ ] All tasks have verification steps
- [ ] Dependencies identified and ordered
- [ ] Tasks recorded in task list target
- [ ] No stale plan overwritten
- [ ] Checkpoints between phases
- [ ] Plan reviewed and approved

---

## Task Template

```markdown
## Task [N]: [Short descriptive title]

**Description:** One paragraph explaining what this task accomplishes.

**Acceptance criteria:**
- [ ] [Specific, testable condition 1]
- [ ] [Specific, testable condition 2]
- [ ] [Specific, testable condition 3]

**Verification:**
- [ ] Tests pass: [repo's test command]
- [ ] Build succeeds: [repo's build command]
- [ ] Manual check: [what to verify]

**Dependencies:** [Task numbers or "None"]

**Files likely touched:**
- `src/path/to/file.ts`

**Estimated scope:** [XS/S/M/L/XL]
```