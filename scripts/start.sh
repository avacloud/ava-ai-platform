#!/bin/bash
source "$(dirname "$0")/target.sh"
cf start "$app"
