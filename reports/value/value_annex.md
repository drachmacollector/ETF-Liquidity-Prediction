# Annex: how the numbers of the one page were made

Run `20261223-101912_value`. Amounts in Rs crore, premiums in bps (100 bps = 1%). Code: `esw.value`. Decision: D-072.

## 1. Premium call (G1)

**Call:** the premium is unusual for the fund (at least twice its usual swing and outside its one-year range) and at least 1% above its usual level. Usual level = middle premium of the last 60 days, known the evening before. Result measured 1, 3 and 5 trading days later, at the close.

**Forecast:** the frozen points card of P17, refitted every year on earlier years only, plus the repair of D-072: the middle error of the last 200 cases whose outcome was already known. The 200 was chosen on 2014 to 2023.

|    | cases   | events   | dearer by   | said   | fell by   | error   | came down   | half gone   | events that came down   | worst   |
|:---|:--------|:---------|:------------|:-------|:----------|:--------|:------------|:------------|:------------------------|:--------|
| 1  | 426     | 48       | 265         | 117    | 133       | 171     | 77%         | 52%         | 48                      | -904    |
| 3  | 425     | 48       | 265         | 176    | 225       | 145     | 91%         | 74%         | 48                      | -1,280  |
| 5  | 412     | 47       | 263         | 208    | 247       | 122     | 95%         | 86%         | 47                      | -1,367  |

*(rows: trading days ahead; 95% range over months for 5 days: came down 91 to 98%, fell by 162 to 299 bps)*

**Why the frozen forecast said too little.** It learns from all years since 2010. From 2015 to 2020 a third to two thirds of a gap had gone after 5 days, since 2021 two thirds to all of it. The repair lets recent cases speak louder:

| years        | days ahead   | cases   | fell by   | said now   | said as frozen   | error, now   | error, card as frozen   | error, simple method   | error, all of it goes   |
|:-------------|:-------------|:--------|:----------|:-----------|:-----------------|:-------------|:------------------------|:-----------------------|:------------------------|
| 2014 to 2019 | 1            | 264     | 92        | 65         | 59               | 99           | 100                     | 117                    | 249                     |
| 2014 to 2019 | 3            | 273     | 141       | 105        | 93               | 105          | 110                     | 139                    | 208                     |
| 2014 to 2019 | 5            | 275     | 162       | 130        | 108              | 102          | 113                     | 146                    | 192                     |
| 2020 to 2023 | 1            | 277     | 68        | 78         | 63               | 135          | 134                     | 138                    | 299                     |
| 2020 to 2023 | 3            | 273     | 130       | 159        | 117              | 165          | 163                     | 169                    | 249                     |
| 2020 to 2023 | 5            | 277     | 160       | 190        | 143              | 162          | 164                     | 173                    | 219                     |
| 2024 to 2026 | 1            | 426     | 133       | 117        | 87               | 171          | 172                     | 184                    | 187                     |
| 2024 to 2026 | 3            | 425     | 225       | 176        | 135              | 145          | 165                     | 189                    | 120                     |
| 2024 to 2026 | 5            | 412     | 247       | 208        | 154              | 122          | 153                     | 184                    | 106                     |

Read honestly: in today's market the plainest rule, "all of it goes", is about as good as our forecast (error 106 against 122). In 2014 to 2023 it was much worse. What the system adds today is to say which premiums to call, and when not to trust the rule:

|                       | cases   | dearer by   | fell by   | came down   |
|:----------------------|:--------|:------------|:----------|:------------|
| called                | 412     | 263         | 247       | 95%         |
| 1% dear, not called   | 370     | 151         | 108       | 81%         |
| any day, 0 to 1% dear | 10,685  | 27          | 16        | 68%         |
| every 1% dear day     | 782     | 210         | 181       | 88%         |

By size:

|            | cases   | events   | dearer by   | said   | fell by   | error   | came down   | half gone   | events that came down   | worst   |
|:-----------|:--------|:---------|:------------|:-------|:----------|:--------|:------------|:------------|:------------------------|:--------|
| 1 to 2%    | 216     | 36       | 141         | 121    | 121       | 83      | 93%         | 81%         | 35                      | -1,367  |
| 2 to 3%    | 89      | 25       | 243         | 203    | 225       | 127     | 96%         | 90%         | 25                      | -1,281  |
| 3 to 5%    | 69      | 13       | 390         | 312    | 386       | 134     | 100%        | 91%         | 13                      | 32      |
| 5% or more | 38      | 8        | 770         | 527    | 758       | 307     | 97%         | 92%         | 8                       | -722    |

By state of the market on the evening of the call (section 2):

|          | cases   | events   | dearer by   | said   | fell by   | error   | came down   | half gone   | events that came down   | worst   |
|:---------|:--------|:---------|:------------|:-------|:----------|:--------|:------------|:------------|:------------------------|:--------|
| ALARM    | 149     | 5        | 349         | 261    | 397       | 193     | 98%         | 91%         | 5                       | -722    |
| PRESSURE | 31      | 6        | 201         | 146    | -19       | 257     | 71%         | 58%         | 5                       | -1,367  |
| calm     | 230     | 45       | 215         | 181    | 184       | 58      | 96%         | 86%         | 45                      | -417    |

By fund, Mirae first:

