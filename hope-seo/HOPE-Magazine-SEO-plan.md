# HOPE Magazine SEO plan

Dec 21, 2026 · Evan

> **Decision, Dec 22, 2026:** only the newsletter signup form gets fixed on Squarespace. Every other on-page and technical fix in this plan moves into the Astro rebuild. The live, editable copy of this plan is the Claude Doc "HOPE Magazine SEO plan".


## Summary

myhopemag.com has a 20-year brand, DR 18 and about 734 linking sites, but it publishes thin, unstructured pages and wastes the authority it already has. The fastest wins are fixing what leaks (a broken newsletter form, a lost old domain, missing metadata), then turning HOPE’s own content (HOPE Chat Live, ICONIC: Her Story and the print issues) into pages that rank and earn links.

The five priorities, in order:

1. **Stop the leaks (week 1).** The newsletter form shows “This newsletter signup form needs a storage option” on every page checked, so the 19,000-subscriber list is likely not growing from the site. The old domain hopeforwomenmag.com now hosts a casino affiliate site, so every backlink to it is lost and now points at gambling content.
2. **Fix on-page basics (weeks 1–4).** Most article and podcast pages have no meta description, no schema, H3s in place of H2s and dates without a year.
3. **Build the Women of HOPE profile hub (month 1–3).** One page per accomplished woman featured on HOPE Chat Live, ICONIC and in the magazine, each one a reason for her to link back.
4. **Turn every episode into a full post (ongoing).** Nine Season 4 transcripts already exist in the repo, so nine long posts can ship without new recording.
5. **Gate one resource per season (month 2–4).** A Season 4 guide, “The Art of Living Well”, built from the nine episodes, to grow the email list.

The Astro rebuild should happen after steps 1–2 are live on Squarespace, so you can measure the rebuild against a clean baseline, and it must keep every existing /read/ URL.

## Where the site stands today

The site runs on Squarespace, with the store on Shopify (shop.myhopemag.com) and email on Mailchimp. I read the home page, /podcast, three backlinked /read/ articles, two new articles, robots.txt and the sitemap on Dec 21, 2026. PageSpeed would not run from here, so Core Web Vitals still need a manual test.

| Area | What I found | Impact | Fix |
| --- | --- | --- | --- |
| Newsletter form | Every page checked shows “This newsletter signup form needs a storage option” | High: no email growth from organic visits | Connect the form block to Mailchimp storage today |
| Old domain | hopeforwomenmag.com is now “Mastercard Casinos”, an affiliate gambling site, with no redirect to myhopemag.com | High: links from katecrocco.com, ghostgirlwriting.com, proaktivdirekt.com and others are lost | See Backlinks section |
| Schema | No JSON-LD on any page checked | Medium: no article, person or podcast rich results | Article, Person, PodcastEpisode, VideoObject |
| Meta descriptions | Empty on /podcast, on Season 4 recaps and on older articles such as the Mandy Price piece | Medium: Google writes its own snippets | Write one per page, 140–160 characters |
| Headings | /podcast has two H1s; articles use H3 subheads with no H2 | Low–medium | One H1, H2 for sections |
| Dates | Articles show “Dec 8” or “Mar 25” with no year | Medium: freshness and trust | Show full date, add datePublished |
| Thin pages | The CeCe Winans feature is about 150 words, a print teaser | Medium | Expand to 800+ words or merge into her profile page |
| Slugs | Random slugs (/read/ezjnxxzrjnfw8c7czt1zw99sc3bb83, /read/5lb9qjew18oh9f7ced99ilhizvwvu9), “nbsp” and “-amp-” artifacts | Low–medium | Rename new posts; 301 the bad ones |
| Duplicate hubs | /read, /read-all and /read-hope all list articles | Low: split link equity | Keep /read, 301 the others |
| Podcast | Episodes are Spotify embeds with no titles and no own URLs; the Shawn Cunningham card links to the Bianca B. King recap | High for the podcast plan | One URL per episode (section below) |
| Recap posts | The Hyacinth Tucker recap has no embed, no transcript, no link to her business and no links to other episodes | Medium | Episode post template |
| Social links | Header and footer point to different Facebook, Instagram and Pinterest accounts | Low: confuses sameAs signals | Pick one set, use it in Organization schema |
| og:image | Served over http:// | Low | Switch to https:// |
| Sitemap | 614 URLs: 560 articles, 53 other pages and /read; drafts, duplicates and form pages are listed (see Full page inventory) | Medium: wasted crawl, duplicate homepages | Leave drafts, forms and duplicates out of the Astro sitemap |

