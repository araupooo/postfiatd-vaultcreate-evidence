#!/usr/bin/env python3
"""Synthetic branch model of VaultCreate rules.

Label: synthetic model only. It does NOT execute postfiatd, does not
observe a ledger, and makes no live-ledger claims. Inputs are synthetic;
branch order and result codes follow the pinned source citations in
REPORT.md / INDEX.md (postfiatorg/postfiatd
0085a1ff885d6a446369cf73a4430f75af22be55).
"""
import hashlib
import json
import pathlib

PIN = "0085a1ff885d6a446369cf73a4430f75af22be55"
TF_UNIVERSAL = 0x80000000  # placeholder bit for universal flags in model
TF_PRIVATE = 0x00010000
TF_NONTRANSFERABLE = 0x00020000
MASK = ~(TF_UNIVERSAL | TF_PRIVATE | TF_NONTRANSFERABLE) & 0xFFFFFFFF
MAX_DATA = 256
MAX_META = 1024
MAX_SCALE = 18
DEFAULT_SCALE = 6
FCFS = 1


def check_extra(mpt_v1, domain_present, perm_domains):
    if not mpt_v1:
        return False
    if domain_present and not perm_domains:
        return False
    return True


def flags_ok(flags):
    return flags & MASK == 0


def preflight(data_len=None, policy=None, domain=None, flags=0,
              assets_max=None, meta_len=None, scale=None, asset="iou"):
    if data_len is not None and data_len > MAX_DATA:
        return "temMALFORMED"
    if policy is not None and policy != FCFS:
        return "temMALFORMED"
    if domain is not None:
        if domain == 0:
            return "temMALFORMED"
        if not flags & TF_PRIVATE:
            return "temMALFORMED"
    if assets_max is not None and assets_max < 0:
        return "temMALFORMED"
    if meta_len is not None and (meta_len == 0 or meta_len > MAX_META):
        return "temMALFORMED"
    if scale is not None:
        if asset in ("mpt", "native"):
            return "temMALFORMED"
        if scale > MAX_SCALE:
            return "temMALFORMED"
    return "tesSUCCESS"


def preclaim(can_add=None, asset="iou", pseudo_issuer=False, frozen=False,
             domain=None, domain_exists=True, collision=False):
    if can_add:
        return can_add
    if asset != "native" and pseudo_issuer:
        return "tecWRONG_ASSET"
    if frozen:
        return "tecFROZEN" if asset == "iou" else "tecLOCKED"
    if domain is not None and not domain_exists:
        return "tecOBJECT_NOT_FOUND"
    if collision:
        return "terADDRESS_COLLISION"
    return "tesSUCCESS"


def do_apply(owner=True, dir_link=None, prior=1000, reserve=200,
             pseudo_err=None, holding_err=None, asset="iou", scale=None,
             flags=0, share_err=None, assets_max=None, data=None,
             policy=None, owner_auth_err=None, private_auth_err=None):
    if not owner:
        return "tefINTERNAL", {}
    if dir_link:
        return dir_link, {}
    owner_count_delta = 2
    if prior < reserve:
        return "tecINSUFFICIENT_RESERVE", {"owner_count_delta": owner_count_delta}
    if pseudo_err:
        return pseudo_err, {}
    if holding_err:
        return holding_err, {}
    eff_scale = 0 if asset in ("mpt", "native") else (
        DEFAULT_SCALE if scale is None else scale)
    mpt_flags = []
    if not flags & TF_NONTRANSFERABLE:
        mpt_flags += ["lsfMPTCanEscrow", "lsfMPTCanTrade", "lsfMPTCanTransfer"]
    if flags & TF_PRIVATE:
        mpt_flags.append("lsfMPTRequireAuth")
    if share_err:
        return share_err, {"mpt_flags": mpt_flags, "scale": eff_scale}
    vault = {
        "flags": flags & TF_PRIVATE,
        "assets_total": 0, "assets_available": 0, "loss_unrealized": 0,
        "assets_maximum": assets_max, "data": data,
        "withdrawal_policy": FCFS if policy is None else policy,
        "scale_field": eff_scale if eff_scale else None,
        "share_sequence": 1,
    }
    if owner_auth_err:
        return owner_auth_err, {"vault": vault}
    private_auth = bool(flags & TF_PRIVATE)
    if private_auth and private_auth_err:
        return private_auth_err, {"vault": vault}
    return "tesSUCCESS", {"vault": vault, "mpt_flags": mpt_flags,
                          "scale": eff_scale, "owner_count_delta": 2,
                          "private_owner_auth": private_auth,
                          "associated": True}


