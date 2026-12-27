"""Run zsign and receive live progress events from its JSON Lines interface."""

from __future__ import annotations

import json
import os
import subprocess
from typing import Any, Callable, Mapping, Optional, Sequence, Union

PathLike = Union[str, os.PathLike]


def run_zsign(
    zsign_path: PathLike,
    input_path: PathLike,
    *,
    args: Sequence[PathLike] = (),
    on_progress: Optional[Callable[[Mapping[str, Any]], None]] = None,
    on_output: Optional[Callable[[str], None]] = None,
    cwd: Optional[PathLike] = None,
    env: Optional[Mapping[str, str]] = None,
    check: bool = True,
) -> subprocess.CompletedProcess:
    """Run zsign and invoke on_progress(event) for every native progress event.

    args contains zsign options only (for example: ["-k", "cert.p12"]);
    the input path is appended as the final positional argument.

    Progress events are parsed from stdout. Normal diagnostic lines are retained
    in the returned CompletedProcess.stdout and optionally sent to on_output.
    A non-zero exit status raises CalledProcessError when check is True.
    """

    command = [
        os.fspath(zsign_path),
        "--progress-json",
        *(os.fspath(arg) for arg in args),
        os.fspath(input_path),
    ]

    process = subprocess.Popen(
        command,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace",
        bufsize=1,
        cwd=os.fspath(cwd) if cwd is not None else None,
        env=dict(env) if env is not None else None,
    )

    output_lines = []
    try:
        assert process.stdout is not None
        for raw_line in process.stdout:
            line = raw_line.rstrip("\r\n")
            event = None
            if line.startswith("{"):
                try:
                    candidate = json.loads(line)
                    if isinstance(candidate, dict) and candidate.get("type") in ("stage", "progress"):
                        event = candidate
                except json.JSONDecodeError:
                    pass

            if event is not None:
                if on_progress is not None:
                    on_progress(event)
                continue

            output_lines.append(line)
            if on_output is not None:
                on_output(line)
    except BaseException:
        try:
            process.terminate()
        except OSError:
            pass
        process.wait()
        raise
    finally:
        if process.stdout is not None:
            process.stdout.close()

    return_code = process.wait()
    output = "\n".join(output_lines)
    result = subprocess.CompletedProcess(command, return_code, stdout=output, stderr=None)
    if check and return_code != 0:
        raise subprocess.CalledProcessError(return_code, command, output=output)
    return result
