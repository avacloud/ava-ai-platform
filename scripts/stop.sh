#!/bin/bash
source "$(dirname "$0")/target.sh"
cf stop "$app"
