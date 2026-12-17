"""Refresh, process and verify the local FieldIQ snapshot."""
import subprocess
import sys
from pathlib import Path

scripts = Path(__file__).resolve().parent / "collection"
def run(stage):
    return subprocess.run([sys.executable, str(scripts / f"{stage}.py")]).returncode


if __name__ == "__main__":
    from vintage import snapshot
    if (scripts.parent/'store/research/team_game.parquet').exists():
        snapshot('features')
    snapshot('processed')
    status = run("fetch")
    if status not in (0, 2):
        sys.exit(status)
    processed = run("process")
    result=status or processed or run("verify")
    if not result:snapshot('processed')
    sys.exit(result)
