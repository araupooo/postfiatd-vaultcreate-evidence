#!/bin/sh
# Verify cited anchors exist in an upstream checkout at the pinned commit.
# Usage: verify-upstream-pin.sh [upstream-dir]
set -eu
PIN=0085a1ff885d6a446369cf73a4430f75af22be55
UP="${1:-upstream}"
if [ -d "$UP/.git" ]; then
  HEAD=$(git -C "$UP" rev-parse HEAD)
  [ "$HEAD" = "$PIN" ] || { echo "HEAD $HEAD != pin $PIN"; exit 1; }
fi
CPP="$UP/src/xrpld/app/tx/detail/VaultCreate.cpp"
H="$UP/src/xrpld/app/tx/detail/VaultCreate.h"
grep -q "VaultCreate::checkExtraFeatures" "$CPP"
grep -q "featureMPTokensV1" "$CPP"
grep -q "featurePermissionedDomains" "$CPP"
grep -q "tfVaultCreateMask" "$CPP"
grep -q "vaultStrategyFirstComeFirstServe" "$CPP"
grep -q "tecWRONG_ASSET" "$CPP"
grep -q "tecOBJECT_NOT_FOUND" "$CPP"
grep -q "terADDRESS_COLLISION" "$CPP"
grep -q "tecINSUFFICIENT_RESERVE" "$CPP"
grep -q "class VaultCreate" "$H"
grep -q "ttVAULT_CREATE, 65" "$UP/include/xrpl/protocol/detail/transactions.macro"
grep -q "vaultMaximumIOUScale = 18" "$UP/include/xrpl/protocol/Protocol.h"
grep -q "vaultDefaultIOUScale = 6" "$UP/include/xrpl/protocol/Protocol.h"
grep -q "maxDataPayloadLength = 256" "$UP/include/xrpl/protocol/Protocol.h"
grep -q "maxMPTokenMetadataLength = 1024" "$UP/include/xrpl/protocol/Protocol.h"
grep -q "tfVaultPrivate               = 0x00010000" "$UP/include/xrpl/protocol/TxFlags.h"
echo "pin anchors OK at $PIN"
