# Step 7: Create Country mapping

import psycopg2
from psycopg2.extras import execute_batch
import os
from dotenv import load_dotenv

load_dotenv()

DBNAME = os.getenv('DB_NAME')
USER = os.getenv('DB_USER')
PASSWORD = os.getenv('DB_PASSWORD')
HOST = os.getenv('DB_HOST')
PORT = os.getenv('DB_PORT')
TRANSLATIONS = {
    # ISO-Codes (en:xx Format)
    'fr': 'France', 'en:fr': 'France', 'en:FR': 'France',
    'it': 'Italy', 'en:it': 'Italy', 'en:IT': 'Italy',
    'es': 'Spain', 'en:es': 'Spain', 'en:ES': 'Spain',
    'de': 'Germany', 'en:de': 'Germany', 'en:DE': 'Germany',
    'gb': 'United Kingdom', 'en:gb': 'United Kingdom', 'en:GB': 'United Kingdom',
    'uk': 'United Kingdom', 'en:uk': 'United Kingdom',
    'be': 'Belgium', 'en:be': 'Belgium', 'en:BE': 'Belgium',
    'ch': 'Switzerland', 'en:ch': 'Switzerland', 'en:CH': 'Switzerland',
    'ca': 'Canada', 'en:ca': 'Canada', 'en:CA': 'Canada',
    'au': 'Australia', 'en:au': 'Australia', 'en:AU': 'Australia',
    'nl': 'Netherlands', 'en:nl': 'Netherlands', 'en:NL': 'Netherlands',
    'at': 'Austria', 'en:at': 'Austria', 'en:AT': 'Austria',
    'pt': 'Portugal', 'en:pt': 'Portugal', 'en:PT': 'Portugal',
    'pl': 'Poland', 'en:pl': 'Poland', 'en:PL': 'Poland',
    'ie': 'Ireland', 'en:ie': 'Ireland', 'en:IE': 'Ireland',
    'se': 'Sweden', 'en:se': 'Sweden', 'en:SE': 'Sweden',
    'dk': 'Denmark', 'en:dk': 'Denmark', 'en:DK': 'Denmark',
    'fi': 'Finland', 'en:fi': 'Finland', 'en:FI': 'Finland',
    'no': 'Norway', 'en:no': 'Norway', 'en:NO': 'Norway',
    'lu': 'Luxembourg', 'en:lu': 'Luxembourg', 'en:LU': 'Luxembourg',
    'gr': 'Greece', 'en:gr': 'Greece', 'en:GR': 'Greece',
    'cz': 'Czechia', 'en:cz': 'Czechia', 'en:CZ': 'Czechia',
    'hu': 'Hungary', 'en:hu': 'Hungary', 'en:HU': 'Hungary',
    'ro': 'Romania', 'en:ro': 'Romania', 'en:RO': 'Romania',
    'bg': 'Bulgaria', 'en:bg': 'Bulgaria', 'en:BG': 'Bulgaria',
    'hr': 'Croatia', 'en:hr': 'Croatia', 'en:HR': 'Croatia',
    'sk': 'Slovakia', 'en:sk': 'Slovakia', 'en:SK': 'Slovakia',
    'si': 'Slovenia', 'en:si': 'Slovenia', 'en:SI': 'Slovenia',
    'ee': 'Estonia', 'en:ee': 'Estonia', 'en:EE': 'Estonia',
    'lv': 'Latvia', 'en:lv': 'Latvia', 'en:LV': 'Latvia',
    'lt': 'Lithuania', 'en:lt': 'Lithuania', 'en:LT': 'Lithuania',
    'us': 'United States', 'en:us': 'United States', 'en:US': 'United States',
    'mx': 'Mexico', 'en:mx': 'Mexico', 'en:MX': 'Mexico',
    'br': 'Brazil', 'en:br': 'Brazil', 'en:BR': 'Brazil',
    'ar': 'Argentina', 'en:ar': 'Argentina', 'en:AR': 'Argentina',
    'cl': 'Chile', 'en:cl': 'Chile', 'en:CL': 'Chile',
    'co': 'Colombia', 'en:co': 'Colombia', 'en:CO': 'Colombia',
    'jp': 'Japan', 'en:jp': 'Japan', 'en:JP': 'Japan',
    'cn': 'China', 'en:cn': 'China', 'en:CN': 'China',
    'kr': 'South Korea', 'en:kr': 'South Korea', 'en:KR': 'South Korea',
    'in': 'India', 'en:in': 'India', 'en:IN': 'India',
    'ru': 'Russia', 'en:ru': 'Russia', 'en:RU': 'Russia',
    'za': 'South Africa', 'en:za': 'South Africa', 'en:ZA': 'South Africa',
    'ma': 'Morocco', 'en:ma': 'Morocco', 'en:MA': 'Morocco',
    'eg': 'Egypt', 'en:eg': 'Egypt', 'en:EG': 'Egypt',
    'tr': 'Turkey', 'en:tr': 'Turkey', 'en:TR': 'Turkey',
    'il': 'Israel', 'en:il': 'Israel', 'en:IL': 'Israel',
    'nz': 'New Zealand', 'en:nz': 'New Zealand', 'en:NZ': 'New Zealand',
    'sg': 'Singapore', 'en:sg': 'Singapore', 'en:SG': 'Singapore',
    'th': 'Thailand', 'en:th': 'Thailand', 'en:TH': 'Thailand',
    're': 'France', 'en:re': 'France',
    'pr': 'United States', 'en:pr': 'United States',
    'gp': 'France', 'en:gp': 'France',
    'mq': 'France', 'en:mq': 'France',
    'dz': 'Algeria', 'en:dz': 'Algeria',
    'nc': 'France', 'en:nc': 'France',
    'ae': 'United Arab Emirates', 'en:ae': 'United Arab Emirates',
    'sa': 'Saudi Arabia', 'en:sa': 'Saudi Arabia',
    'pf': 'France', 'en:pf': 'France',
    'lb': 'Lebanon', 'en:lb': 'Lebanon',
    'ge': 'Georgia', 'en:ge': 'Georgia',
    'ad': 'Andorra', 'en:ad': 'Andorra',
    'iq': 'Iraq', 'en:iq': 'Iraq',
    'qa': 'Qatar', 'en:qa': 'Qatar',
    'do': 'Dominican Republic', 'en:do': 'Dominican Republic',
    'kw': 'Kuwait', 'en:kw': 'Kuwait',
    've': 'Venezuela', 'en:ve': 'Venezuela',
    'cu': 'Cuba', 'en:cu': 'Cuba',
    'tn': 'Tunisia', 'en:tn': 'Tunisia',
    'yu': 'Serbia', 'en:yu': 'Serbia',
    'mu': 'Mauritius', 'en:mu': 'Mauritius',
    'hk': 'Hong Kong', 'en:hk': 'Hong Kong',
    'my': 'Malaysia', 'en:my': 'Malaysia',
    'sn': 'Senegal', 'en:sn': 'Senegal',
    'rs': 'Serbia', 'en:rs': 'Serbia',
    'cr': 'Costa Rica', 'en:cr': 'Costa Rica',
    'mt': 'Malta', 'en:mt': 'Malta',
    'vn': 'Vietnam', 'en:vn': 'Vietnam',
    'ci': 'Ivory Coast', 'en:ci': 'Ivory Coast',
    'ec': 'Ecuador', 'en:ec': 'Ecuador',
    'pe': 'Peru', 'en:pe': 'Peru',
    'bh': 'Bahrain', 'en:bh': 'Bahrain',
    'pa': 'Panama', 'en:pa': 'Panama',
    'jm': 'Jamaica', 'en:jm': 'Jamaica',
    'id': 'Indonesia', 'en:id': 'Indonesia',
    'uy': 'Uruguay', 'en:uy': 'Uruguay',
    'al': 'Albania', 'en:al': 'Albania',
    'ph': 'Philippines', 'en:ph': 'Philippines',
    
    'en:united-states': 'United States',
    'en:united-kingdom': 'United Kingdom',
    'en:new-zealand': 'New Zealand',
    'en:czech-republic': 'Czechia',
    'en:republic of lithuania': 'Lithuania',
    'en:virgin-islands-of-the-united-states': 'United States',
    'en:ivory coast': 'Ivory Coast',
    'en:united-arab-emirates': 'United Arab Emirates',
    'en:south-africa': 'South Africa',
    'en:macedonia': 'North Macedonia',
    'en:el-salvador': 'El Salvador',
    'en:hashemite kingdom of jordan': 'Jordan',
    'en:saudi-arabia': 'Saudi Arabia',
    
    # Französisch
    'allemagne': 'Germany', 'espagne': 'Spain', 'italie': 'Italy',
    'suisse': 'Switzerland', 'autriche': 'Austria', 'belgique': 'Belgium',
    'pays-bas': 'Netherlands', 'pologne': 'Poland', 'grèce': 'Greece',
    'suède': 'Sweden', 'norvège': 'Norway', 'danemark': 'Denmark',
    'finlande': 'Finland', 'irlande': 'Ireland', 'royaume-uni': 'United Kingdom',
    'états-unis': 'United States', 'etats-unis': 'United States',
    'russie': 'Russia', 'chine': 'China', 'japon': 'Japan', 'inde': 'India',
    'brésil': 'Brazil', 'mexique': 'Mexico', 'australie': 'Australia',
    'maroc': 'Morocco', 'égypte': 'Egypt', 'argentine': 'Argentina',
    'hongrie': 'Hungary', 'roumanie': 'Romania', 'croatie': 'Croatia',
    'république tchèque': 'Czechia', 'francia': 'France',
    'tunisie': 'Tunisia', 'algérie': 'Algeria',
    'la réunion': 'France', 'réunion': 'France',
    'polynésie française': 'France',
    'nouvelle-calédonie': 'France',
    'estonie': 'Estonia',
    'lituanie': 'Lithuania',
    'bulgarie': 'Bulgaria',
    'sénégal': 'Senegal',
    'france - la réunion': 'France',
    
    # Französisch (mit Grossbuchstaben)
    'États-Unis': 'United States',
    'Royaume-Uni': 'United Kingdom', 
    'Pays-Bas': 'Netherlands',
    'Nouvelle-Calédonie': 'France',
    
    # Deutsch
    'deutschland': 'Germany', 'frankreich': 'France', 'spanien': 'Spain',
    'italien': 'Italy', 'schweiz': 'Switzerland', 'österreich': 'Austria',
    'belgien': 'Belgium', 'niederlande': 'Netherlands', 'polen': 'Poland',
    'griechenland': 'Greece', 'türkei': 'Turkey', 'schweden': 'Sweden',
    'norwegen': 'Norway', 'dänemark': 'Denmark', 'finnland': 'Finland',
    'irland': 'Ireland', 'großbritannien': 'United Kingdom',
    'vereinigte staaten': 'United States', 'russland': 'Russia',
    'china': 'China', 'japan': 'Japan', 'indien': 'India',
    'brasilien': 'Brazil', 'mexiko': 'Mexico', 'kanada': 'Canada',
    'australien': 'Australia', 'neuseeland': 'New Zealand',
    'südafrika': 'South Africa', 'ägypten': 'Egypt', 'marokko': 'Morocco',
    'argentinien': 'Argentina', 'tschechien': 'Czechia', 'ungarn': 'Hungary',
    'rumänien': 'Romania', 'kroatien': 'Croatia', 'portugal': 'Portugal',
    'luxemburg': 'Luxembourg',
    'vereinigte staaten von amerika': 'United States',
    'vereinigtes königreich': 'United Kingdom',
    'welt': 'Germany',
    
    # Spanisch
    'alemania': 'Germany', 'españa': 'Spain', 'suiza': 'Switzerland',
    'países bajos': 'Netherlands', 'reino unido': 'United Kingdom',
    'estados unidos': 'United States', 'japón': 'Japan', 'brasil': 'Brazil',
    'méxico': 'Mexico', 'bélgica': 'Belgium', 'perú': 'Peru',
    'mundo': 'Spain',
    'marruecos': 'Morocco',
    'panamá': 'Panama',
    
    # Italienisch
    'germania': 'Germany', 'spagna': 'Spain', 'svizzera': 'Switzerland',
    'paesi bassi': 'Netherlands', 'regno unito': 'United Kingdom',
    'stati uniti': 'United States', 'giappone': 'Japan', 'italia': 'Italy',
    
    # Niederländisch
    'duitsland': 'Germany', 'frankrijk': 'France', 'spanje': 'Spain',
    'italië': 'Italy', 'zwitserland': 'Switzerland', 'oostenrijk': 'Austria',
    'belgië': 'Belgium', 'nederland': 'Netherlands',
    
    # Portugiesisch
    'alemanha': 'Germany', 'frança': 'France', 'espanha': 'Spain',
    'itália': 'Italy', 'suíça': 'Switzerland', 'áustria': 'Austria',
    'holanda': 'Netherlands', 'japão': 'Japan', 'canadá': 'Canada',
    
    # Polnisch
    'polska': 'Poland', 'niemcy': 'Germany', 'francja': 'France',
    'hiszpania': 'Spain', 'włochy': 'Italy',
    
    # Tschechisch
    'česko': 'Czechia', 'německo': 'Germany', 'francie': 'France',
    
    # Kroatisch/Serbisch
    'hrvatska': 'Croatia', 'njemačka': 'Germany',
    'francuska': 'France',
    
    # Skandinavisch
    'sverige': 'Sweden', 'tyskland': 'Germany',
    'danmark': 'Denmark', 'norge': 'Norway',
    'suomi': 'Finland',
    'frankrike': 'France',
    
    # Slowenisch
    'slovenija': 'Slovenia',
    
    # Osteuropa
    'magyarország': 'Hungary',
    'slovensko': 'Slovakia',
    'românia': 'Romania',
    'lietuva': 'Lithuania',
    'българия': 'Bulgaria',
    'србија': 'Serbia',
    'россия': 'Russia',
    
    # Russisch
    'франция': 'France',
    'германия': 'Germany',
    
    # Griechisch
    'ελλάδα': 'Greece',
    
    # Asiatisch
    'ประเทศไทย': 'Thailand', 'ประเทศไทย (thai)': 'Thailand',
    '日本': 'Japan',
    
    # Englische Varianten
    'usa': 'United States', 'great britain': 'United Kingdom',
    'england': 'United Kingdom', 'holland': 'Netherlands',
    'the netherlands': 'Netherlands', 'czech republic': 'Czechia',
    'russian federation': 'Russia',
    'scotland': 'United Kingdom',
    'palestinian territories': 'Palestine',
    'european union': 'Germany',  # meist deutsche/französische Produkte
    
    # Sonstige
    'monde': 'France',
    'world': 'United States',
}


