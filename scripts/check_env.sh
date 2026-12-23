#!/bin/bash
source "$(dirname "$0")/target.sh"
cf target
cf apps
cf routes
cf domains
cf buildpacks
org_id=$(cf org "$CF_ORG" --guid)
cf curl "/v3/organizations/$org_id/usage_summary"
quota=$(cf curl "/v3/organizations/$org_id" | python3 -c 'import sys,json;print(json.load(sys.stdin)["relationships"]["quota"]["data"]["guid"])')
cf curl "/v3/organization_quotas/$quota"
cf network-policies
