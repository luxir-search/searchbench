#!/usr/bin/env bash
source "$(dirname "$0")/engine-common.sh"
stop_pidfile "$(engine_pidfile meilisearch)"
