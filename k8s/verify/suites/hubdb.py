"""Where the suites run their SQL: the CNPG primary of meshsat-hub-main, found at run time.

The suites named the pod meshsat-hub-main-1 until 11 December 2026. The primary
moved to instance 3 when the nodes were rebooted on 4 December, and from that
night every seed and purge statement answered "cannot execute DELETE in a
read-only transaction". Five suites failed for seven nights on what read like
Hub faults (401 on a key that was never inserted, "both replicas inserted" on
rows no purge had removed) and the journey suite passed while leaving its
tenant behind. A pod name is not an address for a primary: ask the operator's
label, and refuse to guess if it does not name exactly one pod.
"""
import subprocess
import sys

CLUSTER = "meshsat-hub-main"
NAMESPACE = "meshsat-hub-db"


def primary(context="notrf01"):
    """The name of the pod that is the primary right now. Exits 2 if that is not exactly one pod."""
    cmd = ["kubectl", "--context", context, "-n", NAMESPACE, "get", "pods",
           "-l", "cnpg.io/cluster=%s,cnpg.io/instanceRole=primary" % CLUSTER,
           "-o", "jsonpath={.items[*].metadata.name}"]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    names = r.stdout.split()
    if r.returncode != 0 or len(names) != 1:
        print("FAIL  hubdb: expected exactly one primary of %s in %s, got %r (rc=%s) %s"
              % (CLUSTER, NAMESPACE, names, r.returncode, r.stderr.strip()[:300]))
        sys.exit(2)
    return names[0]