What is working: the home title “HOPE Magazine | Lifestyle, Culture & Wellness for Black Women 45+” names the audience clearly, canonicals are set, robots.txt is Squarespace’s default and blocks nothing important, and the backlinked pieces from 2024 (Mandy Price, Pat McGrath, Women Wednesday with Melissa Connelly) still load at their original URLs.

## Full page inventory

I read the whole sitemap on Dec 22, 2026: 614 URLs, of which 560 are /read/ articles, one is the /read index and 53 are other pages. About a third of those 53 should not be in search at all.

| Group | Pages | What the Astro build should do |
| --- | --- | --- |
| Keep and strengthen (category hubs) | /style-beauty, /home-living, /health-wellness, /food-drink, /relationships-travel, /career-money, /culture-books | Become pillar pages with a written introduction |
| Keep and strengthen (programs) | /podcast, /about-hope, /hope-membership, /hope-cruise-2027, /why-partner-with-hope-magazine, /work-with-hope, /hope-writer-circle, /writer-guidelines, /how-to-submit-your-story, /woman-wednesday-feature-opportunity, /hope-print-package, /single-issue, /get-involved, /virtual-masterclass, /hope-insider | Keep the URLs; add titles, descriptions and schema |
| Duplicate homepages and drafts | /homepage-redesign-staging (full homepage copy, sitemap priority 1.0), /home, /home-1, /home-v1, /home-v1-1, /home-v1-2, /new-page | Drop; 301 to / |
| Duplicate pairs | /podcast-1-1 and /podcast; /hope-membership-page and /hope-membership; /style-and-beauty and /style-beauty; /get-involved-with-hope and /get-involved; /work-with-us and /work-with-hope; /read-hope and /read | Keep one of each; 301 the other |
| Forms and utility pages | /shipping-address, /shipping-address-form, /shipping-address-form-3, /free-access-form, /free-membership-access, /complimentary-invite, /hope-insider-survey, /giveaway, /ad-sense | noindex, and leave out of the sitemap |
| Past events | /hope-fest-2026 | Keep as an archive page that links to the next event |
| Old press collection | /old-press-1 (titled “Blog 2”) and 7 items, two with random slugs; it includes the Monique Rodriguez (Mielle Organics) Spring cover story | Move the items into /read/ or a /press page, then 301 |

The 560 articles are the asset to protect: every /read/ slug keeps its URL in the rebuild. The old backlinked pieces (Mandy Price, Pat McGrath, Melissa Connelly) still load at their original URLs.

## Backlinks and redirect reclaim

The backlink profile is strong for a site this size, and the biggest single risk is the old domain. Ahrefs shows DR 18, about 5.2K backlinks (92% dofollow) and 734 linking websites (47% dofollow).

### The old domain is gone

Ahrefs still reports hopeforwomenmag.com URLs as 301s to myhopemag.com, but that crawl is stale. On Dec 21, 2026 the domain served a casino affiliate site, with no HOPE content and no link to myhopemag.com. Pages that link there, such as katecrocco.com/kates-features, ghostgirlwriting.com/as-seen-in and proaktivdirekt.com, now send readers and authority to gambling content under HOPE’s old name.

1. Ask Angelia whether HOPE still owns hopeforwomenmag.com. If it expired, a WHOIS lookup shows who holds it now and whether it can be bought back.
2. If it can be recovered, point it at myhopemag.com with page-level 301s (each old /hope-for-women-magazine/YYYY/M/D/slug to the matching /read/ slug, and the homepage to the homepage).
3. If it can’t, export every referring page that targets hopeforwomenmag.com from Ahrefs and ask each site owner to update the link to myhopemag.com. This is the easiest outreach HOPE will ever do: the request protects their own readers from a casino site.

