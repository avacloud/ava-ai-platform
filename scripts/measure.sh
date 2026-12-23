#!/bin/bash
source "$(dirname "$0")/target.sh"
case "$service" in ocr|embedding) ;; *) exit 2 ;; esac
code=$(base64 <tests/worker.py | tr -d '\n')
cf run-task "$app" -m 2G -k 2G --name measure --command "du -sh .; echo $code | base64 -d | PYTHONPATH=vendor python3 - $service"
