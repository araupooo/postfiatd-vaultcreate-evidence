# INDEX — VaultCreate cases

Pinned postfiatorg/postfiatd `0085a1ff885d6a446369cf73a4430f75af22be55`. Synthetic harness (not executing postfiatd); each case maps to its pinned citation and expected result.

| Case | Citation | Expected | Status |
|---|---|---|---|
| format_tt_vault_create_65_delegatable | transactions.macro:853-865 | 65/delegatable/featureSingleAssetVault | verified |
| extra_features_mpt_v1_off_rejected | VaultCreate.cpp:40-51 | false | verified |
| extra_features_mpt_v1_on_no_domain | VaultCreate.cpp:40-51 | true | verified |
| extra_features_domain_without_perm_domains | VaultCreate.cpp:40-51 | false | verified |
| extra_features_domain_with_perm_domains | VaultCreate.cpp:40-51 | true | verified |
| flags_mask_private_allowed | TxFlags.h:270-273; VaultCreate.cpp:53-57 | allowed | verified |
| flags_mask_nontransferable_allowed | TxFlags.h:270-273 | allowed | verified |
| flags_mask_both_allowed | TxFlags.h:270-273 | allowed | verified |
| flags_mask_unknown_bit_rejected | TxFlags.h:270-273 | rejected | verified |
| preflight_data_at_max_256 | VaultCreate.cpp:61-62; Protocol.h:261 | tesSUCCESS | verified |
| preflight_data_257_malformed | VaultCreate.cpp:61-62 | temMALFORMED | verified |
| preflight_policy_fcfs_ok | VaultCreate.cpp:64-69; Protocol.h:264 | tesSUCCESS | verified |
| preflight_policy_other_malformed | VaultCreate.cpp:64-69 | temMALFORMED | verified |
| preflight_domain_zero_malformed | VaultCreate.cpp:71-77 | temMALFORMED | verified |
| preflight_domain_public_vault_malformed | VaultCreate.cpp:71-77 | temMALFORMED | verified |
| preflight_domain_private_ok | VaultCreate.cpp:71-77 | tesSUCCESS | verified |
| preflight_assets_max_negative | VaultCreate.cpp:79-83 | temMALFORMED | verified |
| preflight_meta_empty_malformed | VaultCreate.cpp:85-90; Protocol.h:254 | temMALFORMED | verified |
| preflight_meta_at_max_1024 | VaultCreate.cpp:85-90 | tesSUCCESS | verified |
| preflight_meta_1025_malformed | VaultCreate.cpp:85-90 | temMALFORMED | verified |
| preflight_scale_iou_at_max_18 | VaultCreate.cpp:92-100; Protocol.h:271 | tesSUCCESS | verified |
| preflight_scale_iou_19_malformed | VaultCreate.cpp:92-100 | temMALFORMED | verified |
| preflight_scale_mpt_malformed | VaultCreate.cpp:92-100 | temMALFORMED | verified |
| preflight_scale_native_malformed | VaultCreate.cpp:92-100 | temMALFORMED | verified |
| preclaim_can_add_holding_passthrough | VaultCreate.cpp:110-113 | passthrough | verified |
| preclaim_pseudo_issuer_iou_wrong_asset | VaultCreate.cpp:115-121 | tecWRONG_ASSET | verified |
| preclaim_pseudo_issuer_mpt_wrong_asset | VaultCreate.cpp:115-121 | tecWRONG_ASSET | verified |
| preclaim_native_skips_pseudo_check | VaultCreate.cpp:115-121 | tesSUCCESS | verified |
| preclaim_frozen_iou_tec_frozen | VaultCreate.cpp:123-125 | tecFROZEN | verified |
| preclaim_frozen_mpt_tec_locked | VaultCreate.cpp:123-125 | tecLOCKED | verified |
| preclaim_domain_missing_object_not_found | VaultCreate.cpp:127-133 | tecOBJECT_NOT_FOUND | verified |
| preclaim_address_collision_retryable | VaultCreate.cpp:135-139 | terADDRESS_COLLISION | verified |
| preclaim_order_pseudo_before_frozen | VaultCreate.cpp:115-125 | tecWRONG_ASSET | verified |
| apply_owner_missing_tef_internal | VaultCreate.cpp:151-154 | tefINTERNAL | verified |
| apply_dir_link_passthrough | VaultCreate.cpp:159-160 | passthrough | verified |
| apply_insufficient_reserve_after_owner_count_plus2 | VaultCreate.cpp:161-165 | tecINSUFFICIENT_RESERVE/+2 | verified |
| apply_add_empty_holding_passthrough | VaultCreate.cpp:167-176 | passthrough | verified |
| apply_iou_default_scale_6 | VaultCreate.cpp:178-180; Protocol.h:267 | scale 6 | verified |
| apply_iou_scale_zero_field_absent | VaultCreate.cpp:178-180,227-228 | scale 0/absent | verified |
| apply_native_scale_zero | VaultCreate.cpp:178-180 | scale 0 | verified |
| apply_transferable_share_flags | VaultCreate.cpp:182-187 | escrow/trade/transfer | verified |
| apply_nontransferable_no_trade_flags | VaultCreate.cpp:182-187 | no flags | verified |
| apply_private_require_auth_and_owner_auth | VaultCreate.cpp:182-187,239-250 | requireAuth+auth | verified |
| apply_private_nontransferable_flags | VaultCreate.cpp:182-187 | requireAuth only | verified |
| apply_vault_zero_balances_default_policy | VaultCreate.cpp:209-229 | 0/0/0/policy1 | verified |
| apply_share_issuance_error_passthrough | VaultCreate.cpp:193-207 | passthrough | verified |
| apply_owner_authorize_error_passthrough | VaultCreate.cpp:232-237 | passthrough | verified |
| apply_private_authorize_error_passthrough | VaultCreate.cpp:239-250 | passthrough | verified |
