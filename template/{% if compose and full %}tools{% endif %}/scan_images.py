"""Scan every image in compose.yaml. Fails on critical problems that already have a fix."""

import subprocess
import sys

SCANNER = "anchore/grype:v0.124.0@sha256:4a04a5aa499cf7b31034a7a64adc098d642ab35b76535db878503dfacf8e9a77"


def main() -> int:
    listing = subprocess.run(["docker", "compose", "config", "--images"], check=True, capture_output=True, text=True)
    failed = []
    for image in sorted(set(listing.stdout.split())):
        print(f"Scanning {image}", flush=True)
        scan = ["docker", "run", "--rm", SCANNER, f"registry:{image}", "--only-fixed", "--fail-on", "critical"]
        if subprocess.run(scan).returncode != 0:
            failed.append(image)
    if failed:
        print("Update these images, or check why the scan failed: " + ", ".join(failed))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
