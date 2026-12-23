"""One US location test for every table that says "US postings".

Two-letter codes are ambiguous on job boards: CA is California or Canada, IL Illinois or Israel, CO Colorado or Colombia, OR is a state or the word "or".
Each location in the string is tested on its own, and the posting is US when at least one location is. "Remote" with no country is not counted as US.
"""
import re

NAMES = "Alabama Alaska Arizona Arkansas California Colorado Connecticut Delaware Florida Hawaii Idaho Illinois Indiana Iowa Kansas Kentucky Louisiana Maine Maryland Massachusetts Michigan Minnesota Mississippi Missouri Montana Nebraska Nevada Ohio Oklahoma Oregon Pennsylvania Tennessee Texas Utah Vermont Virginia Washington Wisconsin Wyoming".split() + ["New Hampshire", "New Jersey", "New Mexico", "New York", "North Carolina", "South Carolina", "North Dakota", "South Dakota", "Rhode Island", "District of Columbia"]      # Georgia is left out: also a country
CITIES = ["San Francisco", "SF", "Bay Area", "Silicon Valley", "NYC", "Manhattan", "Brooklyn", "Los Angeles", "San Diego", "San Jose(?!,? (?:CR|Costa Rica))", "Seattle", "Bellevue", "Redmond", "Kirkland", "Palo Alto", "Mountain View", "Sunnyvale", "Santa Clara", "Menlo Park", "Redwood City", "Redwood Shores", "San Mateo", "Foster City", "Cupertino", "Fremont", "San Bruno", "Burlingame", "Emeryville", "Boston", "Austin", "Dallas", "Houston", "Chicago", "Denver", "Boulder", "Atlanta", "Miami", "Philadelphia", "Pittsburgh", "Phoenix", "Salt Lake City", "Raleigh", "Minneapolis", "Detroit", "Nashville", "Portland", "DC", r"D\.C\."]
CODES = "AL AK AZ AR CA CO CT DE FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY DC".split()
SHARED = "AL|AR|CA|CO|DE|GA|ID|IL|IN|MA|ME|MT|NE|PA|SC|SD|MD|TN|KY|LA|MO|MS|AZ"           # also a country code, so they never outweigh a foreign city
COUNTRY = re.compile(r"\b(united states|u\.?s\.?a|u\.s\.?|usa?)\b", re.I)
PLACE = re.compile(r"\b(?:" + "|".join(NAMES + CITIES) + r")(?!\w)")
CODE = re.compile(r"(?:^|[\s,(\-/])(" + "|".join(CODES) + r")(?=$|[\s,)\-/])")
SAFE = re.compile(r",\s*(?!(?:" + SHARED + r")\b)(" + "|".join(CODES) + r")\b|\bDublin,\s*CA\b|\bOntario,\s*CA\b")
FOREIGN = re.compile(r"canad|toronto|vancouver|montr[eé]al|ontario|qu[eé]bec|calgary|edmonton|ottawa|waterloo|kitchener|mississauga|markham|winnipeg|halifax|saskat|manitoba|nova scotia|new brunswick|alberta|british columbia|, ?(?:ON|BC|QC|AB|MB|NS|NB|SK|NL|PE)\b|\((?:ON|BC|AB)\b"
    r"|\bindia\b|bengaluru|bangalore|hyderabad|mumbai|pune|gurgaon|gurugram|noida|chennai|delhi|israel|tel.aviv|haifa|jerusalem|london|united kingdom|\bUK\b|england|scotland|edinburgh|manchester|bristol|cambridge, (?:uk|eng)|belfast|ireland|dublin|germany|berlin|munich|frankfurt|hamburg|france|paris|poland|warsaw|krakow|singapore|japan|tokyo|osaka|korea|seoul|australia|sydney|melbourne|new zealand"
    r"|auckland|brazil|s[aã]o paulo|mexico(?<!new mexico)|guadalajara|colombia|bogot|medell|argentina|buenos aires|chile|santiago|peru|costa rica|uruguay|spain|madrid|barcelona|netherlands|amsterdam|eindhoven|belgium|brussels|sweden|stockholm|norway|oslo|finland|helsinki|denmark|copenhagen|switzerland|zurich|zürich|geneva|austria|vienna|serbia|belgrade|china|beijing|shanghai|shenzhen|hong kong|taiwan|taipei|hsinchu"
    r"|portugal|lisbon|romania|bucharest|bulgaria|sofia|hungary|budapest|greece|athens|turkey|istanbul|ukraine|kyiv|estonia|tallinn|lithuania|latvia|czech|prague|slovak|croatia|italy|milan|rome|philippines|manila|vietnam|thailand|bangkok|malaysia|kuala|indonesia|jakarta|pakistan|egypt|cairo|nigeria|kenya|south africa|dubai|\bUAE\b|emirates|saudi|riyadh|qatar|luxembourg|cyprus|armenia|tbilisi|\bEMEA\b|\bAPAC\b|\bLATAM\b|europe", re.I)

def one(s):
    s = s.strip()
    if not s: return False
    if COUNTRY.search(s): return True
    f = FOREIGN.search(s)
    if PLACE.search(s) and not re.search(r"\b(?:CA|CO|IL)-(?:Ontario|Colombia|Israel)", s): return True
    return bool(SAFE.search(s)) if f else bool(CODE.search(s) or re.search(r"\bGeorgia\b", s))

def is_us(loc):
    """loc: a string holding one or more locations, or a list of them."""
    return any(one(x) for y in ([loc] if isinstance(loc, str) else loc or []) for x in re.split(r";|•|\||\n| & ", y))

def us_posting(title, loc):
    """A foreign place in the title wins (one posting per office, all filed under New York); a US place in the title helps when the location is only "In-Office"."""
    if FOREIGN.search(title) and not (COUNTRY.search(title) or PLACE.search(title) or SAFE.search(title)): return False
    return is_us(loc) or bool(PLACE.search(title) or SAFE.search(title))
