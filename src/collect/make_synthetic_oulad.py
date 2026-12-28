#!/usr/bin/env python3
"""Generate a synthetic, schema-faithful OULAD-shaped dataset for PIPELINE
VALIDATION ONLY. This is NOT real data and its numbers must never appear in the
manuscript as findings. It exists so the full D2->D14 machinery can be built and
unit-tested before the real download, and so `run_all.sh --synthetic` is runnable
end-to-end inside the sandbox.

A modest post-setback effect is planted (dip + dose-response + flat-recovery->
withdrawal) so that the analysis code can be checked for correct sign/recovery/
survival behavior. Effect sizes are intentionally small to mimic realistic data.

Output: data_raw_synth/{assessments,courses,studentAssessment,studentInfo,
        studentRegistration,studentVle,vle}.csv
"""
import argparse
import os
import numpy as np
import pandas as pd

SEED = 20260615
HERE = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--students", type=int, default=5000)
    ap.add_argument("--out", default=os.path.join(HERE, "data_raw_synth"))
    args = ap.parse_args()
    rng = np.random.default_rng(SEED)
    os.makedirs(args.out, exist_ok=True)

    modules = ["AAA", "BBB", "CCC", "DDD", "EEE", "FFF", "GGG"]
    presentations = ["2013J", "2014J", "2013B", "2014B"]
    mod_len = {m: int(rng.integers(234, 269)) for m in modules}  # ~ course length days

    # ---- courses ----
    courses = pd.DataFrame(
        [(m, p, mod_len[m]) for m in modules for p in presentations],
        columns=["code_module", "code_presentation", "module_presentation_length"])

    # ---- studentInfo + registration ----
    rows_info, rows_reg = [], []
    sid = 1000000
    student_index = []  # (id, module, pres)
    imd_bands = ["0-10%", "10-20%", "20-30%", "30-40%", "40-50%",
                 "50-60%", "60-70%", "70-80%", "80-90%", "90-100%"]
    prior_ed = ["No Formal quals", "Lower Than A Level", "A Level or Equivalent",
                "HE Qualification", "Post Graduate Qualification"]
    for _ in range(args.students):
        m = rng.choice(modules)
        p = rng.choice(presentations)
        sid += 1
        pe = rng.choice(prior_ed, p=[0.05, 0.35, 0.40, 0.18, 0.02])
        imd = rng.choice(imd_bands)
        # latent buoyancy: higher -> recovers fast, less likely to withdraw
        buoy = rng.normal(0, 1) + 0.25 * prior_ed.index(pe) / 4.0
        n_prev = int(rng.choice([0, 0, 0, 1, 2], p=[0.55, 0.0, 0.20, 0.18, 0.07]))
        reg = int(-rng.integers(0, 60))
        # withdrawal decided later from behavior; placeholder unreg
        rows_info.append([m, p, sid, rng.choice(["M", "F"]), imd, pe,
                          rng.choice(["0-35", "35-55", "55<="], p=[0.6, 0.3, 0.1]),
                          rng.choice(["N", "Y"], p=[0.9, 0.1]), n_prev,
                          int(rng.choice([30, 60, 120, 240])), "PLACEHOLDER", buoy])
        rows_reg.append([m, p, sid, reg, None])
        student_index.append((sid, m, p, pe, imd, n_prev, buoy))

    info = pd.DataFrame(rows_info, columns=[
        "code_module", "code_presentation", "id_student", "gender",
        "imd_band", "highest_education", "age_band", "disability",
        "num_of_prev_attempts", "studied_credits", "final_result", "_buoy"])
    reg = pd.DataFrame(rows_reg, columns=[
        "code_module", "code_presentation", "id_student",
        "date_registration", "date_unregistration"])

    # ---- assessments: per module, 4 TMAs (weighted) + 1 Exam ----
    a_rows = []
    aid = 1
    assess_by_mod = {}
    for m in modules:
        L = mod_len[m]
        tma_dates = [int(x) for x in np.linspace(24, L - 30, 4)]
        ids = []
        for k, d in enumerate(tma_dates):
            a_rows.append([m, "ALL", aid, "TMA", d, round(100 / 4, 1)])
            ids.append((aid, "TMA", d)); aid += 1
        a_rows.append([m, "ALL", aid, "Exam", L, 100.0]); ids.append((aid, "Exam", L)); aid += 1
        assess_by_mod[m] = ids
    assessments = pd.DataFrame(a_rows, columns=[
        "code_module", "code_presentation", "id_assessment",
        "assessment_type", "date", "weight"])

    # ---- studentAssessment (scores) + studentVle (daily clicks) ----
    sa_rows = []
    vle_rows = []
    activity_types = ["resource", "oucontent", "forumng", "subpage",
                      "homepage", "url", "quiz", "ouwiki"]
    content_types = {"resource", "oucontent", "subpage", "quiz", "ouwiki"}
    forum_types = {"forumng", "ouwiki"}
    final_results = {}

    for (sid_, m, p, pe, imd, n_prev, buoy) in student_index:
        L = mod_len[m]
        base_rate = max(1.0, rng.normal(6, 2))           # mean daily clicks
        skill = 0.5 * prior_ed.index(pe) / 4.0 + rng.normal(0, 1)
        # student's own TMA expectation
        expected = np.clip(55 + 6 * skill, 20, 95)
        tmas = [a for a in assess_by_mod[m] if a[1] == "TMA"]
        prev_scores = []
        shock_days = []      # (event_day, shock_magnitude_sd)
        withdrew_day = None
        for (a_id, atype, ad) in tmas:
            noise = rng.normal(0, 9)
            score = float(np.clip(expected + noise, 0, 100))
            # submission a few days before deadline
            sub = ad - int(rng.integers(0, 8))
            sa_rows.append([a_id, sid_, sub, 0, round(score, 1)])
            # determine shock vs prior weighted mean
            if prev_scores:
                pm = np.mean(prev_scores); psd = np.std(prev_scores) + 1e-6
                drop_sd = (pm - score) / max(psd, 5.0)
                is_shock = (score <= pm - max(psd, 5.0)) or (score < 40)
                if is_shock:
                    shock_days.append((ad, max(drop_sd, 0.2)))
            prev_scores.append(score)

        # exam
        ex = [a for a in assess_by_mod[m] if a[1] == "Exam"][0]
        # daily clicks with planted post-setback dip
        active_end = L
        # flat-recovery propensity inversely related to buoyancy
        recover_speed = 1.0 / (1.0 + np.exp(-(buoy)))   # 0..1, higher=faster
        daily = np.maximum(rng.poisson(base_rate, size=L + 1).astype(float), 0)
        for (eday, mag) in shock_days:
            dip = 0.18 * mag                  # ~modest effect, dose-scaled
            dur = 12
            for dd in range(dur):
                day = eday + dd
                if day <= L:
                    decay = np.exp(-dd / (3.0 + 7.0 * recover_speed))
                    daily[day] *= (1 - dip * decay)
        # flat recovery -> withdrawal
        if shock_days:
            persistent = (recover_speed < 0.35) and (max(m_[1] for m_ in shock_days) > 0.8)
            if persistent and rng.random() < 0.45:
                withdrew_day = int(min(L, shock_days[-1][0] + int(rng.integers(7, 40))))
                active_end = withdrew_day
        # emit VLE rows (only days with clicks > 0, like real OULAD)
        for day in range(0, active_end + 1):
            c = int(round(daily[day]))
            if c <= 0:
                continue
            # split clicks across a couple activity types
            at = rng.choice(activity_types, p=[.22, .22, .12, .12, .12, .07, .08, .05])
            site = _site_for(at, m)
            vle_rows.append([m, p, sid_, site, day, c, at])

        if withdrew_day is not None:
            final_results[(sid_, m, p)] = ("Withdrawn", withdrew_day)
        else:
            # pass/fail/distinction from mean score
            ms = np.mean(prev_scores) if prev_scores else 55
            fr = "Distinction" if ms >= 80 else ("Pass" if ms >= 40 else "Fail")
            final_results[(sid_, m, p)] = (fr, None)

    # vle site catalog
    vle = pd.DataFrame(
        sorted({(r[3], r[0], r[6]) for r in vle_rows}),
        columns=["id_site", "code_module", "activity_type"])
    vle["code_presentation"] = "ALL"
    vle = vle[["id_site", "code_module", "code_presentation", "activity_type"]]

    studentVle = pd.DataFrame([r[:6] for r in vle_rows], columns=[
        "code_module", "code_presentation", "id_student", "id_site",
        "date", "sum_click"])
    studentAssessment = pd.DataFrame(sa_rows, columns=[
        "id_assessment", "id_student", "date_submitted", "is_banked", "score"])

    # finalize final_result + unregistration
    info = info.copy()
    fr_list, unreg_list = [], []
    reg = reg.set_index(["id_student", "code_module", "code_presentation"])
    for _, r in info.iterrows():
        key = (r.id_student, r.code_module, r.code_presentation)
        fr, wd = final_results.get(key, ("Pass", None))
        fr_list.append(fr)
        unreg_list.append(wd)
    info["final_result"] = fr_list
    info = info.drop(columns=["_buoy"])
    reg = reg.reset_index()
    reg["date_unregistration"] = unreg_list
    reg = reg[["code_module", "code_presentation", "id_student",
               "date_registration", "date_unregistration"]]

    # write
    courses.to_csv(f"{args.out}/courses.csv", index=False)
    info.to_csv(f"{args.out}/studentInfo.csv", index=False)
    reg.to_csv(f"{args.out}/studentRegistration.csv", index=False)
    assessments.to_csv(f"{args.out}/assessments.csv", index=False)
    studentAssessment.to_csv(f"{args.out}/studentAssessment.csv", index=False)
    studentVle.to_csv(f"{args.out}/studentVle.csv", index=False)
    vle.to_csv(f"{args.out}/vle.csv", index=False)
    print(f"[synthetic] {len(info)} students, {len(studentVle):,} VLE rows, "
          f"{len(studentAssessment):,} assessments -> {args.out}")


_ATYPES = ["resource", "oucontent", "forumng", "subpage",
           "homepage", "url", "quiz", "ouwiki"]
_MODS = ["AAA", "BBB", "CCC", "DDD", "EEE", "FFF", "GGG"]


def _site_for(atype, m):
    # deterministic site id (avoids hash randomization)
    return 10000 + _MODS.index(m) * 100 + _ATYPES.index(atype)


if __name__ == "__main__":
    main()
