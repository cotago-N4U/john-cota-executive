#!/bin/sh
# Copy shared/brand.css into both site roots (main site and portfolio).
set -e
cd "$(dirname "$0")/.."
cp shared/brand.css brand.css
cp shared/brand.css portfolio/brand.css
echo "synced shared/brand.css -> brand.css, portfolio/brand.css"
