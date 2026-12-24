"""Series registry shared by every step. One row per series; edit here only."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data/raw/cycle-intelligence"      # git-ignored cache
OUT = ROOT / "data/cycle-intelligence"
CHARTS = ROOT / "research/market-trends/cycle-intelligence/charts"

# id: (concept, unit, freq, seasonal adj., population, transformation used, publication lag in months, storable, break notes)
# Publication lag L means: at the end of month t the newest observation we allow is t-L.
S = {
    "FEDFUNDS": ("Effective federal funds rate, monthly average", "percent", "M", "NSA", "US policy rate", "12-month change, pp", 1, True, "Zero lower bound 2009-15 and 2020-22 compresses variation"),
    "DFEDTAR": ("Federal funds target rate (single target)", "percent", "D", "NSA", "US policy rate", "event dates", 0, True, "Ends 2008-12-15; replaced by a range"),
    "DFEDTARU": ("Federal funds target range, upper limit", "percent", "D", "NSA", "US policy rate", "event dates", 0, True, "Starts 2008-12-16"),
    "GS2": ("2-year Treasury constant maturity yield", "percent", "M", "NSA", "US Treasury market", "12-month change, pp", 1, True, "Contains expected policy and term premium"),
    "BAA10YM": ("Moody's Baa corporate yield minus 10-year Treasury", "percentage points", "M", "NSA", "US corporate bonds", "level", 1, False, "Moody's copyright: not stored in the repo, refetch from FRED"),
    "DRTSCILM": ("SLOOS net share of banks tightening C&I loans, large and middle-market firms", "net percent", "Q", "NSA", "US banks", "level", 2, True, "Diffusion measure, not a volume"),
    "PCEPILFE": ("Core PCE price index", "index 2017=100", "M", "SA", "US", "12-month percent change", 2, True, "Revised history"),
    "GDPC1": ("Real GDP", "bn chained 2017 USD, SAAR", "Q", "SA", "US", "4-quarter percent change", 4, True, "Revised history"),
    "UNRATE": ("Unemployment rate", "percent", "M", "SA", "US civilian labor force 16+", "12-month change, pp", 1, True, ""),
    "USREC": ("NBER recession indicator", "0/1", "M", "NA", "US", "event classification", 0, True, "Dated by NBER long after the fact: never used as a predictor"),
    "PAYEMS": ("Total nonfarm payrolls", "thousand jobs", "M", "SA", "US nonfarm", "log change", 1, True, "Stock of jobs; annual benchmark revisions"),
    "CES6054150001": ("Computer systems design and related services payrolls", "thousand jobs", "M", "SA", "US NAICS 5415, all occupations", "log change", 1, True, "Not all software engineers; excludes in-house teams at Amazon, banks, etc."),
    "USINFO": ("Information sector payrolls", "thousand jobs", "M", "SA", "US NAICS 51, all occupations", "log change", 1, True, "Includes film, telecom, publishing; 2023 strike"),
    "CES5051800001": ("Data processing, hosting and related payrolls", "thousand jobs", "M", "SA", "US NAICS 518", "log change", 1, True, "NAICS 2022 reclassification"),
    "CES6054120001": ("Accounting and bookkeeping payrolls (comparator)", "thousand jobs", "M", "SA", "US NAICS 5412", "log change", 1, True, "White-collar comparator, also AI-exposed"),
    "CES6054130001": ("Architectural and engineering services payrolls (comparator)", "thousand jobs", "M", "SA", "US NAICS 5413", "log change", 1, True, "White-collar comparator"),
    "CES6054160001": ("Management and technical consulting payrolls (comparator)", "thousand jobs", "M", "SA", "US NAICS 5416", "log change", 1, True, "White-collar comparator"),
    "USCONS": ("Construction payrolls (comparator)", "thousand jobs", "M", "SA", "US construction", "log change", 1, True, "Rate-sensitive, low AI exposure"),
    "JTSHIR": ("JOLTS hires rate, total nonfarm", "percent of employment", "M", "SA", "US nonfarm", "12-month change, pp", 2, True, "Flow"),
    "JTSJOR": ("JOLTS openings rate, total nonfarm", "percent", "M", "SA", "US nonfarm", "12-month change, pp", 2, True, "Stock at month end"),
    "JTS540099HIR": ("JOLTS hires rate, professional and business services", "percent of employment", "M", "SA", "US NAICS 54-56", "12-month change, pp", 2, True, "Includes temporary help and janitorial: tech-adjacent only"),
    "JTS540099JOR": ("JOLTS openings rate, professional and business services", "percent", "M", "SA", "US NAICS 54-56", "12-month change, pp", 2, True, "As above"),
    "JTU5100HIR": ("JOLTS hires rate, information", "percent of employment", "M", "NSA", "US NAICS 51", "12-month change, pp", 2, True, "Small sample, noisy"),
    "CGBD2024": ("Unemployment rate, bachelor's degree only, age 20-24", "percent", "M", "NSA", "US CPS, all majors and nationalities", "12-month change, pp", 1, True, "Not CS, not international, not master's; noisy"),
    "QREV5415TUSY": ("Computer systems design and related services revenue", "mn USD per quarter", "Q", "SA", "US NAICS 5415, taxable employer firms", "log change", 5, True, "Nominal; starts 2003Q4"),
    "REV5112TAXABL144QSA": ("Software publishers revenue", "mn USD per quarter", "Q", "SA", "US NAICS 5112, taxable employer firms", "log change", 5, True, "Nominal; starts 2003Q4; cloud and licence mix changed"),
    "B985RC1Q027SBEA": ("Private fixed investment in software", "bn USD, SAAR", "Q", "SA", "US", "log change", 4, True, "Nominal; revised history"),
    "A679RC1Q027SBEA": ("Private fixed investment in information processing equipment and software", "bn USD, SAAR", "Q", "SA", "US", "log change", 4, True, "Nominal; includes data-centre servers and imports"),
    "NASDAQCOM": ("Nasdaq Composite, daily close", "index", "D->M mean", "NSA", "US listed equities", "episode turning points", 0, False, "Nasdaq copyright: not stored in the repo, refetch from FRED"),
    "TEMPHELPS": ("Temporary help services payrolls", "thousand jobs", "M", "SA", "US NAICS 56132", "episode turning points", 1, True, "All occupations; secular decline since 2022"),
    "CPROFIT": ("Corporate profits with IVA and CCAdj", "bn USD, SAAR", "Q", "SA", "US corporations", "episode turning points", 5, True, "Nominal; all industries; revised history"),
    "JTS540099JOL": ("JOLTS openings level, professional and business services", "thousand", "M", "SA", "US NAICS 54-56", "episode turning points", 2, True, "Tech-adjacent only"),
    "SWE_POSTINGS": ("Indeed software development postings index", "2020-02-01 = 100", "D->M mean", "SA", "US postings on Indeed", "log change", 1, True, "Starts 2020-02; revised seasonal method 2024-11; postings are not hires"),
    "ALL_POSTINGS": ("Indeed total postings index", "2020-02-01 = 100", "D->M mean", "SA", "US postings on Indeed", "log change", 1, True, "As above"),
}
FRED = [k for k in S if not k.endswith("POSTINGS")]
INDEED = "https://raw.githubusercontent.com/hiring-lab/job_postings_tracker/master/US/"
