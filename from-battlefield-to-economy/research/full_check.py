"""Run the pinned M45 computational replication using an authorized local project archive.

Check inputs only with --check-only. The full replay needs Python 3.11+, NumPy
and SciPy. Use a trusted Python environment. No downloads or archive writes.
The two M45 jobs compare frozen estimates and diagnostics. They do not collect
new source data or regenerate the paper.
"""
import argparse
import csv
import hashlib
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

BASE = Path(__file__).resolve().parent
PIN = "f67dd5568cabd9255dddd58dcd88d1559e675e7659e5f4de0e358ec489cb9281"
RUN = 'import sys,runpy;sys.path.insert(0,".");runpy.run_path(sys.argv[1],run_name="__main__")'


def require(test, message):
    if not test:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def uid(record):
    return sha(json.dumps(record, sort_keys=True, ensure_ascii=False, allow_nan=False,
                          separators=(",", ":")).encode())


def read(path):
    return json.loads(path.read_bytes())


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def manifest():
    data = read(BASE / "inputs.json")
    spec = data["inputs"]
    require(data["run_id"] == PIN == uid(spec), "Unexpected manifest version")
    require(len(spec["files"]) == 104, "Unexpected input count")
    return spec


def checked_file(root, name):
    rel = Path(name)
    require(not rel.is_absolute() and ".." not in rel.parts, "Unsafe input path")
    path = root / rel
    require(path.is_file() and path.resolve() == path, "Missing input or link: " + name)
    return path.read_bytes()


def stage(root, spec, work, sources):
    copied = 0
    for name, fingerprint in spec["files"].items():
        use_zip = sources is not None and (name.endswith(".py") or name.startswith(spec["root"]+"/"))
        if use_zip:
            info = sources.getinfo(name)
            require(info.file_size < 2000000, "Excessive source member size")
            data = sources.read(info)
            copied += 1
        else:
            data = checked_file(root, name)
        require(sha(data) == fingerprint, "Wrong SHA-256: " + name)
        dest = work / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        with dest.open("xb") as stream:
            stream.write(data)
    if sources is not None:
        require(copied == 13, "Unexpected number of code files")
    return copied


def recheck(spec, work):
    for name, fingerprint in spec["files"].items():
        require(sha(checked_file(work, name)) == fingerprint, "Staged file changed: " + name)


def verify(out, job):
    receipt = read(out / "run.json")
    require(receipt["validation"] == job["validation"], "Replication did not pass")
    require(uid(receipt["inputs"]) == receipt["run_id"], "Invalid result receipt")
    require(set(p.name for p in out.iterdir()) == set(job["outputs"]), "Unexpected outputs")
    require(set(receipt["outputs"]) == set(job["outputs"]) - {"run.json"}, "Invalid output list")
    observed = {name: sha(checked_file(out, name)) for name in job["outputs"]}
    for name, fingerprint in receipt["outputs"].items():
        require(observed[name] == fingerprint, "Result fingerprint mismatch: " + name)
    require(observed["dependencies.csv"] == job["outputs"]["dependencies.csv"],
            "Dependency list changed")
    records = rows(out / "comparisons.csv")
    require(len(records) == job["verified_checks"] == receipt["checks"], "Unexpected check count")
    require(uid([[r[key] for key in job["fields"]] for r in records]) == job["reference_sha256"],
            "Check identities or reference values changed")
    for row in records:
        require(row["status"] == "PASS", "Comparison failed")
        if row["difference"] == "":
            require(row["recomputed"] == row["reference"], "Structural comparison failed")
        else:
            error = float(row["difference"])
            require(math.isfinite(error) and abs(error) <= 1e-8, "Absolute error exceeds 1e-8")
    versions = receipt["inputs"]["versions"]
    exact = observed == job["outputs"] and receipt["run_id"] == job["run_id"]
    print(job["script"], len(records), "checks", "run", receipt["run_id"])
    if versions != job["versions"]:
        print("Software differs from original:", versions, "vs", job["versions"])
    if not exact:
        print("Numerical comparisons passed, but output bytes or the environment differ.")
    return exact


def run(root, code_zip, check_only):
    spec = manifest()
    root = root.resolve()
    require(root.is_dir(), "Provide the root directory of a trusted private workspace")
    scratch = Path(tempfile.gettempdir()).resolve()
    require(scratch != root and root not in scratch.parents, "Choose TMPDIR outside the archive")
    with tempfile.TemporaryDirectory(prefix="fbte-private-", dir=scratch) as tmp:
        work = Path(tmp)
        if code_zip:
            with zipfile.ZipFile(code_zip) as bundle:
                copies = stage(root, spec, work, bundle)
        else:
            copies = stage(root, spec, work, None)
        recheck(spec, work)
        print(f"PASS_INPUTS | 104 SHA-256 matches | {copies} inputs from source ZIP", flush=True)
        if check_only:
            return
        require(sys.version_info >= (3, 11), "Full replay needs Python 3.11+, NumPy and SciPy")
        fresh = work / spec["root"]
        exact = True
        for job in spec["jobs"]:
            script = job["script"]
            require(spec["root"] + "/" + script in spec["files"], "Unlisted script")
            out = fresh / job["folder"]
            require(not out.exists(), "Stale results detected")
            # Import only from the isolated interpreter and the verified new tree.
            proc = subprocess.run([sys.executable, "-I", "-B", "-X", "utf8", "-c", RUN, str(fresh / script)],
                                  cwd=fresh, capture_output=True, text=True, encoding="utf-8")
            if proc.returncode:
                raise ValueError(f"{script} failed. Check the trusted archive and Python environment.\n"
                                 + proc.stderr[-1000:])
            recheck(spec, work)
            exact = verify(out, job) and exact
        print(("PASS_BYTE_EXACT" if exact else "PASS_NUMERICAL_ONLY") +
              " | M45 | 11136 + 68 = 11204 checks | 212 contrasts in 200 equations")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", required=True, type=Path, help="Local complete project directory")
    parser.add_argument("--code-zip", type=Path, help="Optional analysis-source.zip for 13 code and design inputs")
    parser.add_argument("--check-only", action="store_true", help="Verify inputs without executing either job")
    args = parser.parse_args()
    try:
        run(args.archive, args.code_zip, args.check_only)
    except (OSError, KeyError, ValueError, zipfile.BadZipFile) as exc:
        parser.exit(1, f"FAIL | {exc}\n")


if __name__ == "__main__":
    main()
