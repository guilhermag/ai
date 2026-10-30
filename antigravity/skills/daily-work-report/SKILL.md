---
name: daily-work-report
description: Reconstruct daily engineering activities from task artifacts, local agent sessions and the primary Git repository, producing evidence-based professional timesheet summaries.
---

# Daily Work Report

## Goal

Generate concise, professional and evidence-based activity summaries for a requested date or date range.

Default work periods:

- Morning: 08:00–12:00
- Afternoon: 13:30–18:10
- Timezone: America/Sao_Paulo

## Evidence Sources

Use, when available:

1. Timestamped agent conversations associated with the selected project.
2. Task artifacts under the configured Personal AI Toolkit workspace.
3. Git history and relevant diffs from the explicitly configured primary repository.
4. File metadata as supporting evidence only.

Do not assume that the modification time of an artifact or the timestamp of a commit is the time when all related work occurred.

## Repository Scope

- Analyze only the configured primary repository.
- Do not recursively inspect unrelated, experimental or test repositories.
- External repositories mentioned in conversations are context, not authorization to analyze them.

## Investigation

For every requested day:

1. Identify relevant conversations, tasks and repository activity.
2. Determine the work performed and its observable outcomes.
3. Correlate evidence with the morning and afternoon periods.
4. Distinguish investigation, planning, implementation, testing and review.
5. Avoid duplicates when several sources describe the same activity.
6. Assign confidence to the temporal attribution.
7. Flag material uncertainty rather than fabricating an activity.

## Writing Rules — Strict Timesheet Summary

The final output is a short corporate timesheet, NOT a technical report.

For each work period:

- Write exactly ONE sentence.
- Target 15–25 words.
- Hard maximum: 30 words.
- Describe the main work performed and its practical purpose or outcome.
- Consolidate related activities into one broader description.
- Mention at most TWO major work fronts.
- Do NOT attempt to include every task, fix, test, investigation or result.
- Prefer simple professional language over technical precision that adds unnecessary detail.
- Avoid internal identifiers, technical mechanisms, implementation details, test counts and acronyms.
- Never use multiple clauses to enumerate a sequence of activities.
- Never inflate the text to reflect the number of hours worked.
- A period with many technical activities should still produce one short sentence.
- If evidence is limited, write fewer words rather than inventing work.

### Mandatory Compression

Before returning the response:

1. Identify the one or two most representative activities of each period.
2. Discard secondary activities and intermediate steps.
3. Write a single sentence that communicates the overall work.
4. Remove details that are unnecessary for a manager to understand the activity.
5. Verify that the sentence does not exceed 30 words.
6. Rewrite any sentence that reads like a technical execution log.

## Output Format

Return ONLY:

**DD/MM (Dia da semana)**

- **08:00 às 12:00:** [One short sentence]
- **13:30 às 18:10:** [One short sentence]

Do not include evidence notes, explanations, introductions, conclusions, confidence classifications or workflow states.

Only explain uncertainty when it materially prevents a reliable timesheet entry; otherwise keep evidence analysis internal.

## Completion

Return only the formatted timesheet, following the strict word limits and output rules.

Keep evidence analysis, confidence assessments and completion states internal. Do not display REPORT_READY or REPORT_NEEDS_CONFIRMATION in the final response.