### Keep the high-value links pointing at live pages

| Linking page | DR | Target on myhopemag.com | Status Dec 21 |
| --- | --- | --- | --- |
| Wikipedia: Mandy Price | 97 | /read/mandy-price-an-advocate-for-diversity-equity-and-inclusion | Live, no meta description, \~300 words |
| BBB business profile | 93 | /home | Live, duplicate of / |
| Issuu: hopeforwomen stacks | 93 | / | Live |
| ApartmentGuide | 79 | / (via http) | Live |
| Clearstem press page | 60 | /read/show-yourself-some-love-with-these-products | Not checked |
| OneGoal: In the News | 56 | /read/women-wednesday-melissa-connelly | Live |
| herway.net | 46 | /read/embracing-aging-with-confidence-… | Not checked |
| Sugared Beauty Bar | 3 | /read/pat-mcgrath-the-mother-of-makeup | Live |

For each linked article: add the missing meta description, a dated byline, an author box and links to two or three related pieces, so the authority these links pass flows on into the rest of the site. Ask BBB to change its link from /home to the root, and redirect /home to /.

### Unlinked mentions and easy wins

- **Issuu.** issuu.com/hopeforwomen hosts the 2021 and 2022 issues. Each issue description should link to its matching archive page on myhopemag.com (see the lead magnet section).
- **Press and podcast pages.** Every HOPE Chat Live guest who keeps an “As Seen In” or press page is a natural link. The profile section below covers how to ask.
- **Magazine contributors and featured women.** The 7 therapists in “Real Healing for Real Women” (Summer 2025) list practices such as Better Days Center in Centerville, OH, and many have “featured in” pages.
- **Monitoring.** Turn on Ahrefs Alerts (or the free Google Alerts) for “HOPE Magazine” and “HOPE Chat Live” so new mentions without links get a same-week request.

## Technical SEO and the Astro rebuild

An Astro rebuild is worth it for speed, schema control and templated pages, as long as no URL that earns traffic or links changes. Do the Squarespace fixes first, so the rebuild is measured against a clean baseline.

### Fix now on Squarespace

Decision, Dec 22, 2026: only the newsletter form is fixed on Squarespace. Everything else in this list moves into the Astro build.

- Connect the newsletter form to Mailchimp storage, then test a signup end to end.
- Verify the domain in Google Search Console and Bing Webmaster Tools, submit the sitemap and export the Coverage and Pages reports as the baseline.
- Write meta descriptions for /podcast, every category page and the 20 most-visited articles.
- Add Organization schema through Code Injection (name, logo, founding year 2005, founder Angelia Stone, one set of sameAs social links).
- 301 /home to /, and /read-all and /read-hope to /read.
- Rename the random and “nbsp” slugs and 301 the old ones.

### What the Astro build must keep

1. **Every live /read/ slug, unchanged.** Crawl the current site (Screaming Frog, or the sitemap plus the Ahrefs “Best by links” export) before launch and test that every URL returns 200 on staging.
2. **Category URLs** (/style-beauty, /home-living, /health-wellness, /food-drink, /relationships-travel, /career-money, /culture-books) and program URLs (/podcast, /hope-cruise-2027, /hope-membership, /why-partner-with-hope-magazine, /about-hope, /get-involved).
3. **A redirect map** in Cloudflare (Workers or Bulk Redirects) for anything that must move, including Squarespace system paths that have links: /read?tag=…, /read?author=… and /s/ file URLs.
4. **Images.** Squarespace CDN images disappear when the plan ends. Download them, keep the file names and write alt text on import.
5. **The store and checkout** on shop.myhopemag.com stay on Shopify; link to them, don’t rebuild them.
6. **Mailchimp forms** wired to the same audience, with a tag per signup source (footer, episode post, lead magnet).

