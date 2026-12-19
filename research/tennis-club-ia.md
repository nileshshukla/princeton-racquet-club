# Research: how strong racquet club websites are structured

Sites reviewed (December 2026): princetonracquetclub.com (baseline), sportimeny.com, queensclub.co.uk,
hurlinghamclub.org.uk, kooyong.com.au, bayclubs.com, chelseapiers.com. Small northeast independents
with good sites were hard to find; most use dated templates, which is itself the opportunity.

## The current PRC site

- WordPress, Tonic blog theme (bavotasan.com), PHP 7.4 (out of security support since Nov 2022).
- Real navigation lives in a sidebar "Pages" widget. The top menu holds a single stray "New item" link.
- Homepage is a slider, four tiles, then a 135 page blog feed.
- No regular hours, address, phone or email on the homepage. Rates and membership are buried inside
  the Indoor Complex and Tennis Network pages.
- Two different CourtReserve portal URLs are used for "Register".
- 22 pages, 1,350 posts, 2,570 media files. Content is classic editor HTML (no blocks).

## What the good sites do

| Site | Pattern worth taking |
| --- | --- |
| Sportime | "Explore" menu by sport; persistent "Join" button; season promo banner |
| Queen's Club | Utility bar (phone, contact, login) above the logo; uniform news cards |
| Hurlingham | Photo tile grid as the main entry point; department phone directory in footer |
| Kooyong | Opening hours inside the Club menu; weather widget; tabbed enquiry forms |
| Bay Club | The same two CTAs repeated at every scroll depth |
| Chelsea Piers | Program cards with filter tabs; each card carries its own register link |

## Recommended information architecture

- Tennis: Tennis Network and lessons, Junior Programs, Adult Programs, Summer Camp, Leagues and Tournaments
- Pickleball
- Badminton
- Facilities: Indoor Complex, Outdoor Complex (Har-Tru), Pro Shop
- Membership and Rates (new page, assembled from rates scattered across existing pages)
- News (the blog, moved off the homepage)
- About: About PRC, Visit and Contact (new page: hours, phone, email, map)
- Header utility: phone and hours; primary button "Book a court" (CourtReserve), secondary "Register".

URLs keep the live WordPress permalinks so nothing breaks on migration.

## Homepage order that recurs on the best sites

1. Alert bar (holiday hours, closures, registration open)
2. Header with one filled CTA
3. Hero: one photo, short headline, Book and Register
4. Quick actions: Book, Register, Call, Directions
5. Programs by audience or sport
6. Facility showcase with a spec strip (6 indoor, 6 clay, 4 hard)
7. Current session banner with dates
8. News cards (3 to 6, not the whole feed)
9. Social proof: USTA Outstanding Facility Award, league champions
10. Visit block: hours, map, phone, email
11. Footer directory

## Patterns

- Session schedules: a "current session" card with dates and a register link; season tabs
  (Fall, Winter, Spring, Summer) per audience.
- Program cards: photo, title, one line, age or level chip, Learn more.
- Facilities: photo tiles plus a spec strip with surface labels.
- News: uniform cards (image, date, title, excerpt) and category filters.
- Booking: one canonical CourtReserve URL, clearly labelled buttons, opens in a new tab, repeated
  down the page. Mobile gets a sticky Book / Call bar.

## Visual trends

Editorial serif or condensed display type with a clean sans body; restrained palettes (green, navy,
cream) with one accent (clay, ball yellow); full-bleed photography with minimal overlay; consistent
image ratios; one filled CTA plus outline secondaries; generous whitespace; compact sticky header;
alternating light and tinted section bands; mobile-first tap targets.
