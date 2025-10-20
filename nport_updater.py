import os
import requests
import gzip
import json
import pandas as pd
from tqdm import tqdm
from datetime import datetime
import time

# Create data directory
os.makedirs("data", exist_ok=True)

# List of your CEF tickers
TARGET_FUNDS = set("""
BME BSTZ TYG BCX UTF NXG PAXS BST RFI MCI ENX RNP MEGI NOM BUI ASGI BGR AGD AIO
FAX UTG TY BCAT PDX RFMZ RMMZ THQ EOT RIV BYM VBF HTD MQT DBL ARDC ETG JLS NBB
BMEZ EVG VKI PSF RLTY JHS GBAB TEAF RVT ETB BGX NMS HPS EVT BKN GUG NXJ JCE DPG
ECC MUE BTX CEV BMN IQI GLQ VFL RFM NPCT MHN FOF SDHY OPP OIA NHS FPF FINS ETY
DTF DIAX THW ETO CII AFB ZTR ISD ETV JPI ETX VGM VPV MVT KYN IGR HQL HPF GHY
EIM EIC LDP EARN SWZ NMT KIO JMM IIM IFN HEQ FCO ERC BOE BIT BDJ EOI NBXG PDT
NML MYN GDO FFC EXG ETW EMO BTT BTA BLE BGY BHV FT HPI SPE MMD MIY EFT IHD PTY
BGT EHI NDMO VTN VLT SCD PGZ PCN AEF TEI NRO CXH RQI HGLB EVN EFR GDV BBN PEO
DFP NMAI NMZ NEA MYI MUJ MPA MMU JOF IGA ETJ DMO BGB SBI LEO GLO CXE VMO DMB CLM
BFK SPXX LGI BNY BHK PMM MGF CRF WDI WIW WIA NXN NRK MUC MMT JGH IDE GNT RMM DSU
DSM BSL AWP AVK AOD EOS GCV NBH ECAT DMA VCV PFO NXP BWG BTZ FSCO MFM MCN PIM
MIN CIK FTHY VGI STK PCF NVG NUV NCZ MPV MCR HYT HQH GDL FCT DSL DLY ADX ACP EDF
PHK IAF IAE JRS CCIF CMU USA RMT PMO PFN NAN HIX GLV GGZ GAB FTF BXMX BLW BTO RSF
GF CIF GGT TUR RWAY THY BANX FULTP TBLD HFRO PDO AFCG VVR OCCI EICA SOR RGT RA
QQQX PTA PSLV PNI PHT PFL PFD OXLC NQP NNY NMCO NKX NAD NAC MYD MXF MXE MSD MQY
MHF KTF JRI JQC JPC IGD NPFD GGN FUND FLC EVM EOD EMD EEA EDD EAD RMI DHY DHF CSQ
CPZ CHY CHW CHI CGO CET CCD HERZ BGH XFLT GLU TSI ACV PPT PML NCA NAZ MVF HIO PDI
KF RCS NIM JFR GOF EVF GUT NFJ BKT NMI FMY ERH SPMC GRX NXC NIE PCM BFZ EVV NXDT
RCG BXSL HYI PHD VKQ AWF OBDC NZF NPV BCV HNW DNP FFA WEA PAI MHD JEQ MUA ASG NUW
PCQ STEW FMN ASA NCV IGI FRA ECF TWN JHI TPZ IIF CEE GRF EMF CHN TDF SRV CAF GAM
""".split())

# SEC data base URL
BASE_URL = "https://www.sec.gov/files/dera/data/form-n-port-data-sets/jsonl"

def fetch_dataset(year, month):
    yyyymm = f"{year}-{month:02d}"
    url = f"{BASE_URL}/{yyyymm}.jsonl.gz"
    print(f"Checking {url}")
    try:
        r = requests.get(url, headers={'User-Agent': 'Mozilla/5.0'}, timeout=60)
        if r.status_code != 200:
            print(f"  Skipped {yyyymm} (status {r.status_code})")
            return None

        content = gzip.decompress(r.content).decode('utf-8')
        rows = [json.loads(line) for line in content.splitlines()]
        df = pd.DataFrame(rows)
        df_filtered = df[df['seriesName'].isin(TARGET_FUNDS)]
        if not df_filtered.empty:
            outpath = f"data/{yyyymm}.csv"
            df_filtered.to_csv(outpath, index=False)
            print(f"  Saved {outpath}")
    except Exception as e:
        print(f"  Error for {yyyymm}: {e}")

def main():
    now = datetime.utcnow()
    for year in range(2022, now.year + 1):
        for month in range(1, 13):
            if year == now.year and month > now.month:
                break
            fetch_dataset(year, month)
            time.sleep(3)

if __name__ == "__main__":
    main()
