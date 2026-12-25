#!/bin/sh
# Build locally and publish the static site. Needs SSH key login to the server.
#   sh tools/deploy.sh            check, build, upload a new release, switch to it, smoke test
#   sh tools/deploy.sh rollback   switch back to the release before the current one
#   sh tools/deploy.sh releases   list releases, the live one marked with *
#   sh tools/deploy.sh setup      install or update the nginx site (first time, or after editing deploy/)
# The server address is not committed: put DEPLOY_HOST=user@server in deploy/.env (ignored by git).
set -eu
cd "$(dirname "$0")/.."
[ -f deploy/.env ] && . deploy/.env
: "${DEPLOY_HOST:?set DEPLOY_HOST in deploy/.env}"
base=/opt/career-research
domain=career-research.yiannischen.dev
keep=5
on() { ssh -o BatchMode=yes "$DEPLOY_HOST" "$@"; }

# Asks nginx on the server itself, so it works whether or not Cloudflare is pointed at it yet.
smoke() {
  for p in / /learning /companies /companies/amazon /products /jobs /strategy; do
    code=$(on "curl -sk -o /dev/null -w '%{http_code}' --resolve $domain:8443:127.0.0.1 https://$domain:8443$p")
    [ "$code" = 200 ] || { echo "smoke test failed: $p returned $code"; return 1; }
  done
  echo "origin ok"
}
switch() { on "ln -sfn $base/releases/$1 $base/current.new && mv -Tf $base/current.new $base/current"; }
live() { on "basename \"\$(readlink -f $base/current)\" 2>/dev/null || true"; }

case "${1:-deploy}" in
  setup)
    conf=/etc/nginx/conf.d/zz-career-research.conf
    on "mkdir -p $base/releases && cp -f $conf /root/zz-career-research.conf.bak 2>/dev/null || true"
    on "cat > $conf" < deploy/nginx-career-research.conf
    # reload keeps the other sites on this nginx running; a bad config is put back before any reload
    on "nginx -t && systemctl reload nginx || { if [ -f /root/zz-career-research.conf.bak ]; then cp /root/zz-career-research.conf.bak $conf; else rm -f $conf; fi; exit 1; }"
    echo "nginx site installed"
    ;;
  releases)
    now=$(live)
    on "ls -1 $base/releases" | while read -r r; do [ "$r" = "$now" ] && echo "* $r" || echo "  $r"; done
    ;;
  rollback)
    now=$(live)
    previous=$(on "ls -1 $base/releases" | awk -v now="$now" '$0 == now {print last; exit} {last = $0}')
    [ -n "$previous" ] || { echo "no earlier release"; exit 1; }
    switch "$previous"
    echo "rolled back to $previous"
    smoke
    ;;
  deploy)
    sh tools/verify.sh --ci
    sha=$(git rev-parse --short HEAD)
    [ -z "$(git status --porcelain)" ] || sha="$sha-dirty"
    release="$(date -u +%Y%m%d-%H%M%S)-$sha"
    before=$(live)
    on "mkdir -p $base/releases/$release"
    # tar over ssh: the rsync shipped with macOS lacks the options a plain upload needs
    if ! COPYFILE_DISABLE=1 tar -C website/app/dist --no-xattrs -czf - . | on "tar -xzf - -C $base/releases/$release && chown -R root:root $base/releases/$release && chmod -R u=rwX,go=rX $base/releases/$release"; then
      on "rm -rf -- $base/releases/$release"; echo "upload failed; the live site is unchanged"; exit 1
    fi
    switch "$release"
    if ! smoke; then
      [ -n "$before" ] && switch "$before" && echo "switched back to $before"
      exit 1
    fi
    on "cd $base/releases && ls -1 | head -n -$keep | xargs -r rm -rf --"
    echo "deployed $release"
    curl -s -o /dev/null -w "https://$domain/learning -> %{http_code}\n" --max-time 30 "https://$domain/learning" || true
    ;;
  *) echo "usage: sh tools/deploy.sh [deploy|rollback|releases|setup]"; exit 2 ;;
esac
