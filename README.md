# lease-abstract

Commercial real-estate lease abstractor. Pulls key terms from a
lease PDF (rent, escalations, renewal options, TI allowance, exclusive
use, co-tenancy, early-termination). Used by property managers + corp
real estate teams.

## Pricing

- $99/lease (one-shot)
- $799/mo (unlimited, agency tier)
- $4,999/mo CRE platform integration

vs MRI / Yardi enterprise abstracting tools ($25-100K/yr).

## Run

```powershell
cd C:\openclaw-products\lease-abstract
python -m venv .venv
.\.venv\Scripts\activate
pip install -e .
$env:ANTHROPIC_API_KEY="sk-ant-..."

leaseabs abstract acme-warehouse-lease.pdf --out abstracts/acme.json
```
