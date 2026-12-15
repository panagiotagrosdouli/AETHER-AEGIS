# Research control center — recorded mission explorer

Open `index.html` in a browser after downloading the generated HTML, or regenerate it from the exact original workflow ZIP. GitHub renders an HTML source file as code rather than hosting the application; download the generated standalone file to interact with it. No external deployment or account settings were changed.

The original native ground run 49490416145 provides a final SLAM map (148 × 163, 24,124 cells), 1,431 robot and 1,431 obstacle reference positions, 975 health-score and visual-update samples, 1,309 command records, and localization comparisons. The source archive SHA-256 is validated before reading; the map shape and counts must match the audit. No arbitrary coordinate transform or time interpolation is applied. The final map and evaluation-reference trajectories are separate visualizations. The health score is not a calibrated probability. The control panel is read-only, not a live robot connection. No raw image stream or complete MCAP is included.

## Reproduce

Download the [original artifact](https://github.com/panagiotagrosdouli/AETHER-AEGIS/actions/runs/49490416145/artifacts/16854724868) before its configured expiry on 22 December 2026.

```bash
python -m venv .venv
source .venv/bin/activate
pip install numpy==2.2.6
python dashboard/build.py /path/to/original.zip --output dashboard/index.html
```

Local implementation verification: exact source blobs for build.py and template.html were executed on the original downloaded artifact. Chromium page-content checks passed for the five metrics, time slider, recorded telemetry display, LaserScan topic filter, playback and absence of JavaScript errors. Browser policy blocked direct file-URL navigation in that runtime, so the HTML document was loaded with the browser's page-content interface. No deployed web address or native control integration is claimed.

The generation workflow [49510073920](https://github.com/panagiotagrosdouli/AETHER-AEGIS/actions/runs/49510073920) succeeded and preserved the generated standalone HTML. Its reported SHA-256 is `1c49635a4f246c77d43ba105a68c0093f85c075a0513b7edab608fcfa0ff3632`. The temporary write-enabled generation and media archival workflows are omitted from the final merge tree.
