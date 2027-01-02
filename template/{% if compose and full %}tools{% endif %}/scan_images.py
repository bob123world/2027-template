"""Scan every image in compose.yaml. Fails on critical problems that already have a fix.

Exceptions are in grype.yaml, next to this file.
"""

import ssl
import subprocess
import sys
import tempfile
from pathlib import Path

SCANNER = "anchore/grype:v0.124.0@sha256:4a04a5aa499cf7b31034a7a64adc098d642ab35b76535db878503dfacf8e9a77"
EXCEPTIONS = Path(__file__).resolve().with_name("grype.yaml")


def trusted_certificates() -> str:
    """Return the certificates this computer trusts.

    Virus scanners and company networks can use their own certificate. Containers do not know it, so
    downloads inside the scanner would fail.
    """
    certificates = ssl.create_default_context().get_ca_certs(binary_form=True)
    return "".join(ssl.DER_cert_to_PEM_cert(certificate) for certificate in certificates)


def main() -> int:
    listing = subprocess.run(["docker", "compose", "config", "--images"], check=True, capture_output=True, text=True)
    failed = []
    with tempfile.TemporaryDirectory() as folder:
        scanner = ["docker", "run", "--rm", "--volume", f"{EXCEPTIONS}:/grype.yaml:ro"]
        certificates = trusted_certificates()
        if certificates:
            (Path(folder) / "trusted.pem").write_text(certificates, encoding="ascii")
            scanner += ["--volume", f"{folder}:/certificates:ro", "--env", "SSL_CERT_FILE=/certificates/trusted.pem"]
        for image in sorted(set(listing.stdout.split())):
            print(f"Scanning {image}", flush=True)
            options = ["--config", "/grype.yaml", "--only-fixed", "--fail-on", "critical"]
            scan = [*scanner, SCANNER, f"registry:{image}", *options]
            if subprocess.run(scan).returncode != 0:
                failed.append(image)
    if failed:
        print("Update these images, or check why the scan failed: " + ", ".join(failed))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
