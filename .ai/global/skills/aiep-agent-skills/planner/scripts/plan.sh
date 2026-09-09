#!/bin/bash
# Planner CLI - Utility for AIEP project planning
# Usage: ./plan.sh <project-name> [description]

set -e

PROJECT_NAME="${1:-NewProject}"
DESCRIPTION="${2:-AIEP project}"
DATE=$(date +%Y-%m-%d)

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}=== AIEP Planner ===${NC}"
echo -e "Project: ${GREEN}${PROJECT_NAME}${NC}"
echo -e "Description: ${DESCRIPTION}${NC}"
echo -e "Date: ${DATE}"
echo ""

# Create directories
mkdir -p docs/planning tasks

# Generate plan.md
cat > docs/planning/plan.md << EOF
# Implementation Plan: ${PROJECT_NAME}

**Created:** ${DATE}
**Author:** AIEP Planner Workflow
**Project:** ${PROJECT_NAME}

## Overview

${DESCRIPTION}

## Architecture Decisions

- **[Decision 1]** — [Rationale and alternatives considered]
- **[Decision 2]** — [Rationale]

## Task List

### Phase 1: Foundation
- [ ] Task 1: [Define domain entities and value objects]
- [ ] Task 2: [Create repository interfaces]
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

## Parallelization Opportunities

- **Safe to parallelize:** [Independent feature slices]
- **Must be sequential:** [Database migrations, shared state]
- **Needs coordination:** [API contracts → define first]

## Verification Checklist

- [ ] All tasks have acceptance criteria
- [ ] All tasks have verification steps
- [ ] Dependencies identified and ordered
- [ ] Tasks recorded in task list target
- [ ] Checkpoints between phases
- [ ] Plan reviewed and approved
EOF

# Generate todo.md
cat > tasks/todo.md << EOF
# AIEP Task List

## Active Tasks

- [ ] Task 1: [Define domain entities and value objects]
- [ ] Task 2: [Create repository interfaces]
- [ ] Task 3: [Implement service layer]

## Checkpoints

- [ ] CP1: Foundation complete
- [ ] CP2: Core features integrated

## Completed Tasks

## Archived Tasks

EOF

echo -e "${GREEN}Planned!${NC}"
echo "Created files:"
echo "  - docs/planning/plan.md"
echo "  - tasks/todo.md"
echo ""
echo "Edit the plan and task list before implementation."
echo "Remember: Plan first, then implement."