# AETHER–AEGIS agent instructions

Read [MASTER_SPECIFICATION.md](MASTER_SPECIFICATION.md), [cloud workflow](docs/CLOUD_AGENTS.md), and [dataset protocol](docs/DATASET_PROTOCOL.md). Run `python scripts/research_queue.py` from the root to inspect dependency-ready tasks. Choose a single issue/task and branch, verify its dependencies against actual evidence, implement, run tests and experiments, and open a reviewable PR. Do not mark work verified from code generation alone.

The initial offline grid is an explicitly synthetic baseline, not VIO/SLAM or native flight. Preserve it and all failed evidence. No physical actuation. No unapproved paid workloads or account changes. Never publish private sources, dataset credentials, restricted data or unverified claims. Do not access or modify ISCAI-PC-FMCW, eyloai or eyloaireacher. Private upstream work stays in authorized private workspaces. Never merge without owner approval.

Required session handoff: task ID, starting revision, changed files, commands actually run and exit statuses, dataset provenance, artifacts and checksums, results including failures, remaining blockers, PR URL. Do not overlap another agent's assigned write scope. New task statuses must be backed by evidence and reviewed before dependent work is treated as verified.
