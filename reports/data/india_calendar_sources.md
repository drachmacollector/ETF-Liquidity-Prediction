# Indian festival, wedding and Budget dates: sources (P15 T15.4)

Tables: `reference/calendar_events_in.csv`, `reference/wedding_season_in.csv`. Checked 22 December 2026. This closes OQ-38 as far as public sources allow.

## Gold-buying days, 2007 to 2027

**First check.** Every date is a press report, exchange notice or published almanac list. **Second check.** The lunar day was computed from the positions of the sun and moon (astronomy library `ephem`, sunrise and sunset at Ujjain): Akshaya Tritiya is the third day of the bright half of Vaisakha in the forenoon, Dhanteras the thirteenth day of the dark half before Diwali in the evening. All 42 stored dates satisfy the rule. **Third check (to 2023).** Gold ETF trading peaks on the stored date in most years, for example 25 to 29 times normal on Akshaya Tritiya 2011 to 2013.

The website Drik Panchang shows a "prove you are human" page to scripts, so it was not opened; its lists for 2016 to 2025 (Akshaya Tritiya) and 2007 to 2013 and 2016 (Dhanteras) were read in search results only.

| Year | Disagreement | Stored | Why |
|---|---|---|---|
| Akshaya Tritiya 2007 | 19 or 20 April | 19 April | Lunar day began on the 19th; ETF trading was higher that day (9.6 against 6.1 times normal). No press report naming the day was found: weakest date in the table |
| 2008 | Two days, 7 and 8 May | 7 May | World Gold Council reports both; trading peaked on the 7th |
| 2013 | 12 or 13 May | 13 May | Both exchanges held their gold session on the 13th |
| 2017 | 28 or 29 April | 28 April | NSE circular 26/2017 |
| 2021, 2023, 2026 | The day after also qualifies | first day | Press and almanac lists |
| 2027 | One site gives 28 April | 9 May | 28 April fits no lunar rule; three other sources give 9 May |
| Dhanteras 2015 | 8 or 9 November | 9 November | Almanac list; trading peaked on the 9th |
| 2016 | 27 or 28 October | 28 October | Two lists; trading peaked on the 28th |
| 2022 | 22 and 23 October | 22 October | Both days were used; a weekend |

Several dates fall on days without trading (Sundays, a market holiday in 2022). The features count calendar days, so this does not matter.

## Wedding season

Three yearly periods when North Indian almanacs allow weddings:

1. **Winter:** after Makar Sankranti (about 15 January) until the sun enters Pisces (about 14 March).
2. **Summer:** after the sun enters Aries (about 14 April) until Devshayani Ekadashi (late June to late July).
3. **Autumn:** from Devuthani Ekadashi (November) until the sun enters Sagittarius (about 15 December).

The gaps are Kharmas (sun in Sagittarius or Pisces) and Chaturmas (the four monsoon months). Leap lunar months, eight of them from 2007 to 2027, are also taken out. The computed dates match published ones where we found them: end of Chaturmas on 2 November 2025 and 20 November 2026, its start on 25 July 2026, leap month 17 May to 15 June 2026.

Sources for the rule: [Vedic Feed](https://vedicfeed.com/shubh-marriage-dates/) (Chaturmas, Kharmas), [Lokmat Times](https://www.lokmattimes.com/lifestyle/vivah-muhurat-2025-26-limited-wedding-dates-between-november-july-see-full-list-a510) (Chaturmas 2025), [Free Press Journal](https://www.freepressjournal.in/lifestyle/adhik-maas-2026-know-dates-rituals-spiritual-significance-behind-this-additional-month-in-hindu-calendar) (leap month 2026), [World Gold Council](https://www.gold.org/goldhub/gold-focus/2020/01/gold-demand-tailed-second-half-december-start-inauspicious-period) (gold buying slows from mid-December to mid-January).

**How rough it is.** This says when weddings are allowed, not how many take place. Single auspicious days inside a period are not listed, periods when Venus or Jupiter is too close to the sun are not removed, and customs differ by region (South India follows other rules) and religion. Limits can be off by a day. Weddings are also bunched: November to mid-December and mid-January to February are usually the busiest. The table is a flag, not a measure of demand.

## Union Budget

All 24 stored dates (2007 to 2026) are correct. They were read in the Budget speeches on indiabudget.gov.in, except 2008 and 2010 (Lok Sabha debate records, seen in search results) and 17 February 2014 (press report).

When was each date known?

- **Customary day** (last working day of February to 2016, 1 February from 2018): 1 January of the year.
- **Announcement found:** 6 July 2009 (15 June 2009), 16 March 2012 (in print on 22 February 2012; it was known earlier), 23 July 2024 (6 July 2024).
- **Announcement not found:** 16 February 2009, 17 February 2014, 10 July 2014, 1 February 2017 (first year of the new day), 5 July 2019, 1 February 2026 (a Sunday). Stamped 14 days before the speech. This is an assumption on the late side: Parliament is normally summoned earlier.

The 2027 Budget is not in the table: its date had not been announced.