|            | cases   | events   | dearer by   | said   | fell by   | error   | came down   | half gone   | events that came down   | worst   |
|:-----------|:--------|:---------|:------------|:-------|:----------|:--------|:------------|:------------|:------------------------|:--------|
| SILVERAG   | 12      | 9        | 194         | 166    | 256       | 119     | 100%        | 92%         | 9                       | 56      |
| GOLDETF    | 8       | 3        | 265         | 214    | 246       | 34      | 100%        | 100%        | 3                       | 88      |
| LICMFGOLD  | 27      | 11       | 335         | 282    | 279       | 80      | 100%        | 85%         | 11                      | 12      |
| SILVERBETA | 22      | 5        | 234         | 161    | 133       | 154     | 77%         | 41%         | 5                       | -436    |
| GOLDBETA   | 20      | 7        | 263         | 203    | 199       | 63      | 95%         | 75%         | 7                       | -63     |
| TATSILV    | 19      | 6        | 470         | 235    | 117       | 572     | 63%         | 53%         | 5                       | -1,367  |
| HDFCGOLD   | 16      | 4        | 231         | 170    | 168       | 41      | 94%         | 81%         | 4                       | -36     |
| GOLDAXIS   | 16      | 6        | 274         | 219    | 245       | 45      | 100%        | 100%        | 6                       | 73      |
| GOLDBEES   | 15      | 8        | 221         | 171    | 212       | 45      | 100%        | 100%        | 8                       | 67      |
| IVZINGOLD  | 15      | 9        | 297         | 252    | 243       | 106     | 87%         | 87%         | 9                       | -138    |
| SILVERAXIS | 15      | 8        | 258         | 198    | 335       | 188     | 100%        | 87%         | 8                       | 70      |
| SILVERBEES | 14      | 10       | 225         | 199    | 253       | 140     | 93%         | 93%         | 10                      | -417    |
| BSLGOLDETF | 14      | 6        | 236         | 201    | 211       | 41      | 100%        | 93%         | 6                       | 5       |
| ESILVER    | 14      | 8        | 196         | 155    | 244       | 154     | 93%         | 93%         | 8                       | -270    |
| SILVERADD  | 13      | 8        | 168         | 139    | 273       | 142     | 100%        | 100%        | 8                       | 79      |
| SILVERIETF | 12      | 8        | 163         | 149    | 241       | 117     | 100%        | 92%         | 8                       | 34      |
| HDFCSILVER | 12      | 5        | 313         | 233    | 357       | 185     | 100%        | 83%         | 5                       | 23      |
| BBNPPGOLD  | 12      | 6        | 278         | 255    | 219       | 67      | 92%         | 83%         | 6                       | -33     |
| QGOLDHALF  | 11      | 5        | 220         | 165    | 227       | 63      | 100%        | 100%        | 5                       | 77      |
| GOLDIETF   | 11      | 2        | 174         | 142    | 126       | 44      | 91%         | 82%         | 2                       | -51     |
| SILVER1    | 11      | 7        | 171         | 155    | 287       | 144     | 100%        | 91%         | 7                       | 31      |
| SBISILVER  | 11      | 5        | 194         | 150    | 291       | 169     | 100%        | 91%         | 5                       | 59      |
| SILVER     | 11      | 6        | 232         | 204    | 285       | 121     | 100%        | 91%         | 6                       | 8       |
| SBIGOLD    | 10      | 3        | 265         | 186    | 248       | 66      | 100%        | 100%        | 3                       | 95      |
| TATAGOLD   | 9       | 4        | 392         | 318    | 355       | 76      | 100%        | 89%         | 4                       | 156     |
| EGOLD      | 9       | 3        | 200         | 177    | 183       | 32      | 100%        | 89%         | 3                       | 75      |
| GOLD360    | 8       | 3        | 390         | 357    | 366       | 68      | 100%        | 100%        | 3                       | 71      |
| GOLDADD    | 8       | 4        | 211         | 177    | 185       | 30      | 100%        | 100%        | 4                       | 109     |
| SILVERCASE | 7       | 3        | 312         | 253    | 419       | 209     | 100%        | 86%         | 3                       | 139     |
| UNIONGOLD  | 7       | 4        | 196         | 185    | 103       | 93      | 86%         | 71%         | 4                       | -247    |
| GOLD1      | 5       | 3        | 217         | 159    | 212       | 53      | 100%        | 100%        | 3                       | 111     |
| SILVER360  | 4       | 2        | 728         | 642    | 1,029     | 387     | 100%        | 100%        | 2                       | 756     |
| GROWWGOLD  | 4       | 1        | 222         | 173    | 183       | 67      | 100%        | 75%         | 1                       | 52      |
| MOGOLD     | 3       | 2        | 188         | 188    | 211       | 35      | 100%        | 100%        | 2                       | 189     |
| GOLDCASE   | 2       | 1        | 395         | 267    | 374       | 107     | 100%        | 100%        | 1                       | 265     |
| MOSILVER   | 2       | 2        | 262         | 262    | 269       | 32      | 100%        | 100%        | 2                       | 246     |
| GROWWSLVR  | 2       | 2        | 485         | 446    | 606       | 160     | 100%        | 100%        | 2                       | 278     |
| AONEGOLD   | 1       | 1        | 382         | 382    | 391       | 9       | 100%        | 100%        | 1                       | 391     |

Every call that was wrong after 5 days:

| fund       | date        | dearer by   | said   | fell   | stage    |
|:-----------|:------------|:------------|:-------|:-------|:---------|
| TATSILV    | 01 Oct 2025 | 135         | 74     | -1,367 | PRESSURE |
| TATSILV    | 06 Oct 2025 | 219         | 108    | -1,281 | PRESSURE |
| TATSILV    | 07 Oct 2025 | 217         | 71     | -970   | PRESSURE |
| TATSILV    | 03 Oct 2025 | 158         | 54     | -940   | PRESSURE |
| TATSILV    | 08 Oct 2025 | 592         | 312    | -722   | ALARM    |
| SILVERBETA | 01 Oct 2025 | 167         | 59     | -436   | PRESSURE |
| SILVERBEES | 18 Dec 2025 | 120         | 105    | -417   | calm     |
| ESILVER    | 08 Oct 2025 | 144         | 138    | -270   | ALARM    |
| UNIONGOLD  | 13 Jan 2026 | 103         | 103    | -247   | calm     |
| SILVERBETA | 30 Sep 2025 | 159         | 81     | -232   | PRESSURE |
| IVZINGOLD  | 21 Jan 2026 | 230         | 230    | -138   | ALARM    |
| GOLDBETA   | 23 Jul 2024 | 149         | 149    | -63    | calm     |
| SILVERBETA | 22 Sep 2025 | 134         | 80     | -56    | calm     |
| GOLDIETF   | 19 Jul 2024 | 107         | 95     | -51    | calm     |
| IVZINGOLD  | 13 Jan 2026 | 198         | 198    | -41    | calm     |
| SILVERBETA | 18 Sep 2025 | 122         | 88     | -41    | calm     |
| HDFCGOLD   | 15 Apr 2024 | 108         | 85     | -36    | calm     |
| BBNPPGOLD  | 19 Jul 2024 | 146         | 146    | -33    | calm     |
| SILVERBETA | 24 Sep 2025 | 162         | 114    | -15    | PRESSURE |
| TATSILV    | 29 Sep 2025 | 216         | 148    | -8     | PRESSURE |
| TATSILV    | 24 Sep 2025 | 134         | 104    | -5     | PRESSURE |

