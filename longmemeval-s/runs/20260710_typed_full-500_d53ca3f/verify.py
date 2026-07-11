#!/usr/bin/env python3
# MMPM benchmark bundle verifier — standalone, stdlib only, no network.
# Verifies THIS directory: file integrity (SHA256SUMS), manifest binding,
# and the Merkle seal. FAIL-CLOSED: any anomaly => exit 1. Only the exact
# expected state => exit 0. Spec: see VERIFY.md (reimplement freely).
#
# Trust chain: SHA256SUMS pins manifest.json; manifest.json pins every sealed
# file and the merkle_root. SHA256SUMS itself is pinned by the results repo's
# git history and the published hash of this file (see VERIFY.md).
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SCHEMA = "mmpm.longmemeval.run-manifest/v1"
SELF = {"verify.py", "VERIFY.md"}  # generated post-seal; pinned externally

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def sha256_str(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()

def merkle_root(files_map):
    # leaf = sha256('leaf:' + '<name>:<hash>'), leaves sorted by that string;
    # parent = sha256('node:' + left + right); odd node pairs with itself.
    leaves = sorted("%s:%s" % (n, h) for n, h in files_map.items())
    level = [sha256_str("leaf:" + l) for l in leaves]
    if not level:
        level = [sha256_str("")]
    while len(level) > 1:
        nxt = []
        for i in range(0, len(level), 2):
            a = level[i]
            b = level[i + 1] if i + 1 < len(level) else level[i]
            nxt.append(sha256_str("node:" + a + b))
        level = nxt
    return level[0]

def main():
    os.chdir(HERE)
    problems = []
    checks = 0

    # -- load the two roots of the trust chain ------------------------------
    try:
        manifest = json.load(open("manifest.json"))
    except Exception as e:
        print("TAMPERED / BROKEN - cannot read manifest.json: %s" % e)
        return 1
    if manifest.get("schema") != SCHEMA:
        print("REFUSING - unknown manifest schema %r (this verifier checks %r)"
              % (manifest.get("schema"), SCHEMA))
        return 1
    try:
        sums = {}
        for line in open("SHA256SUMS"):
            line = line.rstrip("\n")
            if not line.strip():
                continue
            h, name = line[:64], line[66:].lstrip("* ")
            if len(h) != 64 or not name:
                problems.append("SHA256SUMS: malformed line: %r" % line)
                continue
            sums[name] = h
    except Exception as e:
        print("TAMPERED / BROKEN - cannot read SHA256SUMS: %s" % e)
        return 1
    if not sums:
        problems.append("SHA256SUMS is empty - nothing to verify (fail-closed)")

    files_map = manifest.get("files") or {}
    if not files_map:
        problems.append("manifest.files is empty - nothing sealed (fail-closed)")

    # -- [1] every SHA256SUMS entry exists on disk and matches --------------
    for name, h in sorted(sums.items()):
        checks += 1
        if not os.path.isfile(name):
            problems.append("missing file listed in SHA256SUMS: %s" % name)
        elif sha256_file(name) != h:
            problems.append("hash mismatch (disk vs SHA256SUMS): %s" % name)
        # SHA256SUMS and manifest must agree where they overlap
        if name != "manifest.json" and name in files_map and files_map[name] != h:
            problems.append("hash mismatch (SHA256SUMS vs manifest): %s" % name)

    # -- [2] no unexpected files (a planted file is a tamper) ---------------
    for name in sorted(os.listdir(".")):
        if os.path.isdir(name) or name in SELF or name == "SHA256SUMS":
            continue
        if name not in sums:
            problems.append("unexpected file not covered by SHA256SUMS: %s" % name)

    # -- [3] manifest-listed files present on disk must match the manifest --
    attested_only = []
    for name, h in sorted(files_map.items()):
        if os.path.isfile(name):
            checks += 1
            if sha256_file(name) != h:
                problems.append("hash mismatch (disk vs manifest): %s" % name)
        else:
            attested_only.append(name)  # sealed but not shipped: OK by design

    # -- [4] the Merkle seal -------------------------------------------------
    checks += 1
    root = merkle_root(files_map)
    if root != manifest.get("merkle_root"):
        problems.append("Merkle root mismatch: recomputed %s… != manifest %s…"
                        % (root[:12], str(manifest.get("merkle_root"))[:12]))

    # -- verdict (fail-closed: no checks == failure) -------------------------
    rid = manifest.get("run_id", "?")
    if problems or checks == 0:
        print("MMPM benchmark bundle - %s" % rid)
        for p in problems or ["no checks executed (fail-closed)"]:
            print("  FAIL %s" % p)
        print("\nTAMPERED - do not trust this bundle.")
        return 1

    print("MMPM benchmark bundle - %s" % rid)
    print("  [1/3] File integrity .... %d/%d files match SHA256SUMS      OK"
          % (len(sums), len(sums)))
    print("  [2/3] Seal (Merkle) ..... recomputed == manifest.merkle_root OK")
    ds = manifest.get("dataset") or {}
    g = manifest.get("git") or {}
    print("  [3/3] Provenance ........ dataset sha256 %s… (%s)"
          % (str(ds.get("sha256"))[:12], ds.get("source", "?")))
    print("        git %s (%s) - reader %s - judged: %s"
          % (g.get("short", "?"), "dirty" if g.get("dirty") else "clean",
             (manifest.get("reader") or {}).get("model", "?"),
             (manifest.get("judge") or {}).get("official_accuracy", "not yet")))
    if attested_only:
        print("        note: %d sealed file(s) attested by the manifest but not"
              " shipped in this subset: %s" % (len(attested_only), ", ".join(attested_only)))
    print("\nVERIFIED - these files are exactly what was sealed.")
    print("This proves nothing was altered after sealing - NOT that the run was")
    print("honest. To reproduce the score yourself with the benchmark author's")
    print("own grader (see VERIFY.md for setup):")
    print("  python3 evaluate_qa.py gpt-4o hypotheses.jsonl longmemeval_s_cleaned.json")
    return 0

if __name__ == "__main__":
    sys.exit(main())
