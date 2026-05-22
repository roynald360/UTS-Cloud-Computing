#!/usr/bin/env bash

# ------------------------------------------------------------
# restore-volume.sh
# ------------------------------------------------------------
# This script restores a previously created backup of the Docker volume
# "db-data" from a tar.gz archive located in the local "backup" folder.
# ------------------------------------------------------------

# Define variables
PROJECT_ROOT="$(dirname "$(realpath "$0")")/.."   # Path to the project root (kompos-app)
BACKUP_DIR="$PROJECT_ROOT/backup"
VOLUME_NAME="db-data"
BACKUP_FILE="$BACKUP_DIR/db-data-backup.tar.gz"

# Check that the backup file exists
if [ ! -f "$BACKUP_FILE" ]; then
  echo "❌ Backup file not found at $BACKUP_FILE"
  exit 1
fi

# Create the Docker volume if it does not exist (docker will create it automatically on mount)
# Ensure any existing volume with the same name is removed to avoid conflicts.
# WARNING: This will delete any current data in the volume.

echo "🔧 Removing any existing volume named $VOLUME_NAME (if present)"
docker volume rm $VOLUME_NAME 2>/dev/null || true

# Restore the volume by running a temporary container that mounts the (new) volume
# and extracts the archive into it.

docker run --rm \
  -v ${VOLUME_NAME}:/volume \
  -v ${BACKUP_DIR}:/backup \
  alpine \
  sh -c "cd /volume && tar xzf /backup/db-data-backup.tar.gz"

echo "✅ Restore completed. Volume $VOLUME_NAME has been populated from $BACKUP_FILE"