def clean_name(name):
    if not name:
        return None
    return name.replace('-', ' ').lower().strip()


def main():
    print("Step 7: Country-Mapping")
    
    conn = psycopg2.connect(
        dbname=DBNAME, user=USER, password=PASSWORD, host=HOST, port=PORT
    )
    cur = conn.cursor()
    
    cur.execute("""
        SELECT DISTINCT country_name FROM country 
        WHERE country_code IS NOT NULL OR m49_code IS NOT NULL
    """)
    standard_countries = {row[0].lower(): row[0] for row in cur.fetchall()}
    
    cur.execute("SELECT DISTINCT country_name FROM country")
    all_countries = [row[0] for row in cur.fetchall()]
    
    mappings = []
    for off_name in all_countries:
        if not off_name or len(off_name) < 2:
            continue
        if off_name.startswith('#') or off_name.startswith('{') or off_name.isdigit():
            continue
        
        clean = clean_name(off_name)
        if not clean:
            continue
        
        standard_name = None
        
        if clean in standard_countries:
            standard_name = standard_countries[clean]
        elif off_name in TRANSLATIONS:
            potential = TRANSLATIONS[off_name]
            if potential.lower() in standard_countries:
                standard_name = standard_countries[potential.lower()]
        elif clean in TRANSLATIONS:
            potential = TRANSLATIONS[clean]
            if potential.lower() in standard_countries:
                standard_name = standard_countries[potential.lower()]
        elif ':' in off_name:
            prefix_removed = off_name.split(':')[-1].lower().strip()
            if prefix_removed in standard_countries:
                standard_name = standard_countries[prefix_removed]
            elif prefix_removed in TRANSLATIONS:
                potential = TRANSLATIONS[prefix_removed]
                if potential.lower() in standard_countries:
                    standard_name = standard_countries[potential.lower()]
        
        if standard_name:
            mappings.append((off_name, standard_name))
    
    cur.execute("DELETE FROM country_alias")
    if mappings:
        execute_batch(cur, """
            INSERT INTO country_alias (alias_name, country_name)
            VALUES (%s, %s) ON CONFLICT DO NOTHING
        """, mappings)
    conn.commit()
    
    cur.execute("SELECT COUNT(*) FROM country_alias")
    print(f"  {cur.fetchone()[0]} Mappings created")
    
    cur.close()
    conn.close()


if __name__ == "__main__":
    main()