#!/usr/bin/env python3
"""CLI launcher for the Flygon Labs Colab Ultra compute harness.

Subcommands:
    run               Validate budget/accelerator, run workload or smoke test, emit run_manifest.json
    validate-manifest Validate an existing run_manifest.json
    scan-secrets      Scan files or directories for accidental token/key leakage
"""
import argparse
import hashlib
import json
import pathlib
import subprocess
import sys
import time

try:
    from infra.colab import manifest as mf
except ModuleNotFoundError:
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
    import manifest as mf  # type: ignore


def _run_smoke_workload(out_dir, ckpt_mgr, total_steps, seed, stop_after=None):
    """Deterministic checkpointable smoke workload for local and 24h background testing."""
    prev = ckpt_mgr.load()
    start_step = 0
    elapsed_prior = 0.0
    preempt_count = 0
    resumed = False
    if prev is not None:
        start_step = int(prev.get("step", 0))
        elapsed_prior = float(prev.get("elapsed_seconds", 0.0))
        preempt_count = int(prev.get("preemption_count", 0))
        resumed = start_step > 0

    t0 = time.monotonic()
    acc_digest = hashlib.sha256(f"seed:{seed}".encode("utf-8")).hexdigest()
    if prev and isinstance(prev.get("metadata", {}).get("digest"), str):
        acc_digest = prev["metadata"]["digest"]

    for step in range(start_step + 1, total_steps + 1):
        acc_digest = hashlib.sha256(f"{acc_digest}:{step}:{seed}".encode("utf-8")).hexdigest()
        elapsed_now = elapsed_prior + (time.monotonic() - t0)
        if stop_after is not None and step >= stop_after and step < total_steps:
            ckpt_mgr.save(
                step=step,
                seed=seed,
                elapsed_seconds=elapsed_now,
                preemption_count=preempt_count + 1,
                metadata={"digest": acc_digest, "status": "preempted"},
            )
            return {
                "completed": False,
                "preempted": True,
                "checkpoint_resumed": resumed,
                "checkpoint_count": step,
                "final_step": step,
                "digest": acc_digest,
                "elapsed": elapsed_now,
            }
        ckpt_mgr.save(
            step=step,
            seed=seed,
            elapsed_seconds=elapsed_now,
            preemption_count=preempt_count,
            metadata={"digest": acc_digest, "status": "running" if step < total_steps else "completed"},
        )

    elapsed_total = elapsed_prior + (time.monotonic() - t0)
    result_path = out_dir / "smoke_result.json"
    result_path.write_text(
        json.dumps(
            {
                "seed": seed,
                "steps_completed": total_steps,
                "checkpoint_resumed": resumed,
                "preemption_count": preempt_count,
                "digest": acc_digest,
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    return {
        "completed": True,
        "preempted": preempt_count > 0,
        "checkpoint_resumed": resumed,
        "checkpoint_count": total_steps,
        "final_step": total_steps,
        "digest": acc_digest,
        "elapsed": elapsed_total,
    }


def _cmd_run(args):
    written_exception = None
    if args.exception_reason or args.exception_approver:
        written_exception = {
            "reason": args.exception_reason or "",
            "approved_by": args.exception_approver or "",
        }

    guard_errors = mf.validate_budget_and_accelerator(
        args.accelerator,
        args.estimated_cu,
        args.month_cu_spent,
        ceiling=args.cu_ceiling,
        written_exception=written_exception,
    )
    if guard_errors:
        for err in guard_errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1

    out_dir = pathlib.Path(args.output_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    ckpt_dir = pathlib.Path(args.checkpoint_dir).resolve() if args.checkpoint_dir else (out_dir / "checkpoints")
    ckpt_mgr = mf.CheckpointManager(ckpt_dir)

    repo_root = pathlib.Path(__file__).resolve().parent.parent.parent
    git_sha, git_dirty = mf.git_info(repo_root)

    t_start = time.monotonic()
    preempted = False
    checkpoint_resumed = False
    checkpoint_count = 0

    if args.smoke_steps is not None:
        smoke = _run_smoke_workload(
            out_dir,
            ckpt_mgr,
            args.smoke_steps,
            args.seed,
            stop_after=args.simulate_preempt_after,
        )
        wall_seconds = smoke["elapsed"]
        preempted = smoke["preempted"]
        checkpoint_resumed = smoke["checkpoint_resumed"]
        checkpoint_count = smoke["checkpoint_count"]
    elif args.cmd:
        proc = subprocess.run(args.cmd, shell=True, capture_output=True, text=True)
        wall_seconds = time.monotonic() - t_start
        log_hits = mf.scan_for_secrets((proc.stdout or "") + "\n" + (proc.stderr or ""))
        if log_hits:
            for hit in log_hits:
                print(f"ERROR: command output secret leak: {hit}", file=sys.stderr)
            return 1
        (out_dir / "command.log").write_text(
            f"exit={proc.returncode}\n--- stdout ---\n{proc.stdout}\n--- stderr ---\n{proc.stderr}\n",
            encoding="utf-8",
        )
        if proc.returncode != 0:
            print(f"ERROR: command exited with status {proc.returncode}", file=sys.stderr)
            return proc.returncode
    else:
        print("ERROR: specify either --smoke-steps or --cmd", file=sys.stderr)
        return 2

    acc = mf.normalize_accelerator(args.accelerator)
    rate = mf.CU_RATES_PER_HOUR.get(acc, 0.0)
    cu_used = round((wall_seconds / 3600.0) * rate, 4)
    cu_remaining = (
        args.cu_remaining
        if args.cu_remaining is not None
        else max(0.0, args.cu_ceiling - (args.month_cu_spent + cu_used))
    )

    candidate_outputs = [
        p for p in out_dir.rglob("*") if p.is_file() and p.name != "run_manifest.json"
    ]
    leak_hits = mf.scan_tree_for_secrets(candidate_outputs)
    if leak_hits:
        for hit in leak_hits:
            print(f"ERROR: {hit}", file=sys.stderr)
        return 1

    hashed = mf.hash_outputs(candidate_outputs, base_dir=out_dir)
    manifest_obj = mf.build_manifest(
        card_id=args.card_id,
        accelerator=acc,
        execution_track=args.execution_track,
        evidence_timing=args.evidence_timing,
        seed=args.seed,
        wall_seconds=wall_seconds,
        cu_used=cu_used,
        cu_remaining=cu_remaining,
        outputs=hashed,
        git_sha=git_sha,
        git_dirty=git_dirty,
        preempted=preempted,
        checkpoint_resumed=checkpoint_resumed,
        checkpoint_count=checkpoint_count,
        written_exception=written_exception,
    )
    errs = mf.validate_manifest(manifest_obj)
    if errs:
        for err in errs:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1

    manifest_path = out_dir / "run_manifest.json"
    manifest_path.write_text(json.dumps(manifest_obj, indent=2) + "\n", encoding="utf-8")
    print(f"ok: wrote {manifest_path} ({len(hashed)} hashed outputs, preempted={preempted}, resumed={checkpoint_resumed})")
    return 0


def _cmd_validate_manifest(args):
    p = pathlib.Path(args.path)
    if not p.is_file():
        print(f"ERROR: manifest not found: {p}", file=sys.stderr)
        return 1
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"ERROR: cannot parse manifest {p}: {exc}", file=sys.stderr)
        return 1
    errs = mf.validate_manifest(data)
    if errs:
        for err in errs:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1
    print(f"ok: {p} is valid")
    return 0


def _cmd_scan_secrets(args):
    hits = mf.scan_tree_for_secrets(args.paths)
    if hits:
        for hit in hits:
            print(f"ERROR: {hit}", file=sys.stderr)
        return 1
    print(f"ok: zero secret patterns found across {len(args.paths)} path(s)")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description="Flygon Labs Colab Ultra harness CLI.")
    sub = parser.add_subparsers(dest="subcommand", required=True)

    p_run = sub.add_parser("run", help="Run a job or checkpoint smoke test with budget and manifest tracking.")
    p_run.add_argument("--card-id", default="15328")
    p_run.add_argument("--accelerator", default="L4")
    p_run.add_argument("--seed", type=int, default=42)
    p_run.add_argument("--execution-track", choices=sorted(mf.EXECUTION_TRACKS), default="track_a_offline")
    p_run.add_argument("--evidence-timing", choices=sorted(mf.EVIDENCE_TIMINGS), default="retrospective")
    p_run.add_argument("--estimated-cu", type=float, default=0.0)
    p_run.add_argument("--month-cu-spent", type=float, default=0.0)
    p_run.add_argument("--cu-ceiling", type=float, default=mf.DEFAULT_MONTHLY_CU_CEILING)
    p_run.add_argument("--cu-remaining", type=float, default=None)
    p_run.add_argument("--exception-reason", default="")
    p_run.add_argument("--exception-approver", default="")
    p_run.add_argument("--output-dir", required=True)
    p_run.add_argument("--checkpoint-dir", default="")
    p_run.add_argument("--smoke-steps", type=int, default=None)
    p_run.add_argument("--simulate-preempt-after", type=int, default=None)
    p_run.add_argument("--cmd", default="")
    p_run.set_defaults(func=_cmd_run)

    p_val = sub.add_parser("validate-manifest", help="Validate an existing run_manifest.json file.")
    p_val.add_argument("path")
    p_val.set_defaults(func=_cmd_validate_manifest)

    p_scan = sub.add_parser("scan-secrets", help="Scan files or directories for secret patterns.")
    p_scan.add_argument("paths", nargs="+")
    p_scan.set_defaults(func=_cmd_scan_secrets)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
