"""Build an allowlisted archive and replay acceptance from an extracted copy."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
FILES = (
    "README.md", "README.en.md", "resources.md", ".agents/skills/research-resume/SKILL.md",
    "templates/personal-AGENTS.md", "templates/project-AGENTS.md", "templates/task.md",
    "tools/release.py", "tools/reservations.py",
    "examples/research/AGENTS.md", "examples/research/MODULES.md",
    "examples/research/lab/calibration/protocol.md", "examples/research/lab/calibration/state.md",
    "examples/research/lab/calibration/dev.csv", "examples/research/lab/calibration/model.json",
    "examples/research/lab/calibration/verify.py",
    "examples/software/AGENTS.md", "examples/software/release/contract.md",
    "examples/software/release/handoff.md", "examples/software/counter.py", "examples/software/check_release.py",
)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def replay(extracted, staging):
    records = []

    def run(script, args=(), code=0, cwd=extracted):
        result = subprocess.run([sys.executable, "-B", script, *args], cwd=cwd,
                                capture_output=True, text=True, timeout=30)
        records.append(dict(script=script, args=list(args), code=result.returncode,
                            output=result.stdout.strip(), error=result.stderr.strip()))
        require(result.returncode == code, str(records[-1]))
        return result.stdout

    dev = json.loads(run("examples/research/lab/calibration/verify.py"))
    model = extracted / "examples/research/lab/calibration/model.json"
    require(dev["scope"] == "DEV" and dev["pass"] and dev["n"] == 3
            and abs(dev["mae"] - 1/3) < 1e-12 and dev["model_sha256"] == sha(model)
            and json.loads(model.read_text(encoding="utf-8"))["offset"] == 2, "unexpected DEV score")
    release = json.loads(run("examples/software/check_release.py", code=1))
    require([(v["check"], v["pass"]) for v in release] ==
            [("ordinary", True), ("empty", False), ("dist/usage.txt", False)], "wrong negative controls")
    require(release[1]["actual"] == 1 and release[1]["expected"] == 0, "wrong empty interval signature")

    ledger = str(extracted / "tools" / "reservations.py")
    with tempfile.TemporaryDirectory(dir=staging) as scratch:
        def book(*args, code=0):
            return run(ledger, ("demo.sqlite", *args), code=code, cwd=scratch)

        def race(requests):
            contenders = {}
            try:
                for label, args in requests.items():
                    contenders[label] = subprocess.Popen(
                        [sys.executable, "-B", ledger, "demo.sqlite", "reserve", *args],
                        cwd=scratch, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
                results = []
                for label, child in contenders.items():
                    out, err = child.communicate(timeout=30)
                    row = dict(race=label, args=list(requests[label]), code=child.returncode,
                               output=out.strip(), error=err.strip())
                    records.append(row)
                    results.append(row)
                return results
            finally:
                for child in contenders.values():
                    if child.poll() is None:
                        child.kill()
                        child.communicate()

        book("init", "study", "10")
        book("init", "other", "10")
        resource = race({name: (name, "A", "synthetic-device", "6") for name in ("study", "other")})
        winners = [row["race"] for row in resource if row["code"] == 0]
        require(len(winners) == 1, "double booking or no reservation")
        require(any(r["code"] == 1 and "reserved by" in r["error"] for r in resource),
                "unexpected reservation failure")
        winner = winners[0]
        require("already active" in book("reserve", winner, "A", "synthetic-device", "6"), "retry changed reservation")
        # A reservation created by the original CLI also blocks a new driver.
        old = book("reserve", winner, "A", "synthetic-device", "6", "--dispatch-once", "persistent", code=3)
        require(json.loads(old)["dispatch"] is False, "pre-existing job was dispatched again")
        book("init", winner, "20", code=1)
        book("reserve", winner, "B", "different-device", "5", code=1)
        book("finish", winner, "A", "4")
        book("finish", winner, "A", "4")
        book("reserve", winner, "A", "synthetic-device", "6", code=1)
        book("reserve", winner, "B", "synthetic-device", "6")
        book("finish", winner, "B", "7")
        book("reserve", winner, "C", "synthetic-device", "1", code=1)
        status = json.loads(book("status"))
        require(sum(row["used"] for row in status["jobs"]) == 11, "lost actual usage")

        # Simulate overlapping controllers, without creating a host Goal or launching work.
        book("init", "handoff", "10")
        identity = ("handoff", "step-1", "synthetic-slot", "6")
        drivers = ("legacy-goal", "persistent")
        attempts = race({d: (*identity, "--dispatch-once", d) for d in drivers})
        require(sorted(r["code"] for r in attempts) == [0, 3], "expected one fresh decision and one replay")
        for row in attempts:
            decision = json.loads(row["output"])
            require(decision["driver"] == row["race"] and decision["dispatch"] is (row["code"] == 0)
                    and decision["reservation"] == ("new" if row["code"] == 0 else "already active"),
                    "inconsistent continuation decision")
        for driver in drivers:
            retry = book("reserve", *identity, "--dispatch-once", driver, code=3)
            require(json.loads(retry)["dispatch"] is False, "lost acknowledgement allowed another dispatch")
        book("reserve", "handoff", "step-1", "other-slot", "6", "--dispatch-once", "persistent", code=1)
        book("reserve", "handoff", "step-2", "other-slot", "5", "--dispatch-once", "legacy-goal", code=1)
        book("finish", "handoff", "step-1", "4")
        for driver in drivers:
            book("reserve", *identity, "--dispatch-once", driver, code=1)
        jobs = [j for j in json.loads(book("status"))["jobs"] if j["campaign"] == "handoff"]
        require(len(jobs) == 1 and jobs[0]["used"] == 4, "continuation changed job count or usage")
        # The other driver can admit a distinct authorized step within the original balance.
        other = next(r["race"] for r in attempts if r["code"] == 3)
        fresh = book("reserve", "handoff", "step-2", "synthetic-slot", "6", "--dispatch-once", other)
        require(json.loads(fresh)["dispatch"] is True, "distinct step was blocked")
        book("finish", "handoff", "step-2", "6")
        jobs = [j for j in json.loads(book("status"))["jobs"] if j["campaign"] == "handoff"]
        require({j["job"]: j["used"] for j in jobs} == {"step-1": 4, "step-2": 6},
                "incorrect cumulative usage after handoff")
    for row in records:
        if row.get("script") == ledger:
            row["script"] = "tools/reservations.py"
    return records


def build(destination):
    target = destination.resolve()
    if target.exists():
        raise ValueError("choose a new output directory")
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=target.parent) as temp:
        stage = Path(temp) / "release"
        stage.mkdir()
        archive = stage / "research-workspace.zip"
        with zipfile.ZipFile(archive, "w") as bundle:
            for name in sorted(FILES):
                entry = zipfile.ZipInfo(name, date_time=(2020, 1, 1, 0, 0, 0))
                entry.create_system = 3
                entry.external_attr = 0o100644 << 16
                bundle.writestr(entry, (ROOT / name).read_bytes(), compress_type=zipfile.ZIP_DEFLATED)
        extracted = stage / "unpacked"
        with zipfile.ZipFile(archive) as bundle:
            require(sorted(bundle.namelist()) == sorted(FILES), "archive member mismatch")
            require(bundle.testzip() is None, "CRC mismatch")
            bundle.extractall(extracted)
        hashes = {name: sha(extracted / name) for name in FILES}
        require(hashes == {name: sha(ROOT / name) for name in FILES}, "extracted content mismatch")
        checks = replay(extracted, stage)
        receipt = {"archive_sha256": sha(archive), "files": hashes, "python": sys.version,
                   "replay": checks, "verified": True}
        (stage / "SHA256SUMS").write_text(receipt["archive_sha256"] + "  research-workspace.zip\n", encoding="ascii")
        (stage / "verification.json").write_text(json.dumps(receipt, indent=2), encoding="utf-8")
        os.rename(stage, target)
    print(target / "verification.json")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("new_output_directory", type=Path)
    build(parser.parse_args().new_output_directory)