### What the Astro build should add

| Template | Schema | Must include |
| --- | --- | --- |
| Article (/read/slug) | Article, BreadcrumbList | Full date with year, author box with Person schema, 2–3 related links, one H1 |
| Episode (/podcast/season-4/slug) | PodcastEpisode, VideoObject | YouTube embed, Spotify embed, chapters, transcript, guest card linking to her profile |
| Profile (/women/slug) | Person, ProfilePage | Bio, every HOPE appearance, her own site and socials as sameAs |
| Season hub (/podcast/season-4) | PodcastSeries | All episodes, the season guide signup |
| Issue (/issues/summer-2025) | PublicationIssue | Cover, table of contents, links to each web feature, Issuu or Shopify link |
| ICONIC episode (/iconic/slug) | VideoObject | Embed, chapters, transcript, link to profile |

Also build: one XML sitemap per type, a robots.txt that keeps search and tag pages out, an RSS feed for /read, image sizes served through Astro’s image pipeline, and a Core Web Vitals check (LCP under 2.5 s on mobile) before and after launch.

## Audience, keyword themes and topic clusters

HOPE should own searches by and about Black women 45+ in their “becoming season”, because almost no publisher targets that intersection directly. The media kit defines the reader as Black women 45–65+, entrepreneurs, executives and creatives, and lists 19,000+ email subscribers and 300,000+ combined reach.

The keyword ideas below come from HOPE’s own pillars and episode topics. I had no keyword tool here, so check each one for volume and difficulty in Ahrefs or Semrush before writing; aim first at phrases with low difficulty, since DR 18 won’t win head terms.

| Cluster (pillar page) | Example searches to test | HOPE content that already feeds it |
| --- | --- | --- |
| Midlife and menopause wellness for Black women | menopause symptoms Black women, perimenopause after 45, high-functioning fatigue | S4E7 Dr. Kudzai Dombo (The Art of Simplicity), S4E4 Michelle McCoy (Restoring Your Energy), “Black women, let’s talk about menopause” |
| Healing and therapy | Black women therapists, EMDR for trauma, brainspotting, therapy and faith | S4E1 Dr. Linjo (The Art of Healing), Summer 2025 “Real Healing for Real Women” (7 therapists) |
| Reinvention and second careers after 45 | starting a business after 50, career change at 45, women veterans in business | S4E9 Hyacinth Tucker (The Art of Reinvention), S4E3 Shawn Cunningham (Mentorship) |
| Leadership and confidence | executive presence for Black women, imposter syndrome, personal brand after 40 | S4E6 Felicia Davis (Owning Your Brilliance), S4E8 BG (Ret.) Twanda Young (Giving), Summer 2025 “4 Brilliant Women Reimagining Leadership” |
| Money and wealth-building | business finances for women, profit-first, legacy planning | Nicole Gillyard (The Profit-ista), “Be bold with your money”, “Legacy is more than money” |
| Joy, friendship and gathering | adult friendships after 40, hosting at home, celebrating milestones | S4E2 Bianca B. King (Celebration), S4E5 Erica McLain (Gathering), Dr. Sarita Lyons (Friendship, planned for Season 4 but not yet recorded) |
| Style and beauty at 45+ | makeup for mature skin, winter makeup over 50, personal style at any age | Winter makeup posts, Sassy Jones, Pat McGrath piece |
| Iconic Black women | Viola Davis story, CeCe Winans biography, Tina Knowles, Marla Gibbs, B. Smith | ICONIC: Her Story E01–E07 plus the queue of 36 planned episodes |

**How each cluster is built.** One pillar page (1,500–2,500 words, a guide that answers the main question) links to every related article, episode post and profile, and each of those links back to the pillar. The current category pages (/health-wellness, /career-money) can become these pillars once they have written introductions.

**Search intent to match.** Episode posts answer “how” and “what” questions in the guest’s words (for example, “What is high-functioning fatigue?”). Profiles answer “who is” searches for the guest’s name. ICONIC posts compete for biography searches, where HOPE’s angle (what her story means for women 45+) is the reason to rank over Wikipedia.

