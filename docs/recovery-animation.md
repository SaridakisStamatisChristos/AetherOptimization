# Durable sweep recovery and animation export

## Recovery

In the local browser workstation, **Sweep** automatically persists an immutable input configuration and atomically replaced, hash-bound checkpoint. The default local directory is `~/.aetheroptimization/checkpoints`. Set `AETHEROPT_CHECKPOINT_DIR` or use `aetheropt serve --checkpoint-dir PATH` to choose another directory. Checkpoint files are local scientific data; preserve and back them up as you would other project files. There is no remote service or automatic deletion.

The **Persistent sweep recovery** panel discovers saved checkpoints across server restarts. A completed child is reused only after matching the derived model, child request, seed and stored result manifest, and rechecking original feasibility/objective. The same completed run ID is preserved. An interrupted provider call is not a native-solver continuation: it is recorded without a fabricated result, its full reserved evaluation and time budget is conservatively charged, and a fresh child attempt runs only if the original budget permits. The actual observed time and conservative charged time are distinct. A checkpoint that exhausted its original budget cannot silently acquire new budget; start a separate experiment to do more work. A worker holding the OS lock cannot be resumed concurrently, including an orphan worker after the server exits. Atomic replacement and digest validation reject damaged snapshots; a successful write is required before starting a child.

This persistence applies to the browser's ordered one-parameter sweeps. The SDK's one-/two-axis sweep engine supports a checkpoint callback and saved-record resume; the existing CLI accepts a saved sweep via `--resume`. Comparison and Pareto experiments do not yet have automatic restart persistence, and native solver internal iteration state is not checkpointed. These boundaries preserve the initial D4 sweep acceptance contract; larger streaming experiment persistence is a later expansion.

## Animation

Select an existing scalar run, or an observed child of a comparison/sweep/Pareto experiment. Open **Animation export**, select 720p or 1080p, fps and duration, and click **Create animation**. The worker renders actual observed event prefixes on a fixed sequence/objective scale; it never solves again or invents intermediate events. The manifest binds model, request, trace, frame hashes, resolution, event IDs and renderer. Frame count follows the deterministic mapping in the master specification.

Download a verified MP4 when FFmpeg and ffprobe are available and the actual frame count, dimensions and duration pass verification. Otherwise download real numbered PNG frames and the manifest in a ZIP. A failed or unverified MP4 is never offered as a verified movie. No network assets are used. Cancellation requests the export worker stop and reap its encoder; application-session animation files remain temporary. Browser export is bounded to 1800 frames, a 512 MiB frame storage cap and a ten-minute worker wall budget (plus normal worker shutdown grace).

The CLI supports the same renderer:
```sh
aetheropt animate runs/first --fps 30 --duration 6 --resolution 1080p --output trajectory.mp4
```
The resolution choice does not modify any model, result or scientific claim.
