# Cloud-first AI development

The owner should not need a local robotics installation to start software work. Cloud coding sessions still require real compute, storage, network access and (for some benchmarks) GPU or native simulator support. Provider accounts and GitHub permissions must be connected by their owner; this repository cannot start external AI sessions by itself.

## Roles and branch ownership
- Lead implementation agent: foundation and integration (F01/I01), coordinate merges for owner review.
- Independent engineering agent: V01/M01/P01 tests, numerical checks and reviews on separate branches.
- Data agent: D01, E01, S01 and N01 data provenance, acquisition and benchmarks.
- Simulator agent: R01/G01, then L01/C01 after prerequisites.
- Research/review agent: U01/B01/W01/H01/K01, verify claims and artifacts; do not write into other agents' branches.

These are proposed roles, not active external agents. Agents may work on independent tasks in parallel. Use the actual dependency queue to determine readiness; a planned issue does not mean prerequisites passed.

## Setup and handoff
1. Open a cloud coding session with access to this repository. Select the reviewed program branch until its PR is merged; after that use the latest reviewed main. Grant only necessary repository permissions.
2. Start with `python scripts/research_queue.py` and the baseline `PYTHONPATH=src python -m unittest discover -s tests -v`.
3. Pick one dependency-ready task. Use a unique branch, e.g. research/F01-contracts. Do not overwrite or merge another agent's work. Inspect upstream access and licenses.
4. Execute the task with real tests/benchmarks. Store allowed small artifacts or manifests in Git; keep large data in an authorized external cache. Record raw-output hashes and limitations.
5. Open a focused PR. Independent reviewer checks outputs and claims. Only after owner review may status be advanced and dependent tasks treated as ready.

Cloud resources can be limited or ephemeral. Check disk, RAM, network and GPU availability before dataset acquisition. Do not buy compute or use cloud workarounds for blocked billing. If ROS/PX4 cannot run, record the blocker and run available independent offline tasks; do not substitute a rendered animation for native simulation.

## Evidence contract
Each handoff includes task ID, commit SHA, exact commands and observed exit codes, actual datasets with hashes, environment and dependency versions, outputs and failures, scientific scope and PR URL. No agent should report asynchronous work that was never launched.