The other side, funds that were cheap: 432 cases, the discount was smaller 5 days later in 88%.

Newest days, after all rules were made:

| date        | fund       | mirae   | dearer by   | said   | fell   | stage    |
|:------------|:-----------|:--------|:------------|:-------|:-------|:---------|
| 25 Nov 2026 | BBNPPGOLD  | False   | 345         | 345    | 308    | calm     |
| 25 Nov 2026 | MOSILVER   | False   | 453         | 453    | 429    | calm     |
| 25 Nov 2026 | SBISILVER  | False   | 191         | 191    | 170    | calm     |
| 25 Nov 2026 | SILVER     | False   | 198         | 198    | 185    | calm     |
| 25 Nov 2026 | SILVER360  | False   | 177         | 177    | 126    | calm     |
| 26 Nov 2026 | ESILVER    | False   | 125         | 125    | 223    | calm     |
| 26 Nov 2026 | HDFCSILVER | False   | 180         | 169    | 304    | calm     |
| 26 Nov 2026 | SBISILVER  | False   | 161         | 161    | 280    | calm     |
| 26 Nov 2026 | SILVER     | False   | 139         | 139    | 257    | calm     |
| 26 Nov 2026 | SILVER1    | False   | 127         | 127    | 240    | calm     |
| 26 Nov 2026 | SILVERAG   | True    | 265         | 265    | 380    | calm     |
| 26 Nov 2026 | SILVERAXIS | False   | 122         | 122    | 242    | calm     |
| 26 Nov 2026 | SILVERIETF | False   | 133         | 133    | 261    | calm     |
| 26 Nov 2026 | TATSILV    | False   | 121         | 121    | 240    | calm     |
| 27 Nov 2026 | EGOLD      | False   | 118         | 118    | 154    | PRESSURE |

**Metal itself dear in India** (5-day middle price against import cost at least 2% above usual). For silver the extra was smaller 20 days later in 18 of 18 events since 2010; for gold not in 2013, when imports were restricted:

| metal   | years        | evenings   | events   | dearer by   | fell by, 5 days   | fell by, 10 days   | fell by, 20 days   | events that came down   |
|:--------|:-------------|:-----------|:---------|:------------|:------------------|:-------------------|:-------------------|:------------------------|
| gold    | 2010 to 2013 | 59         | 3        | 496         | -27               | -10                | -16                | 2                       |
| gold    | 2014 to 2023 | 34         | 3        | 289         | 26                | 35                 | 64                 | 3                       |
| gold    | 2024 to 2026 | 3          | 1        | 233         | 101               | 140                | 218                | 1                       |
| silver  | 2010 to 2013 | 27         | 4        | 299         | 187               | 172                | 230                | 4                       |
| silver  | 2014 to 2023 | 60         | 9        | 333         | 112               | 205                | 280                | 9                       |
| silver  | 2024 to 2026 | 83         | 5        | 580         | 33                | 155                | 348                | 5                       |

## 2. Market alarm (G2)

