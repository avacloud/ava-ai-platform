#!/bin/bash
set -eu
export CF_USERNAME=${SAP_BTP_CN40_USER:?} CF_PASSWORD=${SAP_BTP_CN40_PASWD:?}
cf api https://api.cf.cn40.platform.sapcloud.cn
cf auth
cf target -o "${CF_ORG:?}" -s dev
