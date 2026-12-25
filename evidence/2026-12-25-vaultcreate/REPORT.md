# Postfiatd VaultCreate evidence pack

Pinned upstream: postfiatorg/postfiatd
`0085a1ff885d6a446369cf73a4430f75af22be55`. All file:line
citations below were taken from a local checkout at that commit
(`grep -n`), paths relative to the upstream tree unless noted.

[ANALISIS] The harness is a synthetic branch model of the cited
rules with synthetic inputs. It does not execute postfiatd, does
not observe a ledger, and makes no live-ledger claims.
[FAKTA] = source-derived from the pinned citation.
[ESTIMASI] = worked example with synthetic inputs.
[ANALISIS] = interpretation of the cited source.

## A1. Format, feature gates, flags

[FAKTA] `ttVAULT_CREATE` is transaction type 65, delegatable,
gated by `featureSingleAssetVault`, marked
`createPseudoAcct | createMPTIssuance | mustModifyVault`, with
required `sfAsset` (MPT supported) and optional
`sfAssetsMaximum`, `sfMPTokenMetadata`, `sfDomainID`,
`sfWithdrawalPolicy`, `sfData`, `sfScale`
(`include/xrpl/protocol/detail/transactions.macro:853-865`).
[FAKTA] The class derives from `Transactor` with `Normal`
consequences and declares checkExtraFeatures, getFlagsMask,
preflight, preclaim, doApply
(`src/xrpld/app/tx/detail/VaultCreate.h:27-49`).
[FAKTA] checkExtraFeatures additionally requires
`featureMPTokensV1` always, and `featurePermissionedDomains`
when `sfDomainID` is present
(`src/xrpld/app/tx/detail/VaultCreate.cpp:40-51`).
[FAKTA] Allowed flags are universal plus `tfVaultPrivate`
(0x00010000) and `tfVaultShareNonTransferable` (0x00020000);
mask is their complement
(`include/xrpl/protocol/TxFlags.h:270-273`;
`VaultCreate.cpp:53-57`).

## A2. Preflight

[FAKTA] `sfData` longer than `maxDataPayloadLength` = 256 is
`temMALFORMED` (`VaultCreate.cpp:61-62`;
`include/xrpl/protocol/Protocol.h:261`).
[FAKTA] `sfWithdrawalPolicy`, if present, must equal
`vaultStrategyFirstComeFirstServe` = 1, else `temMALFORMED`
(`VaultCreate.cpp:64-69`; `Protocol.h:264`).
[FAKTA] `sfDomainID` zero is `temMALFORMED`, and a domain on a
non-private vault (no `tfVaultPrivate`) is `temMALFORMED`
(`VaultCreate.cpp:71-77`).
[FAKTA] Negative `sfAssetsMaximum` is `temMALFORMED`
(`VaultCreate.cpp:79-83`).
[FAKTA] `sfMPTokenMetadata` empty or longer than
`maxMPTokenMetadataLength` = 1024 is `temMALFORMED`
(`VaultCreate.cpp:85-90`; `Protocol.h:254`).
[FAKTA] `sfScale` is only for IOU assets: present with an MPT
or native asset is `temMALFORMED`, and scale above
`vaultMaximumIOUScale` = 18 is `temMALFORMED`
(`VaultCreate.cpp:92-100`; `Protocol.h:271`). Otherwise
preflight returns `tesSUCCESS` (`VaultCreate.cpp:102`).
[ANALISIS] Checks run in the order above; the first failure
wins, so e.g. oversized data masks a bad policy.

## A3. Preclaim