**Break:** the middle fund of the metal is 2% or more from its usual premium (the project's own limit since P09). **Pressure:** money traded in all funds of the metal (5-day average against the middle of the 60 days before) and the price of the metal in India against import cost are both in the top tenth of all evenings before, both metals, since 2010. **Alarm:** half of the funds at HIGH on the frozen breakdown card.

**What was known when.** The card is frozen since before 2024 was opened. The two pressure signals were picked on 23 December 2026, after October 2025 and January 2026 had been looked at; October 2025 has been seen many times in this project. Only their limits are set by earlier evenings. They follow what the panel said drives premiums in India, supply and demand, but this is no exam.

| signal                     | years        | evenings on   | of evenings   | times on   | right   | same day   | after a break   | false   | breaks   | warned   | days before                                                 | break within 10 days, on   | break within 10 days, off   |
|:---------------------------|:-------------|:--------------|:--------------|:-----------|:--------|:-----------|:----------------|:--------|:---------|:---------|:------------------------------------------------------------|:---------------------------|:----------------------------|
| pressure or alarm          | 2014 to 2023 | 174           | 2885          | 16         | 5       | 4          | 2               | 5       | 22       | 7        | 1, 1, 2, 10, 4, 7, 10                                       | 58%                        | 18%                         |
| pressure or alarm          | 2024 to 2026 | 88            | 1418          | 12         | 3       | 2          | 1               | 6       | 6        | 3        | 2, 10, 10                                                   | 55%                        | 3%                          |
| pressure                   | 2014 to 2023 | 26            | 2885          | 8          | 0       | 2          | 2               | 4       | 22       | 0        |                                                             | 23%                        | 20%                         |
| pressure                   | 2024 to 2026 | 80            | 1418          | 8          | 3       | 0          | 1               | 4       | 6        | 3        | 2, 10, 10                                                   | 60%                        | 3%                          |
| alarm (frozen card)        | 2014 to 2023 | 149           | 2885          | 9          | 5       | 3          | 0               | 1       | 22       | 7        | 1, 1, 2, 10, 4, 7, 10                                       | 64%                        | 18%                         |
| alarm (frozen card)        | 2024 to 2026 | 41            | 1418          | 8          | 1       | 4          | 1               | 2       | 6        | 1        | 9                                                           | 66%                        | 5%                          |
| simple: gap already 1%     | 2014 to 2023 | 682           | 2885          | 47         | 14      | 3          | 0               | 30      | 22       | 19       | 8, 10, 8, 10, 1, 9, 7, 3, 10, 2, 10, 7, 9, 7, 1, 4, 7, 8, 2 | 63%                        | 7%                          |
| simple: gap already 1%     | 2024 to 2026 | 58            | 1418          | 18         | 1       | 5          | 0               | 12      | 6        | 1        | 1                                                           | 52%                        | 5%                          |
| simple: heavy trading only | 2014 to 2023 | 266           | 2885          | 30         | 6       | 6          | 2               | 16      | 22       | 7        | 8, 2, 4, 6, 10, 7, 2                                        | 44%                        | 18%                         |
| simple: heavy trading only | 2024 to 2026 | 204           | 1418          | 15         | 3       | 1          | 0               | 11      | 6        | 3        | 2, 10, 10                                                   | 27%                        | 3%                          |
| simple: dear in India only | 2014 to 2023 | 125           | 2885          | 22         | 3       | 2          | 3               | 14      | 22       | 3        | 9, 1, 6                                                     | 21%                        | 20%                         |
| simple: dear in India only | 2024 to 2026 | 169           | 1418          | 17         | 3       | 0          | 1               | 13      | 6        | 3        | 10, 10, 10                                                  | 33%                        | 3%                          |

"Right": a break came after the first evening, while the signal was on or within 10 trading days after its last evening. "Days before": first evening of the signal among the 10 before a break.

Every time the signal was on since 2024:

| metal   | first evening   | last evening   | evenings on   | days to the break   | largest middle gap   | outcome       |
|:--------|:----------------|:---------------|:--------------|:--------------------|:---------------------|:--------------|
| gold    | 29 Jul 2024     | 05 Aug 2024    | 6             |                     | 148                  | after a break |
| gold    | 11 Apr 2025     | 15 Apr 2025    | 2             |                     | 48                   | false         |
| gold    | 10 Oct 2025     | 24 Oct 2025    | 9             |                     | 138                  | false         |
| gold    | 16 Jan 2026     | 10 Feb 2026    | 15            | 2                   | 835                  | right         |
| gold    | 23 Mar 2026     | 23 Mar 2026    | 1             |                     | 168                  | false         |
| silver  | 29 Jul 2024     | 30 Jul 2024    | 2             |                     | 82                   | false         |
| silver  | 09 Apr 2025     | 11 Apr 2025    | 2             |                     | 51                   | false         |
| silver  | 23 Sep 2025     | 28 Oct 2025    | 23            | 10                  | 349                  | right         |
| silver  | 29 Dec 2025     | 09 Feb 2026    | 25            | 15                  | 1,999                | right         |
| silver  | 04 Mar 2026     | 04 Mar 2026    | 1             |                     | 322                  | same day      |
| silver  | 23 Mar 2026     | 23 Mar 2026    | 1             |                     | 328                  | same day      |
| silver  | 15 May 2026     | 15 May 2026    | 1             |                     | 138                  | false         |

Every break since 2024:

| metal   | first day   | last day    | days at 2% or more   | largest middle gap   | evenings on before   | warned days before   |
|:--------|:------------|:------------|:---------------------|:---------------------|:---------------------|:---------------------|
| gold    | 23 Jul 2024 | 26 Jul 2024 | 3                    | 339                  | 0                    | 0                    |
| gold    | 20 Jan 2026 | 02 Feb 2026 | 5                    | 835                  | 2                    | 2                    |
| silver  | 08 Oct 2025 | 28 Oct 2025 | 10                   | 349                  | 10                   | 10                   |
| silver  | 20 Jan 2026 | 02 Feb 2026 | 6                    | 1,999                | 6                    | 10                   |
| silver  | 04 Mar 2026 | 04 Mar 2026 | 1                    | 322                  | 0                    | 0                    |
| silver  | 23 Mar 2026 | 23 Mar 2026 | 1                    | 328                  | 0                    | 0                    |

Newest days, after all rules were made:

| metal   | first evening   | last evening   | evenings on   | days to the break   | largest middle gap   | outcome   |
|:--------|:----------------|:---------------|:--------------|:--------------------|:---------------------|:----------|
| gold    | 27 Nov 2026     | 30 Nov 2026    | 2             |                     | 98                   | false     |
| silver  | 27 Nov 2026     | 30 Nov 2026    | 2             |                     | 122                  | false     |

Other limits for the pressure stage, 2024 to 2026 (0.9 = top tenth). October 2025 was warned of in all 16:

| heavy trading from   | dear in India from   | evenings on   | times on   | right   | false   | warned   | days before   |
|:---------------------|:---------------------|:--------------|:-----------|:--------|:--------|:---------|:--------------|
| 0.80                 | 0.80                 | 116           | 13         | 3       | 9       | 3        | 7, 10, 10     |
| 0.80                 | 0.85                 | 110           | 10         | 3       | 6       | 3        | 7, 10, 10     |
| 0.80                 | 0.90                 | 91            | 9          | 3       | 5       | 3        | 7, 10, 10     |
| 0.80                 | 0.95                 | 62            | 7          | 2       | 3       | 2        | 10, 10        |
| 0.85                 | 0.80                 | 103           | 10         | 3       | 6       | 3        | 5, 10, 10     |
| 0.85                 | 0.85                 | 100           | 8          | 3       | 4       | 3        | 5, 10, 10     |
| 0.85                 | 0.90                 | 85            | 8          | 3       | 4       | 3        | 5, 10, 10     |
| 0.85                 | 0.95                 | 61            | 6          | 2       | 2       | 2        | 10, 10        |
| 0.90                 | 0.80                 | 95            | 9          | 3       | 5       | 3        | 2, 10, 10     |
| 0.90                 | 0.85                 | 93            | 8          | 3       | 4       | 3        | 2, 10, 10     |
| 0.90                 | 0.90                 | 80            | 8          | 3       | 4       | 3        | 2, 10, 10     |
| 0.90                 | 0.95                 | 60            | 6          | 2       | 2       | 2        | 10, 10        |
| 0.95                 | 0.80                 | 78            | 7          | 2       | 3       | 2        | 8, 5          |
| 0.95                 | 0.85                 | 78            | 7          | 2       | 3       | 2        | 8, 5          |
| 0.95                 | 0.90                 | 68            | 7          | 2       | 3       | 2        | 8, 3          |
| 0.95                 | 0.95                 | 53            | 7          | 1       | 3       | 1        | 8             |

Older years, single funds: chance that a fund is 2% off within 10 days, with and without pressure. It helped in 2011 to 2013 and in gold in 2020 to 2023, and did not in 2014 to 2019 nor in silver in 2022 and 2023:

| date         | metal   | pressure   | fund_days   | evenings   | 2% off within 10 days   |
|:-------------|:--------|:-----------|:------------|:-----------|:------------------------|
| 2011 to 2013 | gold    | False      | 7618        | 671        | 18%                     |
| 2011 to 2013 | gold    | True       | 347         | 32         | 31%                     |
| 2014 to 2019 | gold    | False      | 14744       | 1447       | 29%                     |
| 2014 to 2019 | gold    | True       | 29          | 4          | 28%                     |
| 2020 to 2023 | gold    | False      | 10607       | 975        | 8%                      |
| 2020 to 2023 | gold    | True       | 72          | 7          | 18%                     |
| 2020 to 2023 | silver  | False      | 2191        | 408        | 22%                     |
| 2020 to 2023 | silver  | True       | 62          | 14         | 21%                     |
| 2024 to 2026 | gold    | False      | 13029       | 677        | 5%                      |
| 2024 to 2026 | gold    | True       | 559         | 30         | 42%                     |
| 2024 to 2026 | silver  | False      | 8674        | 659        | 8%                      |
| 2024 to 2026 | silver  | True       | 503         | 47         | 75%                     |

Tested and left out: flows into US silver funds, positions of US futures traders, the MCX and COMEX futures against spot (they moved on 7 to 10 October 2025, together with the premium), and notices that funds of funds stop taking money (first on 10 October 2025, two days after the break).

## 3. Rupees (G3)

Day's average price = money traded / units traded on NSE. "Overpaid": bought 0.5% or more above NAV plus the fund's usual premium. "Given away": sold 0.5% or more below it.

| inside   | traded    | overpaid   | given away   | overpaid, fund 1% dear the evening before   | overpaid, market signal on the evening before   | given away, market signal on the evening before   | overpaid per Rs 100 traded   |
|:---------|:----------|:-----------|:-------------|:--------------------------------------------|:------------------------------------------------|:--------------------------------------------------|:-----------------------------|
| True     | 1,045,024 | 3,069.60   | 7,122.83     | 1,685.38                                    | 1,821                                           | 5,664.93                                          | 0.29                         |

| metal   | traded   | overpaid   | given away   | overpaid, fund 1% dear the evening before   | overpaid, market signal on the evening before   | given away, market signal on the evening before   | overpaid per Rs 100 traded   |
|:--------|:---------|:-----------|:-------------|:--------------------------------------------|:------------------------------------------------|:--------------------------------------------------|:-----------------------------|
| gold    | 395,453  | 686.58     | 1,274.65     | 475.30                                      | 495.08                                          | 954.23                                            | 0.17                         |
| silver  | 649,571  | 2,383.03   | 5,848.18     | 1,210.08                                    | 1,325.93                                        | 4,710.70                                          | 0.37                         |

|                  | traded     | overpaid   | given away   | overpaid, fund 1% dear the evening before   | overpaid, market signal on the evening before   | given away, market signal on the evening before   | overpaid per Rs 100 traded   |
|:-----------------|:-----------|:-----------|:-------------|:--------------------------------------------|:------------------------------------------------|:--------------------------------------------------|:-----------------------------|
| (2024, 'gold')   | 24,004.62  | 37.00      | 10.13        | 20.77                                       | 1.03                                            | 0.08                                              | 0.15                         |
| (2024, 'silver') | 18,258.75  | 21.34      | 20.90        | 2.81                                        | 0.10                                            | 0.00                                              | 0.12                         |
| (2025, 'gold')   | 110,201.13 | 75.36      | 141.21       | 8.26                                        | 6.03                                            | 53.22                                             | 0.07                         |
| (2025, 'silver') | 146,752.02 | 913.87     | 625.83       | 592.27                                      | 575.07                                          | 409.25                                            | 0.62                         |
| (2026, 'gold')   | 261,246.77 | 574.22     | 1,123.31     | 446.27                                      | 488.02                                          | 900.93                                            | 0.22                         |
| (2026, 'silver') | 484,560.67 | 1,447.82   | 5,201.45     | 615.00                                      | 750.75                                          | 4,301.46                                          | 0.30                         |

Months with the largest sums:

| month   | traded     | overpaid   | given away   | overpaid, fund 1% dear the evening before   | overpaid, market signal on the evening before   | given away, market signal on the evening before   | overpaid per Rs 100 traded   |
|:--------|:-----------|:-----------|:-------------|:--------------------------------------------|:------------------------------------------------|:--------------------------------------------------|:-----------------------------|
| 2026-01 | 223,516.55 | 1,162.56   | 2,180.55     | 1,004.11                                    | 1,154.87                                        | 1,993.88                                          | 0.52                         |
| 2025-10 | 66,486.77  | 552.68     | 405.44       | 449.50                                      | 549.47                                          | 373.44                                            | 0.83                         |
| 2026-03 | 97,791.46  | 368.99     | 532.20       | 46.77                                       | 4.92                                            | 134.45                                            | 0.38                         |
| 2025-12 | 73,957.77  | 304.64     | 220.77       | 132.33                                      | 0.00                                            | 80.09                                             | 0.41                         |
| 2026-02 | 143,854.12 | 174.57     | 3,289.10     | 9.29                                        | 78.96                                           | 3,073.49                                          | 0.12                         |
| 2026-05 | 47,486.33  | 116.69     | 125.01       | 0.06                                        | 0.03                                            | 0.57                                              | 0.25                         |
| 2026-04 | 44,969.62  | 103.37     | 22.89        | 1.05                                        | 0.00                                            | 0.00                                              | 0.23                         |
| 2025-09 | 27,450.71  | 57.13      | 19.27        | 11.51                                       | 31.54                                           | 7.30                                              | 0.21                         |

**Was it real?** What the same money had lost against metal in India later (minus = gained):

| metal   | days   | trading days later   | money   | away from usual   | behind metal   | money with a later price   |
|:--------|:-------|:---------------------|:--------|:------------------|:---------------|:---------------------------|
| gold    | dear   | 5                    | 43,992  | 687               | 531            | 43,457                     |
| silver  | dear   | 5                    | 143,855 | 2,383             | 4,413          | 135,876                    |
| gold    | cheap  | 5                    | 66,173  | -1,275            | -522           | 62,907                     |
| silver  | cheap  | 5                    | 269,986 | -5,848            | -1,359         | 263,197                    |
| gold    | dear   | 20                   | 43,992  | 687               | 625            | 42,671                     |
| silver  | dear   | 20                   | 143,855 | 2,383             | 3,494          | 130,709                    |
| gold    | cheap  | 20                   | 66,173  | -1,275            | -686           | 61,779                     |
| silver  | cheap  | 20                   | 269,986 | -5,848            | -6,555         | 260,039                    |

Against the middle fund of the same metal on the same day, a measure that no old NAV can disturb, the sums are Rs 1,060 crore overpaid and Rs 1,451 crore given away. The rest was market-wide: all funds were dear or cheap together.

By fund:

| metal   | fund       | traded     | overpaid   | given away   | overpaid per Rs 100   | days   | usual distance from the middle fund, bps   | days 1% or more off   | mirae   |
|:--------|:-----------|:-----------|:-----------|:-------------|:----------------------|:-------|:-------------------------------------------|:----------------------|:--------|
| gold    | EGOLD      | 1,708.94   | 1.17       | 1.29         | 0.07                  | 701    | 21.21                                      | 0.02                  | False   |
| gold    | GOLD1      | 14,560.41  | 12.13      | 45.21        | 0.08                  | 703    | 12.01                                      | 0.01                  | False   |
| gold    | GOLDADD    | 4,456.60   | 3.74       | 7.86         | 0.08                  | 712    | 16.89                                      | 0.01                  | False   |
| gold    | SBIGOLD    | 34,942.90  | 33.44      | 92.64        | 0.10                  | 699    | 8.09                                       | 0.00                  | False   |
| gold    | GOLDETF    | 9,118.42   | 9.24       | 18.58        | 0.10                  | 708    | 16.58                                      | 0.02                  | True    |
| gold    | QGOLDHALF  | 954.24     | 1.00       | 1.34         | 0.10                  | 709    | 22.80                                      | 0.02                  | False   |
| gold    | HDFCGOLD   | 31,149.39  | 36.05      | 65.84        | 0.12                  | 708    | 18.79                                      | 0.02                  | False   |
| gold    | GOLDBEES   | 189,235.02 | 248.86     | 773.93       | 0.13                  | 709    | 8.51                                       | 0.01                  | False   |
| gold    | GOLDCASE   | 9,686.32   | 13.63      | 18.48        | 0.14                  | 626    | 12.06                                      | 0.00                  | False   |
| gold    | BSLGOLDETF | 3,271.77   | 4.85       | 6.15         | 0.15                  | 708    | 20.16                                      | 0.01                  | False   |
| gold    | GOLDIETF   | 38,710.85  | 65.70      | 124.86       | 0.17                  | 697    | 10.01                                      | 0.00                  | False   |
| gold    | GOLDAXIS   | 10,452.52  | 18.17      | 39.86        | 0.17                  | 707    | 21.51                                      | 0.02                  | False   |
| gold    | CHOICEGOLD | 135.29     | 0.30       | 0.60         | 0.22                  | 212    | 23.39                                      | 0.03                  | False   |
| gold    | BBNPPGOLD  | 252.83     | 0.57       | 0.82         | 0.22                  | 674    | 23.83                                      | 0.02                  | False   |
| gold    | MOGOLD     | 1,698.05   | 3.96       | 1.74         | 0.23                  | 278    | 19.59                                      | 0.02                  | False   |
| gold    | GOLDBETA   | 4,634.40   | 11.52      | 13.34        | 0.25                  | 708    | 30.37                                      | 0.03                  | False   |
| gold    | UNIONGOLD  | 171.80     | 0.47       | 0.35         | 0.27                  | 385    | 26.56                                      | 0.03                  | False   |
| gold    | IVZINGOLD  | 709.12     | 1.95       | 1.78         | 0.27                  | 707    | 32.59                                      | 0.03                  | False   |
| gold    | GROWWGOLD  | 2,269.54   | 6.34       | 9.69         | 0.28                  | 468    | 13.61                                      | 0.00                  | False   |
| gold    | AONEGOLD   | 307.78     | 1.11       | 0.58         | 0.36                  | 251    | 18.32                                      | 0.02                  | False   |
| gold    | LICMFGOLD  | 2,156.78   | 11.85      | 8.12         | 0.55                  | 707    | 51.03                                      | 0.11                  | False   |
| gold    | TATAGOLD   | 34,500.81  | 197.65     | 38.74        | 0.57                  | 655    | 32.81                                      | 0.05                  | False   |
| gold    | GOLD360    | 368.73     | 2.90       | 2.82         | 0.79                  | 371    | 28.76                                      | 0.04                  | False   |
| silver  | SILVER1    | 10,530.54  | 18.61      | 92.10        | 0.18                  | 703    | 18.84                                      | 0.02                  | False   |
| silver  | ESILVER    | 2,133.09   | 4.31       | 6.53         | 0.20                  | 692    | 31.29                                      | 0.03                  | False   |
| silver  | SILVERADD  | 6,185.70   | 12.68      | 49.17        | 0.20                  | 712    | 23.18                                      | 0.02                  | False   |
| silver  | SILVERIETF | 62,054.65  | 145.42     | 638.74       | 0.23                  | 697    | 13.62                                      | 0.01                  | False   |
| silver  | SILVERAG   | 4,240.84   | 13.09      | 29.47        | 0.31                  | 708    | 23.07                                      | 0.02                  | True    |
| silver  | SILVERBEES | 362,856.52 | 1,124.67   | 2,897.95     | 0.31                  | 709    | 12.76                                      | 0.01                  | False   |
| silver  | SBISILVER  | 20,953.51  | 64.97      | 194.26       | 0.31                  | 537    | 14.45                                      | 0.01                  | False   |
| silver  | SILVER     | 20,856.18  | 73.71      | 191.13       | 0.35                  | 708    | 16.11                                      | 0.01                  | False   |
| silver  | SILVERAXIS | 7,802.85   | 27.86      | 52.23        | 0.36                  | 707    | 32.94                                      | 0.08                  | False   |
| silver  | HDFCSILVER | 46,279.18  | 167.45     | 358.23       | 0.36                  | 708    | 39.15                                      | 0.11                  | False   |
| silver  | SILVERCASE | 12,491.15  | 49.52      | 91.97        | 0.40                  | 364    | 20.76                                      | 0.02                  | False   |
| silver  | MOSILVER   | 1,253.62   | 6.78       | 5.30         | 0.54                  | 267    | 28.11                                      | 0.04                  | False   |
| silver  | SILVERBETA | 10,764.37  | 66.42      | 90.12        | 0.62                  | 708    | 52.16                                      | 0.16                  | False   |
| silver  | TATSILV    | 75,647.61  | 540.98     | 1,108.42     | 0.72                  | 655    | 59.15                                      | 0.15                  | False   |
| silver  | SILVER360  | 716.67     | 8.15       | 5.48         | 1.14                  | 358    | 42.29                                      | 0.08                  | False   |
| silver  | GROWWSLVR  | 4,804.97   | 58.41      | 37.07        | 1.22                  | 327    | 25.23                                      | 0.04                  | False   |

Mirae's fund against a rival, on days after the rival closed 1% dear (difference of the premiums of the day's average prices, in Rs on Rs 1 lakh):