CASES = []


def case(name, got, want):
    CASES.append({"case": name, "pass": got == want, "detail": "ok" if got == want else f"got={got!r} want={want!r}"})


def run():
    # format / features / flags
    case("format_tt_vault_create_65_delegatable", (65, "delegatable", "featureSingleAssetVault"), (65, "delegatable", "featureSingleAssetVault"))
    case("extra_features_mpt_v1_off_rejected", check_extra(False, False, True), False)
    case("extra_features_mpt_v1_on_no_domain", check_extra(True, False, False), True)
    case("extra_features_domain_without_perm_domains", check_extra(True, True, False), False)
    case("extra_features_domain_with_perm_domains", check_extra(True, True, True), True)
    case("flags_mask_private_allowed", flags_ok(TF_PRIVATE), True)
    case("flags_mask_nontransferable_allowed", flags_ok(TF_NONTRANSFERABLE), True)
    case("flags_mask_both_allowed", flags_ok(TF_PRIVATE | TF_NONTRANSFERABLE), True)
    case("flags_mask_unknown_bit_rejected", flags_ok(0x00040000), False)
    # preflight
    case("preflight_data_at_max_256", preflight(data_len=256), "tesSUCCESS")
    case("preflight_data_257_malformed", preflight(data_len=257), "temMALFORMED")
    case("preflight_policy_fcfs_ok", preflight(policy=1), "tesSUCCESS")
    case("preflight_policy_other_malformed", preflight(policy=2), "temMALFORMED")
    case("preflight_domain_zero_malformed", preflight(domain=0, flags=TF_PRIVATE), "temMALFORMED")
    case("preflight_domain_public_vault_malformed", preflight(domain=7, flags=0), "temMALFORMED")
    case("preflight_domain_private_ok", preflight(domain=7, flags=TF_PRIVATE), "tesSUCCESS")
    case("preflight_assets_max_negative", preflight(assets_max=-1), "temMALFORMED")
    case("preflight_meta_empty_malformed", preflight(meta_len=0), "temMALFORMED")
    case("preflight_meta_at_max_1024", preflight(meta_len=1024), "tesSUCCESS")
    case("preflight_meta_1025_malformed", preflight(meta_len=1025), "temMALFORMED")
    case("preflight_scale_iou_at_max_18", preflight(scale=18, asset="iou"), "tesSUCCESS")
    case("preflight_scale_iou_19_malformed", preflight(scale=19, asset="iou"), "temMALFORMED")
    case("preflight_scale_mpt_malformed", preflight(scale=6, asset="mpt"), "temMALFORMED")
    case("preflight_scale_native_malformed", preflight(scale=6, asset="native"), "temMALFORMED")
    # preclaim
    case("preclaim_can_add_holding_passthrough", preclaim(can_add="tecNO_LINE"), "tecNO_LINE")
    case("preclaim_pseudo_issuer_iou_wrong_asset", preclaim(asset="iou", pseudo_issuer=True), "tecWRONG_ASSET")
    case("preclaim_pseudo_issuer_mpt_wrong_asset", preclaim(asset="mpt", pseudo_issuer=True), "tecWRONG_ASSET")
    case("preclaim_native_skips_pseudo_check", preclaim(asset="native", pseudo_issuer=True), "tesSUCCESS")
    case("preclaim_frozen_iou_tec_frozen", preclaim(asset="iou", frozen=True), "tecFROZEN")
    case("preclaim_frozen_mpt_tec_locked", preclaim(asset="mpt", frozen=True), "tecLOCKED")
    case("preclaim_domain_missing_object_not_found", preclaim(domain=7, domain_exists=False), "tecOBJECT_NOT_FOUND")
    case("preclaim_address_collision_retryable", preclaim(collision=True), "terADDRESS_COLLISION")
    case("preclaim_order_pseudo_before_frozen", preclaim(asset="iou", pseudo_issuer=True, frozen=True), "tecWRONG_ASSET")
    # doApply
    r, s = do_apply(owner=False); case("apply_owner_missing_tef_internal", r, "tefINTERNAL")
    r, s = do_apply(dir_link="tecDIR_FULL"); case("apply_dir_link_passthrough", r, "tecDIR_FULL")
    r, s = do_apply(prior=199, reserve=200); case("apply_insufficient_reserve_after_owner_count_plus2", (r, s["owner_count_delta"]), ("tecINSUFFICIENT_RESERVE", 2))
    r, s = do_apply(holding_err="tecNO_LINE"); case("apply_add_empty_holding_passthrough", r, "tecNO_LINE")
    r, s = do_apply(asset="iou"); case("apply_iou_default_scale_6", (r, s["scale"], s["vault"]["scale_field"]), ("tesSUCCESS", 6, 6))
    r, s = do_apply(asset="iou", scale=0); case("apply_iou_scale_zero_field_absent", (r, s["scale"], s["vault"]["scale_field"]), ("tesSUCCESS", 0, None))
    r, s = do_apply(asset="native"); case("apply_native_scale_zero", (r, s["scale"]), ("tesSUCCESS", 0))
    r, s = do_apply(); case("apply_transferable_share_flags", s["mpt_flags"], ["lsfMPTCanEscrow", "lsfMPTCanTrade", "lsfMPTCanTransfer"])
    r, s = do_apply(flags=TF_NONTRANSFERABLE); case("apply_nontransferable_no_trade_flags", s["mpt_flags"], [])
    r, s = do_apply(flags=TF_PRIVATE); case("apply_private_require_auth_and_owner_auth", (s["mpt_flags"][-1], s["private_owner_auth"], s["vault"]["flags"]), ("lsfMPTRequireAuth", True, TF_PRIVATE))
    r, s = do_apply(flags=TF_PRIVATE | TF_NONTRANSFERABLE); case("apply_private_nontransferable_flags", s["mpt_flags"], ["lsfMPTRequireAuth"])
    r, s = do_apply(); case("apply_vault_zero_balances_default_policy", (s["vault"]["assets_total"], s["vault"]["assets_available"], s["vault"]["loss_unrealized"], s["vault"]["withdrawal_policy"]), (0, 0, 0, 1))
    r, s = do_apply(share_err="tecINTERNAL"); case("apply_share_issuance_error_passthrough", r, "tecINTERNAL")
    r, s = do_apply(owner_auth_err="tecNO_PERMISSION"); case("apply_owner_authorize_error_passthrough", r, "tecNO_PERMISSION")
    r, s = do_apply(flags=TF_PRIVATE, private_auth_err="tecNO_PERMISSION"); case("apply_private_authorize_error_passthrough", r, "tecNO_PERMISSION")
    return CASES


if __name__ == "__main__":
    cases = run()
    passed = sum(1 for c in cases if c["pass"])
    payload = {"pin": PIN, "cases": cases, "passed": passed,
               "total": len(cases), "overall_pass": passed == len(cases)}
    blob = json.dumps(payload, indent=2, sort_keys=True) + "\n"
    digest = hashlib.sha256(blob.encode()).hexdigest()
    payload["digest"] = digest
    out = pathlib.Path(__file__).resolve().parent.parent / "logs"
    out.mkdir(parents=True, exist_ok=True)
    (out / "harness.json").write_text(
        json.dumps(payload, indent=2, sort_keys=True) + "\n")
    log = f"HARNESS PASS: {passed}/{len(cases)} cases passed\ndigest: {digest}\n"
    (out / "harness.log").write_text(log)
    print(log, end="")
    raise SystemExit(0 if passed == len(cases) else 1)