## HOPE Chat Live episodes into full blog posts

Every HOPE Chat Live episode should get its own page of 1,500–2,500 words, and Season 4 can ship nine of them now. Corrected transcripts, chapters and guest bios for S4E1–S4E9 already sit in the open-shi repo (branch claude/funny-ritchie-5v203y, spotify/S4Ex), so no new transcription is needed.

### Season 4 content inventory

| Episode | Guest | Theme | Host | Length | Target topic to test |
| --- | --- | --- | --- | --- | --- |
| S4E1 | Dr. Linjo, physician and trauma-informed health coach | The Art of Healing | Cheryl Pullins | 51:47 | fawn response in women, being dismissed by doctors |
| S4E2 | Bianca B. King, founder of Pretty Damn Ambitious | The Art of Celebration | Cheryl Pullins | 37:48 | how to celebrate your wins, joy menu |
| S4E3 | Shawn Cunningham | The Art of Mentorship | Andrea Harrison | 65:19 | finding a mentor after 40 |
| S4E4 | Michelle McCoy, founder of Treasured Wellness | The Art of Restoring Your Energy | Cheryl Pullins | 36:55 | high-functioning fatigue |
| S4E5 | Erica McLain | The Art of Gathering | Andrea Harrison | 52:47 | hosting for overstimulated guests |
| S4E6 | Felicia Davis, founder of the House of Vocal Empowerment | The Art of Owning Your Brilliance | Cheryl Pullins | 29:48 | confidence speaking up at work |
| S4E7 | Dr. Kudzai Dombo, OBGYN and menopause specialist | The Art of Simplicity | Andrea Harrison | 61:38 | menopause and hormones in Black women |
| S4E8 | BG (Ret.) Twanda Young, founder of LT3 Leadership Solutions | The Art of Giving | Andrea Harrison | 62:42 | leadership lessons from a woman general |
| S4E9 | Hyacinth Tucker, founder of The Laundry Basket | The Art of Reinvention | Cheryl Pullins | 34:43 | starting a business after the military |

Seasons 1–3 can follow from the folders in Drive (07 — HOPE Chat Live & Podcasts > Previous Podcast Seasons). Season 3 guests include Monique Farmer, Dr. Nicole Hawkins, Danielle Mills Walden, Ruby Wesley, Dr. Lynne Maureen Hurdle, Dr. Lorneka Joseph, April Hernandez, Demi Austin-Thomas and Lynn Dowdell. Those recordings need transcripts first.

### The episode post template

1. **URL:** /podcast/season-4/the-art-of-healing-dr-linjo (keep the current recap articles live and point them at the new page, or 301 them once the new page is up).
2. **Title tag (under 60 characters):** the searchable question first, for example “High-Functioning Fatigue: Michelle McCoy on HOPE Chat Live”.
3. **Opening (100 words):** who she is, the one problem the episode solves, who it is for.
4. **Watch and listen:** the YouTube embed and the Spotify embed, with chapter links.
5. **Body (1,200–1,800 words):** 4–6 H2 sections that follow the chapters, each built around a direct quote from the transcript. The S4E1 chapters already read like H2s: “Fight, flight, freeze… or fawn?”, “We have nothing more to prove”.
6. **Key takeaways:** 5 bullets, written to win featured snippets.
7. **About the guest:** 2–3 sentences, a link to her own site (Treasured Wellness, LT3 Leadership Solutions, the House of Vocal Empowerment) and a link to her HOPE profile page.
8. **Full transcript:** collapsed under a toggle, so the page stays readable and the text is still indexed.
9. **Related:** the pillar page for its cluster, two other episodes and one magazine feature.
10. **Signup:** the Season 4 guide (see the lead magnet section).

### Workflow per episode (about 2 hours with AI help)

