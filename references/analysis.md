# Local run

Use a new absolute directory RUN per snapshot. Pass a bare verified public domain and ISO country code. Example for a requested US scan:

```sh
python3 "$S/scripts/scan.py" "$DOMAIN" US "$RUN/scan"
DRAFT="$RUN/scan/draft.json"
node "$S/scripts/score.cjs" "$DRAFT" > "$RUN/report.json"
```

The scanner uses public Storefront GraphQL BEST_SELLING, 250 per page, market context and cursor checks. Confirm final hasNextPage false, raw counts and currency. Retry with --version 2025-07 in a new directory only on version rejection. If access fails use verified ordered exports or report blocked. Do not substitute unsorted products. A 429 calls for waiting.

## Phase 1 and 2

Update draft JSON with a local data script. Store each completed stage separately in RUN. Confirm checkout extras and standalone giveaways, add any additional verified handles to excluded, retain raw rows. Run score.cjs again after changes. Use the report's proven list, already backfilled and filtered. Map just those handles in broad to human-readable retail categories based on full titles and productType. Preserve paid items with gifts. Use Other when unclear. For Phase 2 set phase to 2, rerun score.cjs, extend broad for missing emerging handles only. Run after the last requested scoring stage:

```sh
python3 "$S/scripts/thumbs.py" "$DRAFT" "$RUN/report.json"
```

Keep thumbnails as inline 96px JPEGs, up to 900. Report missing images. Save draft.scan as a separate scan JSON. Check that date is earlier of createdAt and publishedAt. Score is older items in lower inferred levels divided by raw catalog size minus one, times 100. Equal-level pairs do not count. Only positive scores qualify. A single snapshot cannot establish growth, unit sales, revenue or profit.

## Phase 3

Create store-specific groups from the whole eligible catalog, using product nouns before adjectives, checking five representative groups where possible. Merge synonyms, separate different shopping intents. Group each eligible handle exactly once. Assign draft.groups an object with domain and groups array. Each group has name, term (lowercase buyer query), mixed (boolean), handles (array). Mark add-on groups addon true. Keep mixed groups but skip both types in Trends. For a numerical sample choose distinct groups by 20% proven, 20% emerging, 30% assortment depth, 30% potential gaps with a concrete store reason. Use largest remainders, redistribute shortages. Save the queue.

Use the two most recent complete calendar years and requested country. Estimate ceil(1 + 8 × groups / 60) minutes before retries. In a fresh private working directory create plan.json like the example, replacing dates, domain, terms and market:

```json
{"domain":"example.com","geo":"US","market":"United States","years":[2024,2025],"batches":[["table lamp","floor lamp","paper lamp"],["table lamp","portable lamp"]]}
```

Run `python3 "$S/scripts/trends.py" plan.json` there. The first batch has up to five terms, each subsequent batch starts with a reliable measured anchor plus up to four new terms. It caches scoped weekly data, checks overlap, rescales monthly values and updates checkpoint.json and trends.json. Stop the process if asked to stop. Resume with the same plan and directory. On a rejected anchor retain completed batches and move the affected and later cache files aside before changing the plan. Append targeted retries for low-resolution terms with closer anchors. Compare two lines with independent Google Trends queries or exports if possible. If unavailable report partial coverage. Unchecked terms are omitted, insufficient ones have s null. No simulated points, no eight-week comparisons. For manual collection use the same 24 monthly values on a shared scale. Set draft.trends to trends.json, phase to 3. Run score.cjs again. A gap requires real products, zero proven entries and at least 30% higher mean Q4 relative interest versus January–September. Zero gaps is valid.

## Phase 4

Set phase to 4. Use the dashboard check report. Verify picks alternate Proven, Emerging and Untapped until each list runs out. Each individual appears once. Collection entries keep their own counts. Join keys to the product handles or collection terms for the CSV, include priority, source, URL, currency, price, rank, score, Q4 lift and data status as available. Escape spreadsheet formula prefixes in untrusted text. Verify ZIP integrity and source bytes before linking. Separate any editorial shortlist from the template's priority order.
