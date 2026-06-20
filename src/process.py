"""
Safe subprocess execution — avoiding command injection.

Reference: OWASP OS Command Injection Defense Cheat Sheet
https://cheatsheetseries.owasp.org/cheatsheets/OS_Command_Injection_Defense_Cheat_Sheet.html
"""

import subprocess
import shlex
from pathlib import Path
from typing import List


ALLOWED_COMMANDS = {"ping", "traceroute", "dig", "nslookup"}


def run_diagnostic(command: str, target: str) -> str:
    """
    Run a whitelisted network diagnostic command against a target host.

    Uses subprocess with a list of arguments to avoid shell interpretation.
    """
    if command not in ALLOWED_COMMANDS:
        raise ValueError(f"Command not allowed: {command}")

    result = subprocess.run(
        [command, target],
        capture_output=True,
        text=True,
        timeout=10,
        shell=False,
    )
    return result.stdout


def convert_image(input_path: str, output_path: str, quality: int = 85) -> bool:
    """
    Convert an image using ImageMagick.

    Arguments are passed as a list — no shell interpolation occurs.
    """
    input_file = Path(input_path).resolve()
    output_file = Path(output_path).resolve()

    result = subprocess.run(
        ["convert", str(input_file), "-quality", str(quality), str(output_file)],
        capture_output=True,
        text=True,
        timeout=30,
        shell=False,
    )
    return result.returncode == 0


def run_shell_pipeline(user_filter: str) -> str:
    """
    Run a log analysis pipeline with a user-supplied filter term.

    For complex pipelines that require shell features (pipes, redirects),
    shell=True is used. The user input is quoted with shlex.quote to
    prevent injection.
    """
    safe_filter = shlex.quote(user_filter)
    # shell=True needed here for the pipe; input is shell-quoted
    result = subprocess.run(
        f"cat /var/log/app.log | grep {safe_filter} | tail -n 50",
        shell=True,
        capture_output=True,
        text=True,
        timeout=15,
    )
    return result.stdout


def generate_report(template_name: str, output_dir: str) -> str:
    """
    Generate a PDF report from a named template.
    Template name is validated against the filesystem before use.
    """
    templates_root = Path("/app/templates").resolve()
    template_path = (templates_root / template_name).resolve()

    if not str(template_path).startswith(str(templates_root)):
        raise ValueError("Invalid template path")

    if not template_path.exists():
        raise FileNotFoundError(f"Template not found: {template_name}")

    out = Path(output_dir).resolve() / f"{template_path.stem}.pdf"

    subprocess.run(
        ["wkhtmltopdf", str(template_path), str(out)],
        check=True,
        capture_output=True,
        timeout=60,
        shell=False,
    )
    return str(out)
