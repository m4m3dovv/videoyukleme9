#!/bin/sh
# Automated PostgreSQL backup
BACKUP_DIR="/backups"
DATE=$(date +%Y%m%d_%H%M%S)
FILENAME="videobot_backup_${DATE}.sql.gz"

mkdir -p "$BACKUP_DIR"

PGPASSWORD="$POSTGRES_PASSWORD" pg_dump \
  -h postgres \
  -U "$POSTGRES_USER" \
  -d "$POSTGRES_DB" \
  --no-owner \
  --no-acl \
  | gzip > "$BACKUP_DIR/$FILENAME"

echo "[$(date)] Backup yaradıldı: $FILENAME"

# Keep only last 30 backups
ls -t "$BACKUP_DIR"/videobot_backup_*.sql.gz | tail -n +31 | xargs -r rm
echo "[$(date)] Köhnə backup-lar silindi"
