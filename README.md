# Postfiatd VaultCreate evidence pack

VaultCreate transactor rules at a pinned commit: transaction
format (type 65, delegatable, featureSingleAssetVault) plus
featureMPTokensV1 / featurePermissionedDomains extra gates,
private and share-non-transferable flags, preflight data /
withdrawal-policy / domain / assets-maximum / metadata / scale
bounds, preclaim holding, pseudo-issuer, frozen, domain and
address-collision checks, apply pseudo-account and share
issuance creation, scale defaulting, share flags, vault fields,
owner authorization, and result codes.
Evidence: `evidence/2026-12-25-vaultcreate/` (REPORT.md,
INDEX.md, harness/model.py, scripts/verify-upstream-pin.sh,
unedited logs, MANIFEST.sha256, clean-clone transcript
archived in repo; the clean-clone check also runs in CI).
CI: harness, upstream pin, manifest, tamper detection, clean
clone; separate tamper-abort expected-failure workflow.
`ci-evidence.md` at the repository root archives the
verification evidence for this pack.
The harness is a synthetic stdlib model, labelled as not
executing postfiatd or observing a ledger.
