#!/usr/bin/env bash

# ------------------------------------------------------------
# backup-volume.sh
# ------------------------------------------------------------
# This script creates a backup of the Docker volume "db-data"
# and stores it as a tar.gz archive inside the local "backup" folder.
# ------------------------------------------------------------

# Define variables
PROJECT_ROOT="$(dirname "$(realpath "$0")")/.."   # Path to the project root (kompos-app)
BACKUP_DIR="$PROJECT_ROOT/backup"
VOLUME_NAME="db-data"
BACKUP_FILE="$BACKUP_DIR/db-data-backup.tar.gz"

# Ensure the backup directory exists
mkdir -p "$BACKUP_DIR"

# Run a temporary container that mounts the volume and creates a tar.gz archive.
# -v ${VOLUME_NAME}:/volume mounts the Docker volume at /volume inside the container.
# -v ${BACKUP_DIR}:/backup mounts the host backup directory.
# The tar command archives the contents of /volume and writes to /backup.

docker run --rm \
  -v ${VOLUME_NAME}:/volume \
  -v ${BACKUP_DIR}:/backup \
  alpine \
  sh -c "cd /volume && tar czf /backup/db-data-backup.tar.gz ."

# Verify that the backup file was created
if [ -f "$BACKUP_FILE" ]; then
  echo "✅ Backup created successfully at $BACKUP_FILE"
else
  echo "❌ Backup failed. File not found."
fi