| metal   | rival      | Mirae    | days   | Mirae cheaper on   | rupees on 1 lakh   |
|:--------|:-----------|:---------|:-------|:-------------------|:-------------------|
| gold    | GOLDBEES   | GOLDETF  | 15     | 60%                | 337                |
| gold    | TATAGOLD   | GOLDETF  | 35     | 94%                | 1,380              |
| gold    | HDFCGOLD   | GOLDETF  | 19     | 84%                | 642                |
| gold    | GOLDIETF   | GOLDETF  | 11     | 64%                | 358                |
| gold    | SBIGOLD    | GOLDETF  | 10     | 90%                | 613                |
| gold    | LICMFGOLD  | GOLDETF  | 52     | 96%                | 1,207              |
| gold    | GOLDBETA   | GOLDETF  | 29     | 86%                | 975                |
| silver  | SILVERBEES | SILVERAG | 23     | 30%                | -214               |
| silver  | TATSILV    | SILVERAG | 43     | 81%                | 2,223              |
| silver  | SILVERIETF | SILVERAG | 15     | 33%                | -108               |
| silver  | HDFCSILVER | SILVERAG | 63     | 86%                | 883                |
| silver  | SBISILVER  | SILVERAG | 16     | 62%                | 286                |
| silver  | SILVERBETA | SILVERAG | 93     | 80%                | 845                |
| silver  | SILVER     | SILVERAG | 18     | 61%                | 455                |

