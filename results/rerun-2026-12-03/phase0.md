| pair | variant | param | est total (B) | est req | est resp | paid req (B) | est USD |
|---|---|---:|---:|---:|---:|---:|---:|
| 1-bigfield/random | A mono: recreate all | 100 | 3,717 | 3,307 | 410 | 3,279 | $0.2230 |
| 1-bigfield/random | B1 split: no fetch | 100 | 3,616 | 3,206 | 410 | 3,179 | $0.2170 |
| 1-bigfield/random | B2 split: fetch meta | 100 | 3,891 | 3,481 | 410 | 3,449 | $0.2335 |
| 6-dblfetch/random | fetch meta twice | 100 | 3,883 | 3,473 | 410 | 3,452 | $0.2330 |
| 1-bigfield/random | A mono: recreate all | 1000 | 4,522 | 4,112 | 410 | 4,085 | $0.2713 |
| 1-bigfield/random | B1 split: no fetch | 1000 | 3,618 | 3,208 | 410 | 3,183 | $0.2171 |
| 1-bigfield/random | B2 split: fetch meta | 1000 | 4,691 | 4,281 | 410 | 4,253 | $0.2815 |
| 6-dblfetch/random | fetch meta twice | 1000 | 4,693 | 4,283 | 410 | 4,247 | $0.2816 |
| 1-bigfield/random | A mono: recreate all | 10000 | 11,548 | 11,138 | 410 | 11,103 | $0.6929 |
| 1-bigfield/random | B1 split: no fetch | 10000 | 3,616 | 3,206 | 410 | 3,181 | $0.2170 |
| 1-bigfield/random | B2 split: fetch meta | 10000 | 11,702 | 11,292 | 410 | 11,260 | $0.7021 |
| 6-dblfetch/random | fetch meta twice | 10000 | 11,698 | 11,288 | 410 | 11,279 | $0.7019 |
| 1-bigfield/random | A mono: recreate all | 50000 | 42,546 | 42,136 | 410 | 42,101 | $2.5528 |
| 1-bigfield/random | B1 split: no fetch | 50000 | 3,612 | 3,202 | 410 | 3,182 | $0.2167 |
| 1-bigfield/random | B2 split: fetch meta | 50000 | 42,618 | 42,208 | 410 | 42,256 | $2.5571 |
| 6-dblfetch/random | fetch meta twice | 50000 | 42,613 | 42,203 | 410 | 42,358 | $2.5568 |
| 1-bigfield/repeat | A mono: recreate all | 100 | 3,617 | 3,207 | 410 | 3,178 | $0.2170 |
| 1-bigfield/repeat | B1 split: no fetch | 100 | 3,616 | 3,206 | 410 | 3,179 | $0.2170 |
| 1-bigfield/repeat | B2 split: fetch meta | 100 | 3,797 | 3,387 | 410 | 3,363 | $0.2278 |
| 6-dblfetch/repeat | fetch meta twice | 100 | 3,803 | 3,393 | 410 | 3,360 | $0.2282 |
| 1-bigfield/repeat | A mono: recreate all | 1000 | 3,631 | 3,221 | 410 | 3,191 | $0.2179 |
| 1-bigfield/repeat | B1 split: no fetch | 1000 | 3,620 | 3,210 | 410 | 3,184 | $0.2172 |
| 1-bigfield/repeat | B2 split: fetch meta | 1000 | 3,802 | 3,392 | 410 | 3,369 | $0.2281 |
| 6-dblfetch/repeat | fetch meta twice | 1000 | 3,800 | 3,390 | 410 | 3,370 | $0.2280 |
| 1-bigfield/repeat | A mono: recreate all | 10000 | 3,648 | 3,238 | 410 | 3,213 | $0.2189 |
| 1-bigfield/repeat | B1 split: no fetch | 10000 | 3,617 | 3,207 | 410 | 3,177 | $0.2170 |
| 1-bigfield/repeat | B2 split: fetch meta | 10000 | 3,798 | 3,388 | 410 | 3,367 | $0.2279 |
| 6-dblfetch/repeat | fetch meta twice | 10000 | 3,807 | 3,397 | 410 | 3,368 | $0.2284 |
| 1-bigfield/repeat | A mono: recreate all | 50000 | 3,666 | 3,256 | 410 | 3,234 | $0.2200 |
| 1-bigfield/repeat | B1 split: no fetch | 50000 | 3,612 | 3,202 | 410 | 3,169 | $0.2167 |
| 1-bigfield/repeat | B2 split: fetch meta | 50000 | 3,829 | 3,419 | 410 | 3,392 | $0.2297 |
| 6-dblfetch/repeat | fetch meta twice | 50000 | 3,830 | 3,420 | 410 | 3,395 | $0.2298 |
| 2-observers | create: 0 readers | 0 | 3,959 | 3,546 | 413 | 3,525 | $0.2375 |
| 2-observers | update: 0 readers | 0 | 4,149 | 3,736 | 413 | 3,706 | $0.2489 |
| 2-observers | create: 1 reader @p1 (same node) | 1 | 4,065 | 3,652 | 413 | 3,631 | $0.2439 |
| 2-observers | update: 1 reader @p1 (same node) | 1 | 4,257 | 3,844 | 413 | 3,808 | $0.2554 |
| 2-observers | create: 6 readers @p1 (same node) | 6 | 4,575 | 4,162 | 413 | 4,131 | $0.2745 |
| 2-observers | update: 6 readers @p1 (same node) | 6 | 4,768 | 4,355 | 413 | 4,325 | $0.2861 |
| 2-observers | create: 1 reader @p2 | 1 | 4,334 | 3,921 | 413 | 3,896 | $0.2600 |
| 2-observers | update: 1 reader @p2 | 1 | 4,518 | 4,105 | 413 | 4,079 | $0.2711 |
| 2-observers | create: 6 readers @p2 (1 node) | 6 | 4,847 | 4,434 | 413 | 4,401 | $0.2908 |
| 2-observers | update: 6 readers @p2 (1 node) | 6 | 5,034 | 4,621 | 413 | 4,597 | $0.3020 |
| 2-observers | create: 2 readers @p2,p3 | 2 | 4,707 | 4,294 | 413 | 4,266 | $0.2824 |
| 2-observers | update: 2 readers @p2,p3 | 2 | 4,892 | 4,479 | 413 | 4,457 | $0.2935 |
| 2-observers | create: 12 readers @p2,p3 | 12 | 5,705 | 5,292 | 413 | 5,271 | $0.3423 |
| 2-observers | update: 12 readers @p2,p3 | 12 | 5,898 | 5,485 | 413 | 5,455 | $0.3539 |
| 3-batch | 1 tx with N creates | 1 | 3,670 | 3,258 | 412 | 3,228 | $0.2202 |
| 3-batch | N separate txs (sum) | 1 | 3,658 |  |  | 3,223 | $0.2195 |
| 3-batch | 1 tx with N creates | 5 | 4,130 | 3,718 | 412 | 3,696 | $0.2478 |
| 3-batch | N separate txs (sum) | 5 | 18,307 |  |  | 16,115 | $1.0984 |
| 3-batch | 1 tx with N creates | 20 | 5,823 | 5,411 | 412 | 5,372 | $0.3494 |
| 3-batch | N separate txs (sum) | 20 | 73,266 |  |  | 64,500 | $4.3960 |
| 4-workflow | A1 propose (tx1, p1 pays) | 1 | 3,449 | 3,037 | 412 | 3,013 | $0.2069 |
| 4-workflow | A2 accept (tx2, p2 pays) | 1 | 3,656 | 3,245 | 411 | 3,220 | $0.2194 |
| 4-workflow | B direct via Minter | 1 | 3,664 | 3,252 | 412 | 3,225 | $0.2198 |
