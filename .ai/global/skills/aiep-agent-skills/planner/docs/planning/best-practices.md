# AIEP Planning Best Practices

## Core Principles

### 1. Architecture First
Design before implementation. Spend time on the dependency graph and vertical slices before writing code.

### 2. Vertical by Default
Slice features vertically (schema + API + UI = one feature), not horizontally (all schema, then all API, then all UI).

### 3. Fail Fast
Schedule high-risk tasks early. It's better to discover a blocker in the first 20% than the last 80%.

### 4. Verify Often
Place checkpoints every 2-3 tasks. A checkpoint should verify the system is in a working state.

### 5. Scope Right
Tasks should be S or M size. XL tasks should be broken down further.

## Task Sizing Rules

| Size | When to Use | Example |
|------|-------------|---------|
| **XS** | Single function/config change | Add validation rule |
| **S** | One component/endpoint | Add API endpoint |
| **M** | One feature slice | User registration flow |
| **L** | Multi-component feature | Search with filtering |
| **XL** | **Too large** | Break down |

**Break down when:**
- Would take >2 hours
- Can't describe acceptance criteria in 3 bullets
- Touches multiple subsystems
- Title contains "and"

## Definition of Done Integration

Every task must satisfy (see `references/definition-of-done.md`):

- **Correctness:** Tests pass, no regressions, edge cases handled
- **Quality:** Clean code, proper naming, no dead code
- **Integration:** Works with the system, not in isolation
- **Documentation:** Public interfaces recorded
- **Ship-ready:** Security reviewed, observability added

## Common Pitfalls

| Pitfall | Why It Fails | Correct Approach |
|---------|--------------|------------------|
| "I'll figure it out as I go" | Tangled implementation | Plan first |
| "The tasks are obvious" | Hidden dependencies missed | Write them down |
| Horizontal slicing | Integration nightmare | Vertical slices |
| Big tasks (L/XL) | Context drops | Break into S/M |
| No checkpoints | No verification | Add checkpoints |

## When NOT to Plan

- Single-file changes with obvious scope
- Tasks already well-defined with clear acceptance criteria
- Minor bug fixes or configuration changes
- Obvious one-liners