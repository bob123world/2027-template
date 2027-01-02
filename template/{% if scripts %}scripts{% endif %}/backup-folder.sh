#!/usr/bin/env bash
# Saves a folder as a tar.gz file with the date and time in its name.
set -euo pipefail

usage() {
    echo "Usage: backup-folder.sh [--dry-run] SOURCE DESTINATION"
    echo "  --dry-run  Show what would happen, without changing anything"
}

dry_run=false
case "${1:-}" in
-h | --help)
    usage
    exit 0
    ;;
--dry-run)
    dry_run=true
    shift
    ;;
esac

if [[ $# -ne 2 ]]; then
    usage >&2
    exit 2
fi

if [[ ! -d "$1" ]]; then
    echo "Source folder not found: $1" >&2
    exit 1
fi

source_folder=$(cd -- "$1" && pwd)
destination=$2
archive="$destination/$(basename -- "$source_folder")-$(date +%Y%m%d-%H%M%S).tar.gz"

if [[ "$dry_run" == true ]]; then
    echo "Would save $source_folder as $archive"
    exit 0
fi

mkdir -p -- "$destination"
tar -czf "$archive" -C "$(dirname -- "$source_folder")" -- "$(basename -- "$source_folder")"
echo "$archive"
