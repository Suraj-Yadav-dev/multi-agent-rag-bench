# Incident Postmortem: INC-2026-04

## Root Cause
An unbounded planner loop retried empty retrieval queries until token quotas exhausted.

## Resolution
Added deterministic hop caps, citation verification gates, and checkpointed replay before re-running failed tasks.