[FAKTA] `canAddHolding` failure is returned unchanged
(`VaultCreate.cpp:110-113`).
[FAKTA] For a non-native asset whose issuer is a pseudo-account
(e.g. another vault's shares or AMM LP tokens), result is
`tecWRONG_ASSET` (`VaultCreate.cpp:115-121`).
[FAKTA] An asset frozen for the vault owner gives `tecFROZEN`
for an IOU issue and `tecLOCKED` otherwise (MPT)
(`VaultCreate.cpp:123-125`).
[FAKTA] A present `sfDomainID` naming a missing permissioned
domain gives `tecOBJECT_NOT_FOUND`
(`VaultCreate.cpp:127-133`).
[FAKTA] If the derived pseudo-account address collides (zero),
result is retryable `terADDRESS_COLLISION`
(`VaultCreate.cpp:135-139`). Otherwise `tesSUCCESS`
(`VaultCreate.cpp:141`).
[ANALISIS] Native asset skips the pseudo-issuer check entirely;
pseudo-issuer is checked before frozen state.

## A4. Apply: vault, pseudo-account, share issuance

[FAKTA] Missing owner account is `tefINTERNAL`
(`VaultCreate.cpp:151-154`); `dirLink` failure passes through
(`VaultCreate.cpp:159-160`). OwnerCount increases by 2 (vault
plus pseudo-account) before the reserve check, and prior
balance below `accountReserve(ownerCount)` is
`tecINSUFFICIENT_RESERVE` (`VaultCreate.cpp:161-165`).
[FAKTA] Pseudo-account creation and `addEmptyHolding` for the
vault asset on the pseudo-account follow, errors passing
through (`VaultCreate.cpp:167-176`).
[FAKTA] Effective scale is 0 for MPT/native assets, else
`sfScale` or default `vaultDefaultIOUScale` = 6
(`VaultCreate.cpp:178-180`; `Protocol.h:267`).
[FAKTA] Share MPT flags: unless `tfVaultShareNonTransferable`,
shares get can-escrow/can-trade/can-transfer; private vaults
add require-auth (`VaultCreate.cpp:182-187`). The share
issuance is created for the pseudo-account at sequence 1 with
that scale, metadata, and domain (`VaultCreate.cpp:193-207`).
[FAKTA] The vault object stores asset, private flag only,
sequence, owner, pseudo-account, zero assets total/available/
loss-unrealized, optional assets-maximum and data, share MPT
ID, withdrawal policy (default first-come-first-serve), and
scale only when non-zero (`VaultCreate.cpp:209-229`).
[FAKTA] The owner is explicitly authorized for the share
MPToken; for private vaults a second authorization marks the
owner authorized, errors passing through
(`VaultCreate.cpp:232-251`). Then the asset is associated and
result is `tesSUCCESS` (`VaultCreate.cpp:253-255`).
[ESTIMASI] Synthetic example: IOU vault, no sfScale, public,
transferable shares -> scale 6 stored, share flags
escrow+trade+transfer, zero balances, policy 1.

## A5. Result codes and negative cases

[FAKTA] Preflight negatives are all `temMALFORMED` (A2).
Preclaim: passthrough from canAddHolding, `tecWRONG_ASSET`,
`tecFROZEN`/`tecLOCKED`, `tecOBJECT_NOT_FOUND`,
`terADDRESS_COLLISION` (A3). Apply: `tefINTERNAL`,
`tecINSUFFICIENT_RESERVE`, and passthrough errors from
dirLink, pseudo-account creation, addEmptyHolding, share
issuance, and MPToken authorization (A4).
[ANALISIS] Unproven here: helper internals (canAddHolding,
isPseudoAccount, isFrozen, createPseudoAccount,
addEmptyHolding, MPTokenIssuanceCreate::create,
authorizeMPToken, associateAsset), reserve amounts, and any
ledger-observed behaviour; the harness models only the branch
structure cited above.

## A6. Reproduce

Run `python3 harness/model.py` from this evidence directory's
parent layout (see README); it rewrites `logs/harness.json`
and `logs/harness.log` deterministically. Verify
`sha256sum -c MANIFEST.sha256`. The pin script
`scripts/verify-upstream-pin.sh` greps the cited anchors in an
upstream checkout at the pinned commit.