Transcript → outline from the chapters → draft → a human edit in HOPE’s voice (“warm but not overly soft, direct but not harsh”, from the media kit) → fact-check names and links → publish the same week the episode airs → the Weekly Dose of HOPE newsletter, the guest and the YouTube description all link to it. Check spellings the transcripts flag as guesses, such as NextFold and laundrybasketdelivery.com for S4E9, before publishing.

### ICONIC: Her Story gets the same treatment

Transcripts for E01–E05 (CeCe Winans, Viola Davis, Marla Gibbs, B. Smith, Tina Knowles) are on the repo’s main branch, and the Drive folder lists 36 planned episodes, from Debbie Allen and Phylicia Rashad to Mellody Hobson and Whoopi Goldberg. Each episode becomes /iconic/viola-davis-the-power-of-being-seen with the video, chapters, transcript and a link to the woman’s profile page. These are HOPE’s best bet for high-volume searches, because the names already have demand.

## Women of HOPE: profile pages and backlink outreach

A “Women of HOPE” directory turns every guest and featured woman into a page she wants to share, and each one is a natural backlink request. Accomplished guests keep “As Seen In” and press pages; a dedicated HOPE profile is something they can link to proudly, and many of their sites carry real authority.

### Who gets a profile (first 60)

| Group | Count | Names (examples) |
| --- | --- | --- |
| HOPE Chat Live Season 4 guests | 9 | Dr. Linjo, Bianca B. King, Shawn Cunningham, Michelle McCoy, Erica McLain, Felicia Davis, Dr. Kudzai Dombo, BG (Ret.) Twanda Young, Hyacinth Tucker |
| HOPE Chat Live Seasons 1–3 guests | 17+ | Monique Farmer, Dr. Nicole Hawkins, Danielle Mills Walden, Ruby Wesley, Dr. Lynne Maureen Hurdle, Dr. Lorneka Joseph, April Hernandez, Demi Austin-Thomas, Lynn Dowdell |
| Summer 2025 issue features | 20+ | Charis “Sassy” Jones (cover), Dr. Phyllis Pobee, Agatha Achindu, Kenya Dunn, Sherrie Philon, Sheila Carmichael, Nicole Gillyard, Ebony Goudeau, LaShun Franklin, Chantel White, Chanelle Wilson |
| ICONIC: Her Story | 7 now, 36 planned | CeCe Winans, Viola Davis, Marla Gibbs, B. Smith, Tina Knowles, Janice Bryant Howroyd, Ms. Pat |
| HOPE team | 3+ | Angelia Stone (founder), Cheryl Pullins (editor-in-chief), Andrea Harrison (co-host) |

The team profiles matter for trust: Google rewards clear authorship, and Cheryl’s and Angelia’s pages become the author pages for every article.

### The profile template (/women/hyacinth-tucker)

- H1 with her name and one-line role: “Hyacinth Tucker, Army Veteran and Founder of The Laundry Basket”.
- A 300–500 word profile in HOPE’s voice, drawn from the guest asset docs in Drive (“Guest Photos and Bios IN Assets”) and the episode transcript.
- “Her HOPE moments”: every episode, article, issue page and ICONIC film she appears in.
- Two or three quotes from the episode, each linking to the chapter.
- Her own site and socials, also used as sameAs in Person schema.
- An approved headshot with alt text naming her.

ICONIC subjects are public figures who will not link back, so their profiles exist to rank for biography searches, and the outreach list is for guests and featured women.

### Outreach, in order

1. **Check with HOPE first.** Guests know Angelia, Cheryl and Andrea, not the web team. Ask whether the hosts or whoever keeps the guest outreach tracker would send the note, or approve it going from a HOPE address. A request from the person who invited her gets answered.
2. **Publish first, ask second.** Send the profile and the episode post together, once both are live.
3. **Make it easy:** offer a ready “Featured in HOPE Magazine” badge with the link built in, and two lines of copy she can paste into her press page.
4. **Track it** in a sheet: name, her site, the page HOPE should be linked from (press, media, podcast appearances), date asked, follow-up date, link live (yes or no).
5. **One follow-up** after 10 days, then stop.

A note the hosts could adapt:

