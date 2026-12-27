#!/usr/bin/env bash
set -euo pipefail

# Daily PostgreSQL backup script for single-VPS IEAP deployment.
# Example cron (daily at 02:00 UTC):
#   0 2 * * * /opt/ieap/backend/deploy/scripts/backup-postgres.sh >> /var/log/ieap-backup.log 2>&1

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
BACKUP_DIR="${BACKUP_DIR:-/var/backups/ieap}"
RETENTION_DAYS="${RETENTION_DAYS:-14}"

mkdir -p "$BACKUP_DIR"
cd "$BACKEND_DIR"

set -a
source .env
set +a

TIMESTAMP="$(date -u +%Y%m%d_%H%M%S)"
OUT_FILE="${BACKUP_DIR}/ieap_db_${TIMESTAMP}.sql.gz"

echo "[$(date -u)] Starting PostgreSQL backup -> ${OUT_FILE}"
docker compose -f docker-compose.vps.yml exec -T postgres \
  pg_dump -U "${POSTGRES_USER:-ieap}" "${POSTGRES_DB:-ieap_db}" | gzip > "$OUT_FILE"

echo "[$(date -u)] Pruning backups older than ${RETENTION_DAYS} days..."
find "$BACKUP_DIR" -name "ieap_db_*.sql.gz" -type f -mtime +"$RETENTION_DAYS" -delete

echo "[$(date -u)] Backup complete: $(du -h "$OUT_FILE" | cut -f1)"
