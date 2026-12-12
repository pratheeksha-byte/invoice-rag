# Edge cases log

Keep this updated as you test. Interviewers love this file: it shows you found real problems and fixed them.

| # | What went wrong | How I found it | Fix | Status |
|---|---|---|---|---|
| 1 | Duplicate file `invoice_INV-1042_copy_FINAL(2).txt` would be indexed twice | Looked at ingestion report | Hash the normalized text and skip duplicates | Fixed |
| 2 | (example) Ledger says INV-2210 "Pending" but email says hold payment | Test question about INV-2210 | Prompt rule 5: surface conflicts and cite both | Fixed |
| 3 | | | | |
