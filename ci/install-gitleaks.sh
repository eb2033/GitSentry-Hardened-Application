#!/usr/bin/env bash
# Installs a pinned Gitleaks release, but only if its SHA-256 matches.
set -euo pipefail
VERSION="8.30.1"
SHA256="551f6fc83ea457d62a0d98237cbad105af8d557003051f41f3e7ca7b3f2470eb"
FILE="gitleaks_${VERSION}_linux_x64.tar.gz"

curl -sSfL -o "/tmp/$FILE" \
  "https://github.com/gitleaks/gitleaks/releases/download/v${VERSION}/${FILE}"
echo "${SHA256}  /tmp/${FILE}" | sha256sum -c -     # stops here if it doesn't match
tar -xzf "/tmp/$FILE" -C /tmp gitleaks
sudo install -m 0755 /tmp/gitleaks /usr/local/bin/gitleaks
gitleaks version