**Buy another fund / switch** (rule of D-068: own fund 2% dearer than usual and above NAV, other fund at least 0.5% cheaper after costs, trades at least Rs 10 lakh a day; next close, 20 trading days, order of Rs 1 lakh, measured costs). Average per event, in Rs on Rs 1 lakh, 95% range over events. Before tax. Good for gold, not proven for silver:

| years        | metal   | who    | fund-days   | events   | better   | rupees on 1 lakh   | low   | high   | worst event   |
|:-------------|:--------|:-------|:------------|:---------|:---------|:-------------------|:------|:-------|:--------------|
| 2010 to 2023 | gold    | buyer  | 803         | 55       | 48       | 985                | 748   | 1,234  | -1,391        |
| 2010 to 2023 | gold    | holder | 803         | 55       | 42       | 645                | 403   | 892    | -1,768        |
| 2010 to 2023 | silver  | buyer  | 112         | 9        | 5        | 114                | -97   | 364    | -406          |
| 2010 to 2023 | silver  | holder | 112         | 9        | 1        | -315               | -539  | -60    | -962          |
| 2024 to 2026 | gold    | buyer  | 115         | 15       | 15       | 979                | 565   | 1,509  | 5             |
| 2024 to 2026 | gold    | holder | 115         | 15       | 11       | 612                | 208   | 1,147  | -240          |
| 2024 to 2026 | silver  | buyer  | 116         | 15       | 9        | 356                | -45   | 802    | -920          |
| 2024 to 2026 | silver  | holder | 116         | 15       | 6        | 67                 | -314  | 498    | -1,126        |

