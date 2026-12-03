| pair | variant | param | est total (B) | est req | est resp | paid req (B) | est USD |
|---|---|---:|---:|---:|---:|---:|---:|
| 1-bigfield/random | A mono: recreate all | 100 | 3,711 | 3,301 | 410 | 3,277 | $0.2227 |
| 1-bigfield/random | B1 split: no fetch | 100 | 3,614 | 3,204 | 410 | 3,178 | $0.2168 |
| 1-bigfield/random | B2 split: fetch meta | 100 | 3,877 | 3,467 | 410 | 3,439 | $0.2326 |
| 6-dblfetch/random | fetch meta twice | 100 | 3,882 | 3,472 | 410 | 3,443 | $0.2329 |
| 1-bigfield/random | A mono: recreate all | 1000 | 4,510 | 4,100 | 410 | 4,073 | $0.2706 |
| 1-bigfield/random | B1 split: no fetch | 1000 | 3,616 | 3,206 | 410 | 3,173 | $0.2170 |
| 1-bigfield/random | B2 split: fetch meta | 1000 | 4,691 | 4,281 | 410 | 4,248 | $0.2815 |
| 6-dblfetch/random | fetch meta twice | 1000 | 4,690 | 4,280 | 410 | 4,251 | $0.2814 |
| 1-bigfield/random | A mono: recreate all | 10000 | 11,540 | 11,130 | 410 | 11,095 | $0.6924 |
| 1-bigfield/random | B1 split: no fetch | 10000 | 3,619 | 3,209 | 410 | 3,179 | $0.2171 |
| 1-bigfield/random | B2 split: fetch meta | 10000 | 11,724 | 11,314 | 410 | 11,266 | $0.7034 |
| 6-dblfetch/random | fetch meta twice | 10000 | 11,712 | 11,302 | 410 | 11,270 | $0.7027 |
| 1-bigfield/random | A mono: recreate all | 50000 | 42,617 | 42,207 | 410 | 42,179 | $2.5570 |
| 1-bigfield/random | B1 split: no fetch | 50000 | 3,621 | 3,211 | 410 | 3,179 | $0.2173 |
| 1-bigfield/random | B2 split: fetch meta | 50000 | 42,782 | 42,372 | 410 | 42,241 | $2.5669 |
| 6-dblfetch/random | fetch meta twice | 50000 | 42,700 | 42,290 | 410 | 42,429 | $2.5620 |
| 1-bigfield/repeat | A mono: recreate all | 100 | 3,624 | 3,214 | 410 | 3,187 | $0.2174 |
| 1-bigfield/repeat | B1 split: no fetch | 100 | 3,615 | 3,205 | 410 | 3,180 | $0.2169 |
| 1-bigfield/repeat | B2 split: fetch meta | 100 | 3,796 | 3,386 | 410 | 3,358 | $0.2278 |
| 6-dblfetch/repeat | fetch meta twice | 100 | 3,796 | 3,386 | 410 | 3,365 | $0.2278 |
| 1-bigfield/repeat | A mono: recreate all | 1000 | 3,619 | 3,209 | 410 | 3,188 | $0.2171 |
| 1-bigfield/repeat | B1 split: no fetch | 1000 | 3,618 | 3,208 | 410 | 3,184 | $0.2171 |
| 1-bigfield/repeat | B2 split: fetch meta | 1000 | 3,809 | 3,399 | 410 | 3,376 | $0.2285 |
| 6-dblfetch/repeat | fetch meta twice | 1000 | 3,814 | 3,404 | 410 | 3,376 | $0.2288 |
| 1-bigfield/repeat | A mono: recreate all | 10000 | 3,653 | 3,243 | 410 | 3,215 | $0.2192 |
| 1-bigfield/repeat | B1 split: no fetch | 10000 | 3,614 | 3,204 | 410 | 3,184 | $0.2168 |
| 1-bigfield/repeat | B2 split: fetch meta | 10000 | 3,805 | 3,395 | 410 | 3,371 | $0.2283 |
| 6-dblfetch/repeat | fetch meta twice | 10000 | 3,803 | 3,393 | 410 | 3,369 | $0.2282 |
| 1-bigfield/repeat | A mono: recreate all | 50000 | 3,666 | 3,256 | 410 | 3,228 | $0.2200 |
| 1-bigfield/repeat | B1 split: no fetch | 50000 | 3,613 | 3,203 | 410 | 3,173 | $0.2168 |
| 1-bigfield/repeat | B2 split: fetch meta | 50000 | 3,827 | 3,417 | 410 | 3,387 | $0.2296 |
| 6-dblfetch/repeat | fetch meta twice | 50000 | 3,828 | 3,418 | 410 | 3,397 | $0.2297 |
| 2-observers | create: 0 readers | 0 | 3,958 | 3,545 | 413 | 3,523 | $0.2375 |
| 2-observers | update: 0 readers | 0 | 4,142 | 3,729 | 413 | 3,702 | $0.2485 |
| 2-observers | create: 1 reader @p1 (same node) | 1 | 4,055 | 3,642 | 413 | 3,624 | $0.2433 |
| 2-observers | update: 1 reader @p1 (same node) | 1 | 4,241 | 3,828 | 413 | 3,809 | $0.2545 |
| 2-observers | create: 6 readers @p1 (same node) | 6 | 4,565 | 4,152 | 413 | 4,135 | $0.2739 |
| 2-observers | update: 6 readers @p1 (same node) | 6 | 4,761 | 4,348 | 413 | 4,324 | $0.2857 |
| 2-observers | create: 1 reader @p2 | 1 | 4,323 | 3,910 | 413 | 3,888 | $0.2594 |
| 2-observers | update: 1 reader @p2 | 1 | 4,507 | 4,094 | 413 | 4,072 | $0.2704 |
| 2-observers | create: 6 readers @p2 (1 node) | 6 | 4,827 | 4,414 | 413 | 4,389 | $0.2896 |
| 2-observers | update: 6 readers @p2 (1 node) | 6 | 5,010 | 4,597 | 413 | 4,579 | $0.3006 |
| 2-observers | create: 2 readers @p2,p3 | 2 | 4,694 | 4,281 | 413 | 4,248 | $0.2816 |
| 2-observers | update: 2 readers @p2,p3 | 2 | 4,878 | 4,465 | 413 | 4,441 | $0.2927 |
| 2-observers | create: 12 readers @p2,p3 | 12 | 5,694 | 5,281 | 413 | 5,252 | $0.3416 |
| 2-observers | update: 12 readers @p2,p3 | 12 | 5,892 | 5,479 | 413 | 5,447 | $0.3535 |
| 3-batch | 1 tx with N creates | 1 | 3,664 | 3,252 | 412 | 3,223 | $0.2198 |
| 3-batch | N separate txs (sum) | 1 | 3,665 |  |  | 3,219 | $0.2199 |
| 3-batch | 1 tx with N creates | 5 | 4,134 | 3,722 | 412 | 3,691 | $0.2480 |
| 3-batch | N separate txs (sum) | 5 | 18,304 |  |  | 16,114 | $1.0982 |
| 3-batch | 1 tx with N creates | 20 | 5,824 | 5,412 | 412 | 5,374 | $0.3494 |
| 3-batch | N separate txs (sum) | 20 | 73,210 |  |  | 64,471 | $4.3926 |
| 4-workflow | A1 propose (tx1, p1 pays) | 1 | 3,454 | 3,042 | 412 | 3,006 | $0.2072 |
| 4-workflow | A2 accept (tx2, p2 pays) | 1 | 3,658 | 3,247 | 411 | 3,223 | $0.2195 |
| 4-workflow | B direct via Minter | 1 | 3,666 | 3,254 | 412 | 3,217 | $0.2200 |