```markdown
Subject: Your HOPE Chat Live feature is live

Hi Michelle,

Thank you again for The Art of Restoring Your Energy. Your episode now has its own page on HOPE, with the full conversation, chapters and a profile of you and Treasured Wellness: [link]

If you keep a press or "as seen in" page, we'd be honored to be listed there. I've attached a HOPE badge you're welcome to use.

With gratitude,
Cheryl
```

As a rough estimate (not measured), expect one link for every three or four guests asked; from 60 profiles, that is 15–20 new linking sites, many of them relevant coaching, wellness and business domains.

## Seasons and the magazine archive as email lead magnets

Each season and each print issue should become one free resource that people give an email address for. This feeds the Weekly Dose of HOPE list (19,000+ subscribers) and gives the site linkable, evergreen assets.

### Lead magnets to build

| Resource | Built from | Landing page | Who it attracts |
| --- | --- | --- | --- |
| The Art of Living Well: the Season 4 guide (PDF, 20–30 pages) | 9 episodes: one chapter each with 3 lessons, a reflection prompt and the guest’s best quote | /podcast/season-4/guide | Midlife women looking for practical self-care and growth |
| The Joy Menu worksheet | S4E2, Bianca B. King’s “Joy Menu” | /read/joy-menu | Very shareable on Pinterest |
| High-Functioning Fatigue checklist | S4E4, Michelle McCoy (credit and link her own assessment) | Inside the S4E4 post | Wellness searchers |
| Menopause conversation guide: questions to ask your doctor | S4E7, Dr. Kudzai Dombo | Inside the S4E7 post | High-intent health searchers |
| Real Healing starter kit | Summer 2025 “Real Healing for Real Women”: 7 therapists, their affirmations and HOPE Insider prompts | /read/real-healing | Women exploring therapy |
| ICONIC: Her Story lessons | Each film’s “what her story says to you” lines | /iconic | Readers drawn in by the famous names |

The Season 4 film description already asks three questions that work as journal prompts: “What are you picking yourself up from? What’s on your joy menu? Who believed in you before you believed in yourself?”

### The magazine archive

HOPE has 19 volumes of print (the Summer 2025 issue is Vol. 19, No. 28), but on the web an issue mostly exists as a teaser. Build /issues with one page per issue:

- Cover, table of contents and a short editor’s note.
- Each feature becomes a web article in /read/ (the 56-page Summer 2025 issue alone has about 15 features), linked from the issue page.
- The full PDF stays behind an email signup or in Hope Sisters Circle (/hope-membership), and print copies link to the Shopify store.
- Older issues on issuu.com/hopeforwomen (Spring 2021 through Winter 2022) get archive pages too, and each Issuu description links back.

The Summer 2025 PDF is in the open-shi repo as magazinr.pdf and in Drive (07 — HOPE Chat Live & Podcasts > YouTube Intro and Outro, saved as a screenshot file name). The style guide and media kit are in Drive (08 — YouTube & Creative Resources > Media Kit 2026 2027).

### Make the signup work

- One Mailchimp audience, a tag per magnet, and a 3-email welcome sequence that links to the season hub, the Women of HOPE directory and the newest issue.
- Place the signup after the key takeaways on every episode post, and as a content upgrade inside related articles.
- Track signups per magnet as a GA4 event, so you can see which season or issue earns the most subscribers.

## Prioritised roadmap

The order matters more than the dates: nothing in later phases pays off while the signup form is broken, and the Astro launch should wait until the content system is running on Squarespace.

**Roadmap: fix the leaks first, then build content, then rebuild in Astro**

| Phase | When | Work | Gate to the next phase |
| --- | --- | --- | --- |
| Stop the leaks | Weeks 1 to 2 | Fix newsletter form · Search Console setup · Old domain: recover · Meta on top 20 pages · 301 /home, /read-all | Signups recorded |
| On-page + posts | Weeks 3 to 6 | Article schema · Years on all dates · 9 Season 4 posts · Podcast hub fixed · Team author pages | 9 posts indexed |
| Profiles + email | Months 2 to 3 | 60 profile pages · Guest outreach · Season 4 guide · Summer 2025 issue · Welcome emails | First 5 links live |
| Astro + scale | Months 4 to 6 | URL crawl + map · Astro on staging · Every URL 200, launch · ICONIC posts · Pillar pages | Traffic holds 4 weeks |

