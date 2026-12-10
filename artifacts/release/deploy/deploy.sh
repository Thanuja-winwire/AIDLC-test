#!/usr/bin/env bash
# Builds a package of code/, uploads it to S3 and installs it on the server through Systems Manager.
set -euo pipefail

SHA="$(git -C "$AIDLC_WORKSPACE" rev-parse --short HEAD 2>/dev/null || date +%s)"
BUCKET="$TF_OUT_RELEASES_BUCKET"
INSTANCE="$TF_OUT_INSTANCE_ID"
PREFIX="releases/$SHA-$(date +%s)"

echo "Step 1/5: packaging code/ (commit $SHA)"
TMP="$(mktemp -d)"
mkdir -p "$TMP/pkg"
tar -C "$AIDLC_WORKSPACE/code" \
  --exclude='__pycache__' --exclude='*.pyc' --exclude='.venv' --exclude='venv' \
  --exclude='*.db' --exclude='tests' --exclude='.pytest_cache' -cf - . | tar -C "$TMP/pkg" -xf -
tar -C "$TMP/pkg" -czf "$TMP/app.tar.gz" .

echo "Step 2/5: writing the install script"
cat > "$TMP/remote-deploy.sh" <<'REMOTE'
#!/usr/bin/env bash
set -euo pipefail
BUCKET="$1"; PREFIX="$2"; REGION="$3"
APP=bookmark-manager
BASE=/opt/$APP
REL="$BASE/releases/$(date +%s)"
DATA=/var/lib/$APP

dnf install -y python3 python3-pip >/dev/null
id -u $APP >/dev/null 2>&1 || useradd --system --home-dir $BASE --shell /sbin/nologin $APP
mkdir -p "$REL" "$DATA"
aws s3 cp "s3://$BUCKET/$PREFIX/app.tar.gz" /tmp/app.tar.gz --region "$REGION"
tar -xzf /tmp/app.tar.gz -C "$REL"
python3 -m venv "$REL/.venv"
"$REL/.venv/bin/pip" install --quiet --upgrade pip
grep -viE '^(pytest|httpx)' "$REL/requirements.txt" > "$REL/requirements-prod.txt"
"$REL/.venv/bin/pip" install --quiet -r "$REL/requirements-prod.txt"
ln -sfn "$REL" "$BASE/current"
chown -R $APP:$APP "$BASE" "$DATA"

cat > /etc/$APP.env <<ENV
BOOKMARKS_DB=$DATA/bookmarks.db
ENV
chmod 600 /etc/$APP.env

cat > /etc/systemd/system/$APP.service <<UNIT
[Unit]
Description=Bookmark Manager
After=network.target

[Service]
User=$APP
WorkingDirectory=$BASE/current
EnvironmentFile=/etc/$APP.env
ExecStart=$BASE/current/.venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 80
Restart=always
AmbientCapabilities=CAP_NET_BIND_SERVICE

[Install]
WantedBy=multi-user.target
UNIT

systemctl daemon-reload
systemctl enable $APP >/dev/null 2>&1
systemctl restart $APP
sleep 3
systemctl is-active $APP
echo "Deployed $REL"
REMOTE

echo "Step 3/5: uploading to s3://$BUCKET/$PREFIX/"
aws s3 cp "$TMP/app.tar.gz" "s3://$BUCKET/$PREFIX/app.tar.gz" --only-show-errors
aws s3 cp "$TMP/remote-deploy.sh" "s3://$BUCKET/$PREFIX/remote-deploy.sh" --only-show-errors

echo "Step 4/5: waiting for the server to register with Systems Manager"
for i in $(seq 1 40); do
  N=$(aws ssm describe-instance-information --filters "Key=InstanceIds,Values=$INSTANCE" \
      --query 'length(InstanceInformationList)' --output text || echo 0)
  [ "$N" = "1" ] && break
  echo "  not registered yet ($i/40)"; sleep 10
done
[ "$N" = "1" ] || { echo "Server never registered with Systems Manager"; exit 1; }

echo "Step 5/5: installing on the server"
CMD="aws s3 cp s3://$BUCKET/$PREFIX/remote-deploy.sh /tmp/remote-deploy.sh --region $AIDLC_REGION && bash /tmp/remote-deploy.sh $BUCKET $PREFIX $AIDLC_REGION"
CID=$(aws ssm send-command --instance-ids "$INSTANCE" --document-name AWS-RunShellScript \
  --parameters "commands=[\"$CMD\"]" --timeout-seconds 900 --query 'Command.CommandId' --output text)
STATUS=InProgress
for i in $(seq 1 90); do
  STATUS=$(aws ssm get-command-invocation --command-id "$CID" --instance-id "$INSTANCE" \
    --query 'Status' --output text 2>/dev/null || echo Pending)
  case "$STATUS" in Success|Failed|Cancelled|TimedOut) break;; esac
  sleep 10
done
aws ssm get-command-invocation --command-id "$CID" --instance-id "$INSTANCE" \
  --query '[StandardOutputContent,StandardErrorContent]' --output text || true
[ "$STATUS" = "Success" ] || { echo "Remote install finished with status $STATUS"; exit 1; }
rm -rf "$TMP"
echo "Deployment step finished."
