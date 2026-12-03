# Makefile for syncing Flotilla files with remote host

# Remote host and path
REMOTE_HOST := dtz
REMOTE_PATH := /volume1/Flotilla/

# Exclusions
EXCLUDES := --exclude='.flotilla' --exclude='data'

# Rsync options:
# -a : archive (preserves permissions, symlinks, times, etc.)
# -v : verbose
# -z : compress during transfer
# -e ssh : specify remote shell
RSYNC_OPTS := -avz $(EXCLUDES) -e ssh

# Local path (relative to Makefile)
LOCAL_PATH := .

# Python interpreter for helper scripts
PYTHON := python3

.PHONY: push pull inventory deploy redeploy confirm

# Destructive targets run only with CONFIRM=1, e.g. `make deploy CONFIRM=1`.
# The normal path to the NAS is a merge to main: the NAS cron (flotilla-autodeploy.py)
# redeploys within ~5 minutes. To sync the stack env, prefer know's
# `strata run nas-portainer --yes -- env-sync` (shows a diff first).
confirm:
ifneq ($(CONFIRM),1)
	@echo "Refusing: '$(firstword $(MAKECMDGOALS))' is destructive." >&2
	@echo "  pull     - copies the NAS's /volume1/Flotilla tree (incl. .git and .env) over this checkout" >&2
	@echo "  deploy   - REPLACES the whole Portainer stack env with the local .env, then redeploys" >&2
	@echo "  redeploy - DELETES the stack, then recreates it from the local .env" >&2
	@echo "Re-run with CONFIRM=1 if that is what you want." >&2
	@exit 1
endif

## Sync from local to remote (push)
push:
	rsync $(RSYNC_OPTS) $(LOCAL_PATH)/ $(REMOTE_HOST):$(REMOTE_PATH)

## Sync from remote to local (pull)
pull: confirm
	rsync $(RSYNC_OPTS) $(REMOTE_HOST):$(REMOTE_PATH) $(LOCAL_PATH)/

## Snapshot the Portainer host into ./inventory/
inventory:
	$(PYTHON) scripts/portainer_inventory.py

## Create the flotilla stack in Portainer (first run) or redeploy with image pull
deploy: confirm
	$(PYTHON) scripts/portainer_stack_deploy.py

## Force-recreate the flotilla stack (deletes and recreates)
redeploy: confirm
	$(PYTHON) scripts/portainer_stack_deploy.py --force-create
