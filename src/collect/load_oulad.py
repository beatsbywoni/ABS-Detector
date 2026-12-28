#!/usr/bin/env python3
"""D2 — Load OULAD (real or synthetic), integrity-check, write manifest + Table 1.

Reads the 7 CSV tables from --data-dir, runs integrity checks (row counts, key
uniqueness, missingness), writes:
  data_raw[/_synth]/data_manifest.md   (sha256 + retrieval note; real-data only)
  data_derived/                         (parquet copies for fast downstream use)
  results/table1_corpus.md              (corpus overview)
  results/d2_integrity.log
"""
import argparse
import datetime as dt
import os
import sys
import numpy as np
import pandas as pd

HERE = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "_shared")); sys.path.insert(0, os.path.join(HERE, "_shared"))
import p1lib  # noqa: E402

TABLES = ["assessments", "courses", "studentAssessment", "studentInfo",
          "studentRegistration", "studentVle", "vle"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", default=os.path.join(HERE, "data_raw_synth"))
    ap.add_argument("--synthetic", action="store_true")
    args = ap.parse_args()
    dd = os.path.abspath(args.data_dir)
    derived = os.path.join(HERE, "data_derived")
    results = os.path.join(HERE, "results")
    os.makedirs(derived, exist_ok=True)
    os.makedirs(results, exist_ok=True)
    log = []

    def emit(s):
        print(s); log.append(s)

    tag = "SYNTHETIC (pipeline validation only — NOT real findings)" if args.synthetic else "REAL"
    emit(f"# D2 load — {tag}")
    emit(f"data-dir: {dd}")

    t = {}
    for name in TABLES:
        path = os.path.join(dd, f"{name}.csv")
        if not os.path.exists(path):
            emit(f"ERROR missing {path}"); sys.exit(1)
        df = pd.read_csv(path, na_values=["?"])   # OULAD encodes missing as '?'
        t[name] = df
        emit(f"  {name:22s} rows={len(df):>10,}  cols={df.shape[1]}")
        df.to_parquet(os.path.join(derived, f"{name}.parquet"), index=False)

    # ---- integrity checks ----
    emit("\n## integrity")
    si, sa, asmt = t["studentInfo"], t["studentAssessment"], t["assessments"]
    reg, vle, svle = t["studentRegistration"], t["vle"], t["studentVle"]
    # key uniqueness
    uniq_si = not si.duplicated(["id_student", "code_module", "code_presentation"]).any()
    emit(f"  studentInfo PK unique: {uniq_si}")
    # assessment join coverage
    sa_join = sa.merge(asmt[["id_assessment"]], on="id_assessment", how="left", indicator=True)
    orphan = (sa_join["_merge"] == "left_only").sum()
    emit(f"  studentAssessment orphan id_assessment: {orphan}")
    # missingness
    miss_score = sa["score"].isna().mean()
    miss_sub = sa["date_submitted"].isna().mean()
    emit(f"  score missing: {miss_score:.4f}  date_submitted missing: {miss_sub:.4f}")
    emit(f"  TMA count: {(asmt.assessment_type=='TMA').sum()}  "
         f"Exam: {(asmt.assessment_type=='Exam').sum()}  "
         f"CMA: {(asmt.assessment_type=='CMA').sum()}")

    # ---- Table 1: corpus overview ----
    n_students_rows = len(si)
    n_students_uniq = si["id_student"].nunique()
    mods = si["code_module"].nunique()
    pres = si.groupby(["code_module", "code_presentation"]).ngroups
    vle_rows = len(svle)
    total_clicks = int(svle["sum_click"].sum())
    fr = si["final_result"].value_counts(normalize=True).mul(100).round(1)
    tma = asmt[asmt.assessment_type == "TMA"]
    tmas_per_mp = tma.groupby(["code_module"]).size()

    tbl = []
    tbl.append("# Table 1 — OULAD corpus overview")
    tbl.append("")
    tbl.append(f"> Source: {tag}. Generated {dt.date.today().isoformat()}.")
    tbl.append("")
    tbl.append("| metric | value |")
    tbl.append("|---|---|")
    tbl.append(f"| Student-enrolment records | {n_students_rows:,} |")
    tbl.append(f"| Unique students | {n_students_uniq:,} |")
    tbl.append(f"| Modules | {mods} |")
    tbl.append(f"| Module × presentation cells | {pres} |")
    tbl.append(f"| VLE interaction rows | {vle_rows:,} |")
    tbl.append(f"| Total clicks | {total_clicks:,} |")
    tbl.append(f"| Assessments (rows) | {len(asmt):,} |")
    tbl.append(f"| TMAs (mean per module) | {tmas_per_mp.mean():.1f} |")
    tbl.append(f"| Score missing (%) | {100*miss_score:.2f} |")
    tbl.append("")
    tbl.append("**Final result distribution (%)**")
    tbl.append("")
    tbl.append("| outcome | % |")
    tbl.append("|---|---|")
    for k, v in fr.items():
        tbl.append(f"| {k} | {v} |")
    table1 = "\n".join(tbl) + "\n"
    with open(os.path.join(results, "table1_corpus.md"), "w") as f:
        f.write(table1)
    emit("\n## Table 1 written -> results/table1_corpus.md")

    # manifest (hashes) — only meaningful for real CSVs, but compute regardless
    man = [f"# data manifest ({tag})", "",
           f"- generated (UTC): {dt.datetime.utcnow().isoformat()}Z", "",
           "| file | bytes | sha256 |", "|---|---|---|"]
    for name in TABLES:
        p = os.path.join(dd, f"{name}.csv")
        man.append(f"| {name}.csv | {os.path.getsize(p):,} | {p1lib.sha256(p)} |")
    with open(os.path.join(dd, "data_manifest.md"), "w") as f:
        f.write("\n".join(man) + "\n")

    with open(os.path.join(results, "d2_integrity.log"), "w") as f:
        f.write("\n".join(log) + "\n")
    print("\n[D2 done]")


if __name__ == "__main__":
    main()
