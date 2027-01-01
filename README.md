# flotilla

Definition: (n) a fleet of ships or boats. 

## What

A docker-compose file built to let you quickly stand up a usenet stack. 

## Why

Because I can't find an equivalent that I like. The ones I have found are out of date or incomplete in some way. I'll take the best ideas from those and add my own personal touches. 

## Where

Right here. 

## When

When I find time. This is a personal project, not a job. Deadlines are expressly forbidden. 

## How

With my own two hands. And maybe yours. 

## How, Part 2 (Installation)

- Clone the repo
- CD into the folder
- Edit the env file as appropriate for your use-case
- `docker-compose up -d`
- See the .env file for ports for the various downloaders

## How changes reach the NAS (since 2026-09-16)

- Portainer runs this repo as a **git-backed stack**. Portainer's own GitOps polling is **off**
  (it never registered a job). A cron job on the NAS, `flotilla-autodeploy.py`, checks `main`
  every 5 minutes and redeploys the stack through the Portainer API when it moves, so a merge to
  `main` reaches the NAS within about 5 minutes and restarts the stack. Removed services are pruned.
- Images are **pinned** to exact tags. `renovate.json` is configured to open bump PRs on
  Saturday mornings, but Renovate has not opened any yet; bumps are done by hand for now.
  Merging the PR is the upgrade. Watchtower was removed (it cannot talk to Docker 29 and made
  unreviewed changes).
- Secrets and host paths live in the Portainer stack environment, not in git. `.env`
  (gitignored) is the local mirror used by the scripts.
- Drift checks, env sync and the auto-deployer installer are scripts in the `know` repo
  (`nas-portainer`, `nas-autodeploy`); they no longer live in `~/code/nas`.

### LitKeeper

Before deployment, create `litkeeper/data` and `litkeeper/stories` below
`FLOTILLA_DIR` on the Docker host. Make both writable by 1000:1000 with mode
0700. Keep the parent private. Back up both together with the service stopped.
The first includes SQLite, its journal files, logs and the session key. The
second holds the library. Container replacement and Docker volume pruning
leave these host directories intact.

Run `scripts/litkeeper HOST status` with an SSH alias that can run Docker on
the host. It prints only the passkey count and, before enrollment, two
automation flags. It never queries the library or prints response bodies.

Run `scripts/litkeeper HOST open` and visit **http://localhost:15050/**.
Keep the terminal open. Use the same localhost origin each time for passkeys.
Register a passkey under **Settings → Security → Add Passkey** before adding
anything. Leave OPDS off unless separately secured. It bypasses the passkey
lock. No API key is configured. The dedicated bridge allows outbound access
but publishes no host port. Stop the tunnel with Ctrl-C and reopen it after
a redeploy if the container address changes.

### LitKeeper 3.5.3 browse compatibility

The source moved from tables to cards. Before deploying on a fresh host, use
the pinned image to generate the read-only scraper override. Run from the
repository root with FLOTILLA_DIR set to the Docker host config root.

```sh
dir="${FLOTILLA_DIR:?}/litkeeper"
scripts/litkeeper-parser > "$dir/category_scraper.py.new" &&
  chmod 0644 "$dir/category_scraper.py.new" &&
  mv "$dir/category_scraper.py.new" "$dir/category_scraper.py"
docker run --rm --network none -i --user 1000:1000 --entrypoint python \
  -v "$dir/category_scraper.py:/litkeeper/app/services/category_scraper.py:ro" \
  ghcr.io/redwoodstory/litkeeper:3.5.3 - < config/litkeeper/test_cards.py
```

Retest ranked and newest lists when upgrading. Remove this mount when the
release supports both. Otherwise update the generator pin and regenerate
from the matching release before deployment. Keep the file outside the
app-writable data and stories directories.
