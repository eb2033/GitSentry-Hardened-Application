#!/usr/bin/env bash
# Installs a pinned Trivy release, but only if its SHA-256 matches.
set -euo pipefail
VERSION="0.77.0"
SHA256="c9504e6ff8184b91e8e7266c84ad8538f76347f1e5488e07cb083855883cd9a6"
FILE="trivy_${VERSION}_Linux-64bit.tar.gz"

curl -sSfL -o "/tmp/$FILE" \
  "https://github.com/aquasecurity/trivy/releases/download/v${VERSION}/${FILE}"
echo "${SHA256}  /tmp/${FILE}" | sha256sum -c -
tar -xzf "/tmp/$FILE" -C /tmp trivy
sudo install -m 0755 /tmp/trivy /usr/local/bin/trivy
trivy --version