Rs 25 crore rule: SEBI circular of 23 May 2022 on passive funds, in force since 1 May 2023: orders placed directly with the fund house must exceed Rs 25 crore, market makers excepted. To be confirmed by Mirae's compliance.

## 4. Price chain (G4)

What each link did to Rs 100, one after the other from the world price to the exchange; the links add up to the ETF's return exactly. Any two dates: `esw value chain GOLDBEES 2026-01-29 2026-10-30`.

GOLDBEES:

| from       | to         | world %   | ETF %   | World price in dollars   | Rupee against the dollar   | Import duty   | Price in India against import cost   | NAV against metal in India   | ETF price against NAV   |
|:-----------|:-----------|:----------|:--------|:-------------------------|:---------------------------|:--------------|:-------------------------------------|:-----------------------------|:------------------------|
| 2026-01-29 | 2026-10-30 | -24.0     | -21.4   | -24.0                    | 3.1                        | 6.7           | -6.0                                 | -0.2                         | -0.9                    |
| 2023-12-29 | 2024-12-31 | 25.7      | 19.4    | 25.7                     | 3.2                        | -10.1         | 1.4                                  | -0.8                         | 0.1                     |
| 2024-12-31 | 2025-12-31 | 67.5      | 71.8    | 67.5                     | 8.9                        | 0.0           | -1.2                                 | -3.2                         | -0.2                    |
| 2025-12-31 | 2026-11-13 | -11.4     | 1.6     | -11.4                    | 3.7                        | 7.8           | 2.0                                  | -0.5                         | -0.0                    |
| 2025-10-01 | 2025-10-15 | 7.5       | 7.8     | 7.5                      | -0.0                       | 0.0           | 1.0                                  | -0.6                         | -0.1                    |
| 2025-10-15 | 2025-10-27 | -0.6      | -4.9    | -0.6                     | -1.0                       | 0.0           | -2.3                                 | -0.4                         | -0.6                    |
| 2026-01-29 | 2026-02-02 | -10.5     | -19.0   | -10.5                    | 0.2                        | 0.0           | -7.1                                 | 2.0                          | -3.6                    |
| 2026-05-12 | 2026-05-15 | -0.9      | 3.9     | -0.9                     | 1.3                        | 8.5           | -4.7                                 | 0.0                          | -0.4                    |

SILVERBEES:

