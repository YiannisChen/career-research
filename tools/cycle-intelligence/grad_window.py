"""Which 2027-cycle intern postings would accept a student with the same distance to graduation as Yiannis has for summer 2028?

Summer 2028 with a Dec 2029 graduation is the same distance as summer 2027 with Dec 2028; May 2029 maps to May 2028.
Windows are the graduation text already extracted in data/jobs-intern.csv. PhD-only roles are excluded.
"""
import pandas as pd
from series import OUT, ROOT

OPEN_END = ("或之后", "不早于", "继续就读", "至少还有一学期")
HAS_DEC28 = {"October 2027 – December 2030", "October 2027 – September 2029", "May 2028 – December 2028", "fall 2027 – December 2028 – 2028", "December 2028 – 2027"}
AMBIGUOUS = {"2028", "2027"}
NO_MAY28 = {"December 2027", "December 2027 – 2027", "November 2027", "Summer 2027", "Winter 2027", "2027", "December 2028 – 2027"}

def main():
    d = pd.read_csv(ROOT / "data/jobs-intern.csv"); d = d[d.cycle.str.contains("2027") & (d.audience != "PhD")]
    n_all = len(d); d = d[d.grad != "Unknown"].copy(); o = d.grad.map(lambda g: any(k in g for k in OPEN_END))
    d["dec_2029_equivalent"] = ["Yes" if a or g in HAS_DEC28 else "Ambiguous" if g in AMBIGUOUS else "No" for a, g in zip(o, d.grad)]
    d["may_2029_equivalent"] = ["Yes" if a else "Ambiguous" if g in AMBIGUOUS else "No" if g in NO_MAY28 else "Yes" for a, g in zip(o, d.grad)]
    d[["job_id", "company", "grad", "dec_2029_equivalent", "may_2029_equivalent"]].to_csv(OUT / "grad_window_check.csv", index=False)
    print("2027-cycle non-PhD intern postings", n_all, "| state a window", len(d), "from", d.company.nunique(), "companies")
    for c in ("dec_2029_equivalent", "may_2029_equivalent"): print(c, d[c].value_counts().to_dict(), "| companies with a Yes:", d[d[c] == "Yes"].company.nunique())

if __name__ == "__main__": main()