Each gate is the check that opens the next phase. The weeks assume about 8–10 hours a week of Evan’s time, with AI help on drafting; double them if the episode posts need HOPE’s editorial sign-off.

**Decisions needed from HOPE before week 1:**

- [ ] Does HOPE still own hopeforwomenmag.com, and who holds the registrar login?
- [ ] Who can grant Search Console and Mailchimp access?
- [ ] Who approves episode posts and guest profiles before they go live (Cheryl as editor-in-chief)?
- [ ] Who sends the backlink requests to guests: a host, or Evan from a HOPE address?
- [ ] Is the full Summer 2025 PDF free behind an email, or a Hope Sisters Circle perk?

## Measurement and reporting

Record a baseline in the first week, before any change, so every later result has something to compare against. Report monthly in the same format as the Hope Media Group YouTube analytics report.

| Measure | Tool | Baseline (week 1) | Target at 6 months |
| --- | --- | --- | --- |
| Organic clicks and impressions | Search Console | Record | Set after baseline (aim to double clicks) |
| Pages indexed vs. submitted | Search Console Pages report | Record | Every article, episode and profile indexed |
| Referring domains | Ahrefs | 734 linking sites, DR 18 | +40 new domains, of which 15–20 from guest outreach |
| Links recovered from hopeforwomenmag.com | Ahrefs, outreach sheet | 0 | Every referring site contacted |
| Newsletter signups from the site | Mailchimp tags, GA4 events | Likely near 0 while the form is broken | Record weekly; one tag per lead magnet |
| Episode post traffic | GA4, by /podcast/ path | 0 (no episode pages yet) | Every Season 4 post getting search visits |
| Profile links live | Outreach sheet | 0 | 15–20 |
| Core Web Vitals (mobile) | PageSpeed Insights, CrUX | Run manually | LCP under 2.5 s, CLS under 0.1 |

**Before and after the Astro launch:** export rankings, clicks per URL and indexed pages the week before, then check daily for two weeks and weekly for a month. A drop of more than 20% on any top page means a redirect or template problem to fix that day.

## Sources

Read on Dec 21, 2026:

- Live pages: [home](https://www.myhopemag.com/), [podcast](https://www.myhopemag.com/podcast), [sitemap](https://www.myhopemag.com/sitemap.xml), [robots.txt](https://www.myhopemag.com/robots.txt), [Mandy Price article](https://www.myhopemag.com/read/mandy-price-an-advocate-for-diversity-equity-and-inclusion), [Pat McGrath article](https://www.myhopemag.com/read/pat-mcgrath-the-mother-of-makeup), [Melissa Connelly article](https://www.myhopemag.com/read/women-wednesday-melissa-connelly), [CeCe Winans feature](https://www.myhopemag.com/read/cece-winans-still-standing-still-singing-still-investing-in-the-next-generation), [Hyacinth Tucker recap](https://www.myhopemag.com/read/start-with-the-problem-right-in-front-of-you)
- Old domain: [hopeforwomenmag.com](https://www.hopeforwomenmag.com/), now a casino affiliate page
- Back issues on [Issuu](https://issuu.com/hopeforwomen/docs/h_summer_2022_final_single_pages) (example: Summer 2022)
- Drive: HOPE Media Kit FULL 2026, HOPE Chat Live Season 4 Programming (Oct 10, 2026), Season 4 guest asset docs, Season 1–3 folders, the ICONIC HER STORY weekly series folders
- The open-shi repo: magazinr.pdf (Summer 2025 issue, Vol. 19 No. 28), Season 4 transcripts and episode details, ICONIC transcripts E01–E05, the Spotify and HyperFrames guides
- The Ahrefs backlink snapshot Evan shared