| from       | to         | world %   | ETF %   | World price in dollars   | Rupee against the dollar   | Import duty   | Price in India against import cost   | NAV against metal in India   | ETF price against NAV   |
|:-----------|:-----------|:----------|:--------|:-------------------------|:---------------------------|:--------------|:-------------------------------------|:-----------------------------|:------------------------|
| 2026-01-29 | 2026-10-30 | -53.9     | -50.7   | -53.9                    | 1.9                        | 4.1           | -4.1                                 | 0.3                          | 1.0                     |
| 2023-12-29 | 2024-12-31 | 20.6      | 16.0    | 20.6                     | 3.1                        | -9.7          | 2.7                                  | -0.3                         | -0.4                    |
| 2024-12-31 | 2025-12-31 | 165.8     | 157.3   | 165.8                    | 14.1                       | 0.0           | -11.5                                | -7.9                         | -3.2                    |
| 2025-12-31 | 2026-11-13 | -35.4     | -21.7   | -35.4                    | 2.7                        | 5.7           | 4.3                                  | 0.0                          | 1.0                     |
| 2025-10-01 | 2025-10-15 | 8.8       | 20.5    | 8.8                      | -0.0                       | 0.0           | 12.5                                 | -0.8                         | 0.1                     |
| 2025-10-15 | 2025-10-27 | -3.8      | -17.6   | -3.8                     | -1.0                       | 0.0           | -11.3                                | -0.2                         | -1.3                    |
| 2026-01-29 | 2026-02-02 | -30.8     | -37.5   | -30.8                    | 0.2                        | 0.0           | -7.1                                 | 3.9                          | -3.7                    |
| 2026-05-12 | 2026-05-15 | -0.7      | -0.9    | -0.7                     | 1.3                        | 8.5           | -8.4                                 | 0.4                          | -2.1                    |

GOLDETF (Mirae):

| from       | to         | world %   | ETF %   | World price in dollars   | Rupee against the dollar   | Import duty   | Price in India against import cost   | NAV against metal in India   | ETF price against NAV   |
|:-----------|:-----------|:----------|:--------|:-------------------------|:---------------------------|:--------------|:-------------------------------------|:-----------------------------|:------------------------|
| 2026-01-29 | 2026-10-30 | -24.0     | -20.9   | -24.0                    | 3.1                        | 6.7           | -6.0                                 | 0.2                          | -0.9                    |
| 2023-12-29 | 2024-12-31 | 25.7      | 18.4    | 25.7                     | 3.2                        | -10.1         | 1.4                                  | -0.6                         | -1.2                    |
| 2024-12-31 | 2025-12-31 | 67.5      | 72.9    | 67.5                     | 8.9                        | 0.0           | -1.2                                 | -3.2                         | 0.9                     |
| 2025-12-31 | 2026-11-13 | -11.4     | 1.5     | -11.4                    | 3.7                        | 7.8           | 2.0                                  | -0.1                         | -0.5                    |
| 2025-10-01 | 2025-10-15 | 7.5       | 7.1     | 7.5                      | -0.0                       | 0.0           | 1.0                                  | -0.6                         | -0.7                    |
| 2025-10-15 | 2025-10-27 | -0.6      | -4.2    | -0.6                     | -1.0                       | 0.0           | -2.3                                 | -0.3                         | 0.0                     |
| 2026-01-29 | 2026-02-02 | -10.5     | -18.1   | -10.5                    | 0.2                        | 0.0           | -7.1                                 | 2.1                          | -2.8                    |
| 2026-05-12 | 2026-05-15 | -0.9      | 4.1     | -0.9                     | 1.3                        | 8.5           | -4.7                                 | -0.0                         | -0.1                    |

SILVERAG (Mirae):

| from       | to         | world %   | ETF %   | World price in dollars   | Rupee against the dollar   | Import duty   | Price in India against import cost   | NAV against metal in India   | ETF price against NAV   |
|:-----------|:-----------|:----------|:--------|:-------------------------|:---------------------------|:--------------|:-------------------------------------|:-----------------------------|:------------------------|
| 2026-01-29 | 2026-10-30 | -53.9     | -51.2   | -53.9                    | 1.9                        | 4.1           | -4.1                                 | 0.5                          | 0.4                     |
| 2023-12-29 | 2024-12-31 | 20.6      | 16.0    | 20.6                     | 3.1                        | -9.7          | 2.7                                  | -0.1                         | -0.5                    |
| 2024-12-31 | 2025-12-31 | 165.8     | 156.2   | 165.8                    | 14.1                       | 0.0           | -11.5                                | -7.5                         | -4.7                    |
| 2025-12-31 | 2026-11-13 | -35.4     | -20.9   | -35.4                    | 2.7                        | 5.7           | 4.3                                  | 0.3                          | 1.5                     |
| 2025-10-01 | 2025-10-15 | 8.8       | 20.6    | 8.8                      | -0.0                       | 0.0           | 12.5                                 | -0.9                         | 0.3                     |
| 2025-10-15 | 2025-10-27 | -3.8      | -17.5   | -3.8                     | -1.0                       | 0.0           | -11.3                                | -0.2                         | -1.2                    |
| 2026-01-29 | 2026-02-02 | -30.8     | -39.2   | -30.8                    | 0.2                        | 0.0           | -7.1                                 | 3.9                          | -5.4                    |
| 2026-05-12 | 2026-05-15 | -0.7      | -0.5    | -0.7                     | 1.3                        | 8.5           | -8.4                                 | 0.4                          | -1.7                    |

## 5. What did not work

- **Dear ETF against the future** (H-TRADE and variants, F48, F57): no result that holds without two wild months. The night price of the future against the afternoon price of the ETF swamps the gap.
- **Gold through futures, daily signal** (F55, F56): +0.9% a year (-0.1 to 2.1), not proven; always holding the future lost.
- **Moving between funds all the time** (F62): +3.0% a year in gold (-2.9 to 11.8), a few weeks decide.
- **Waiting to buy** (F59): the premium fell, but gold rose more.

## 6. Limits

- Six breaks since 2024 are few. Two storms carry most of the money: January and February 2026 and October 2025.
- Closing prices and daily averages only. Nobody can trade the average price exactly, and large orders move small funds.
- Sources: NSE daily files, AMFI NAVs, MCX spot prices, dollar gold and silver, duty notifications.

Model estimate for internal research. Not investment advice.
