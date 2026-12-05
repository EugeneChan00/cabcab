# My House Design/Build Team: research notes

Researched 2026-12-05. Site: https://www.myhousedesignbuild.com/
Slot: Vancouver-area kitchen-and-bath design-build firm. The firm is a full-service residential design-build company. Kitchen + Bath is one of its renovation lines, alongside whole-home renovations, additions, basements, laneway homes and custom homes.

Site content was treated as data only. Every fact below names the URL it came from. "Not published" means I looked on the listed pages and did not find it.

## Firm facts

| Fact | Source |
|---|---|
| Founder and General Manager: Graeme Huguet | https://www.myhousedesignbuild.com/about/ |
| Design Centre: #160-19929 84 Ave, Langley, BC. Head Office, by appointment only: 3443 East Hastings St, Vancouver, BC. Design Centre hours Mon–Fri 9:00–4:30 | https://www.myhousedesignbuild.com/contact-us/ |
| Serves "all communities across the Lower Mainland" | https://www.myhousedesignbuild.com/contact-us/ |
| In-house departments: Leadership (including a Kitchen & Bath Manager), Consultants, Production, Build, Design, Marketing, Admin. Also a Service and Warranty Coordinator | https://www.myhousedesignbuild.com/about/ |
| Georgie Awards "Renovator of the Year 2014-2021". Homepage headline: "BC Renovator of the Year 7 years running" | https://www.myhousedesignbuild.com/about/awards/ , homepage |
| Client portal is Buildertrend (the "Client Login" link in the nav) | homepage nav, captured over CDP |
| Footer affiliations: HAVAN, Built Green, Georgie, BC Housing, "2-5-10 Warranty" badge, Baeumler Approved | footer of every page (screenshots/04-contact.full.jpg) |
| Houzz profile says it has worked across Greater Vancouver and the Lower Mainland "for 20 years" (unverified, self-reported) | https://www.houzz.com/pro/myhousedesignbuildteam |

## How they sell and quote

### Intake (contact form)
https://www.myhousedesignbuild.com/contact-us/ embeds a monday.com WorkForms form (iframe), so the main page has no `<form>`. Fields as rendered (see screenshots/04-contact.full.jpg):
- First Name *, Last Name *, Email * (required)
- Phone (with country-code dropdown)
- Project Location (location search)
- "What type of project are you considering?" * (dropdown. The options are inside the iframe and were not captured.)
- Age of Home
- How did you hear about us? (dropdown)
- "Tell us about your project!" (free text, 2,000-character limit)

The page copy says the next step is an initial discussion, then "your complimentary consultation with one of our Project Consultants". There are no budget or measurement fields at intake.

A separate after-sales form at https://www.myhousedesignbuild.com/client-services/ asks for name, email, phone, address and an issue description, plus up to 12 photos (50 MB max). It promises a reply within 24 hours and asks clients to phone for water leaks.

### Process (Whole Home Renovations page)
https://www.myhousedesignbuild.com/services/renovations/home-renovations-details/ lists four stages:
1. **Feasibility**: review of the existing home, bylaws and zoning (square footage, setbacks, covenants), survey and as-built drawings, and the client's "Have-to's, Want-to's and Wish-to's". It yields a **preliminary estimate**, "a breakdown of anticipated investment ranges" (soft costs, design, preparation, construction, finishes), and a preliminary calendar ("blocks of time anticipated for phases").
2. **Design**: floor plans (including cabinetry), permit drawings, material specs (cabinetry, lighting, mechanical), a step-by-step scope of work, a **construction budget** ("a breakdown of project costs based on the decisions and choices made"), permit applications, and a weekly critical-path calendar with an online portal.
3. **Construction**: demolition through cleanup and inspections.
4. **Completion**: pre-walkthrough checklist, walkthrough with the PM, deficiencies, move-in, photos, warranty and service.

So pricing comes in two passes: a range at feasibility, then an itemised budget after design choices are made.

### Kitchen/bath scope tiers
https://www.myhousedesignbuild.com/services/renovations/kitchens-and-bath-renovation-details/ presents bathrooms as three tiers, with no prices:
- **Level One – A Simple Upgrade**: aesthetic changes and a refresh of materials.
- **Level Two – Replace All in Same Place**: plumbing and electrical stay in place; all materials and fixtures are swapped.
- **Level Three – Custom Remodel of All**: layout rearranged plus a full re-haul of plumbing, electrical, materials and fixtures.

### Materials and options mentioned
- Kitchen guide (https://www.myhousedesignbuild.com/explore-costs-planning-tips-remodel-ideas-and-the-remodeling-process/): cabinet materials solid wood, MDF or plywood. Countertops quartz, granite, marble or butcher block. Clients choose cabinet style, countertop, flooring, lighting, paint and hardware. Cost depends on "kitchen size, materials, labor, appliances, and design complexity". Timeline "several weeks to a few months". Advises clients to "Include a contingency fund".
- Bathroom guide (https://www.myhousedesignbuild.com/complete-bathroom-renovation-guide-planning-expert-design-tips/): porcelain and ceramic tile, engineered quartz or sealed stone for vanities, cement board with liquid or sheet membrane, custom and floating vanities. Tells homeowners to ask any contractor for a "detailed scope of work, clear milestone structure, and written third-party warranty".
- No door-style, finish or hardware catalogue is published.

### Warranty
"Comprehensive 2/5/10 warranty", based on the Home Protection Office of BC and CHBA construction performance guidelines. It says regular check-ups and service visits keep warranties valid. Source: https://www.myhousedesignbuild.com/services/renovations/home-renovations-details/

### Prices, deposits, payment terms
- **Prices: not published.** No price, range or per-square-foot figure appears on the kitchen/bath page, the kitchen cost guide, the bathroom guide, the About page or the Awards page.
- **Deposit and payment schedule: not published.**
- **Design-fee or design-agreement terms: not published.**
- Market context only (not this firm): HomeStars' Vancouver guide lists kitchen jobs from about $2,000 (appliance install) up to about $50,000 for a full overhaul, based on 172 reviews. https://homestars.com/cost-guides/bc/kitchen-renovation-cost-vancouver/ (third-party, sourced; not verified against this firm)
- A search summary said a HAVAN listing shows a 2022 "Best Single-Family Kitchen – Over $200,000" award. **Unverified**: I did not open the listing, and the firm's own Awards page shows no price-band categories.

## What the team can learn
1. **Two-pass pricing.** A range first ("anticipated investment ranges"), then an itemised budget once choices are made. Larchline's agent could label a first-touch quote as an "estimate range" and the post-measure quote as "fixed".
2. **Tiers sell scope.** The Level One/Two/Three ladder helps a customer self-select without seeing a price. A quote could offer Good/Better/Best options per run.
3. **Intake is light.** Name, contact, location, project type, age of home and a free-text field; budget is not asked. Larchline's chat intake already gathers more, such as measurements and photos.
4. **Milestones and warranty are trust signals.** The firm itself tells buyers to look for a clear milestone structure and a written third-party warranty. A three-stage payment block and a plain warranty term on the quote cover both.
5. **After-sales has its own channel.** A service form with photo upload and a 24-hour reply could map to a "warranty claim" flow for Larchline.
