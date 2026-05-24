import asyncio
import aiohttp
import itertools

# =========================
# CONFIG
# =========================
BASE_WORDS = ["energy", "on"]
TLDS = [".com", ".net", ".io"]
PREFIXES = ["get", "go", "try", ""]
SUFFIXES = ["app", "online", "hub", ""]

# =========================
# GERAR VARIAÇÕES
# =========================
def generate_domains(words):
    variations = set()

    joined = "".join(words)
    dashed = "-".join(words)

    for prefix, suffix in itertools.product(PREFIXES, SUFFIXES):
        for base in [joined, dashed]:
            domain_name = f"{prefix}{base}{suffix}".lower()
            variations.add(domain_name)

    domains = []
    for name in variations:
        for tld in TLDS:
            domains.append(name + tld)

    return sorted(domains)


# =========================
# CHECAR DISPONIBILIDADE (RDAP)
# =========================
async def check_domain(session, domain):
    url = f"https://rdap.org/domain/{domain}"

    try:
        async with session.get(url, timeout=5) as response:
            if response.status == 404:
                return domain, "AVAILABLE"
            elif response.status == 200:
                return domain, "TAKEN"
            else:
                return domain, f"UNKNOWN ({response.status})"

    except Exception as e:
        return domain, f"ERROR"


# =========================
# EXECUÇÃO ASSÍNCRONA
# =========================
async def run_check(domains):
    results = []

    connector = aiohttp.TCPConnector(limit=50)
    async with aiohttp.ClientSession(connector=connector) as session:
        tasks = [check_domain(session, d) for d in domains]

        for future in asyncio.as_completed(tasks):
            result = await future
            print(f"{result[0]:30} -> {result[1]}")
            results.append(result)

    return results


# =========================
# MAIN
# =========================
if __name__ == "__main__":
    domains = generate_domains(BASE_WORDS)

    print(f"\n🔎 Checking {len(domains)} domains...\n")

    results = asyncio.run(run_check(domains))

    # Salvar disponíveis
    available = [d for d, status in results if status == "AVAILABLE"]

    print("\n✅ AVAILABLE DOMAINS:")
    for d in available:
        print(d)

    # opcional: salvar arquivo
    with open("available_domains.txt", "w") as f:
        for d in available:
            f.write(d + "\n")