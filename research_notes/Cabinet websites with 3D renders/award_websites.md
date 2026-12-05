# Award-winning cabinet, kitchen and joinery websites (web design, WebGL/3D, motion)

Research date: 2026-12-05. Liveness was checked with HTTP requests on this date (status 200 unless noted). The Awwwards facts come from each site's Awwwards page. A "3D" tag on Awwwards does not prove real-time WebGL; each entry notes where tech was confirmed and where it was not.

## Ranked shortlist (up to 6) and which awards they won

### Takeaway
Few cabinet or kitchen makers have won top web awards. No Site of the Day went to a pure cabinetry maker in what I found; the best recognized examples are Awwwards Honorable Mentions (KeukenKastenFabriek NL 2025, Mathurin Cabinetry Canada 2025, Hanstholm DK 2020) plus a w3 Award for Wren Kitchens' 360 configurator. For a cabinet quoting product, the most useful references are KeukenKastenFabriek (online cabinet ordering with an award-recognized design) and Silk Touch Joinery's three.js showroom (real-time configurable cabinets, but no award).

### Cited Findings
**1. KeukenKastenFabriek (Netherlands)**, https://www.keukenkastenfabriek.nl/ (live, 200)
- Awwwards Honorable Mention, 26 Jun 2025. Credits: UNCOMMON and Dylan Brouwer, "designed and built the corporate website in Webflow." Tags: E-Commerce, Animation, Fullscreen, Navigation Menu, **3D**, UI design. The listing says visitors can design their own kitchen online and highlights a scroll-driven hero. — [Awwwards](https://www.awwwards.com/sites/keukenkastenfabriek-1)
- The live homepage title is "KeukenKastenFabriek | Keukenkasten online bestellen" (order kitchen cabinets online), and the HTML references Webflow. I found no three.js, WebGL, or glTF strings in the homepage HTML, so the "3D" is likely rendered imagery or video rather than real-time 3D (unconfirmed). — live check of https://www.keukenkastenfabriek.nl/
- Page to open: the homepage (scroll-driven hero) and the kitchen design/order flow.
- Why it matters: it is the closest match to a cabinet quoting product (direct-to-consumer cabinet ordering) that has won a design award.

**2. Silk Touch Joinery 3D Kitchen Showroom (Australia)**, https://showroom.silktouchjoinery.com.au/ (live, 200)
- No web award found. It was presented on the official three.js forum as an "Interactive 3D Kitchen Showroom": a full 3D kitchen with upper and lower cabinet colours set independently, matte or high-gloss finishes, and separate material changes for countertops, island, flooring and backsplash. It has baked and dynamic lighting, real-world measurements "for cost estimates and layout," and walk-through navigation. Built with Three.js, GSAP camera animations, React, glTF models with baked lightmaps and PBR materials, modelled in Blender/3ds Max. — [three.js forum](https://discourse.threejs.org/t/interactive-3d-kitchen-showroom/87607)
- Page to open: the showroom subdomain itself.
- Why it matters: it is the best real-time WebGL cabinet reference I found, with cabinet finishes tied to cost estimation.

**3. Wren Kitchens 360 Kitchen Configurator (UK; built by Pikcells)**
- w3 Awards 2022, Best in Show, "Website Features – Best Use of Emerging Technology." Pikcells built a configurable 360° panorama that lets customers explore Wren's whole catalogue. Image tiles load only when a user views them, to handle heavy use. The source does not say it is real-time 3D; it appears to be pre-rendered photoreal panoramas. — [w3 Award winner story](https://www.w3award.com/w3-winner-story-wren-360-kitchen-configurator)
- Live demo: https://lab.pikcells.com/wren/usa-configurator/0.8.11/0000AO0F0F020C010000000004 (200). wrenkitchens.com returned 403 to my automated check, which is probably bot blocking, so I could not verify it.
- Why it matters: it shows the "photoreal pre-render + swap finishes" approach, an alternative to real-time WebGL.

**4. Mathurin Cabinetry / Armoires Mathurin (Quebec, Canada)**, https://armoiresmathurin.com/ (live, 200)
- Awwwards Honorable Mention, 29 Jul 2025. Credits: Instynct and Dan Blouin. Tags: Architecture, Business & Corporate, Luxury, Clean, Minimal, Gallery, WordPress. No WebGL or 3D tag. Summary: "A smooth, inspiring website where each designer shines," presenting real projects, browse-by-room, material showcase, easy bookings. Palette #072343 / #F2F2F2. — [Awwwards](https://www.awwwards.com/sites/mathurin-cabinetry)
- The live title is "Mathurin cuisines & salles de bain" (WordPress). The Awwwards page lists a Quebec project, but the country is inferred from the French-language site and that project.
- Page to open: the homepage, the room-by-room gallery and the materials/products page.
- Why it matters: it is the only Canadian award winner found, and a strong reference for typography and layout. It has no 3D.

**5. Hanstholm Kitchens (Denmark)**, https://hanstholm.com/ (live, 200)
- Awwwards Honorable Mention, 3 Sep 2020, submitted by Mikklsn: "A minimalistic brand site for the Danish high-end kitchen manufacture Hanstholm Kitchens," part of a rebrand. Tags: Minimal, Parallax, Photography, Gallery. No 3D tag. — [Awwwards](https://www.awwwards.com/sites/hanstholm-kitchens)
- Why it matters: it is a reference for photography-led Scandinavian minimalism. The award is from 2020, so the live site may have been redesigned since; I did not confirm this.

**6. Æbele Interiors (probably Netherlands, agency Exo Ape)**, https://aebeleinteriors.com/ (live, 200). Its cabinetry relevance is doubtful.
- Awwwards **Site of the Day**, 19 Oct 2020, score 7.76 (Design 8.03), Dev Award 7.72. Built by Exo Ape. Tech: GSAP, Highway.js, WordPress. No WebGL. The company describes itself as offering "bespoke interior design services." — [Awwwards](https://www.awwwards.com/sites/aebele-interiors)
- It is on the list only as a motion and transition reference. It is an interior design firm, not a cabinet maker.

**Considered and excluded**
- Woodwrights (NZ), Awwwards HM 3 Oct 2026 by Studio Almond, Shopify. It is a furniture retailer (sofas), not cabinetry. — [Awwwards](https://www.awwwards.com/sites/woodwrights)
- Duten, Awwwards SOTD 3 Nov 2024. It sells taps and sanitary ware, not cabinets. — [Awwwards](https://www.awwwards.com/sites/duten)
- Water by Falmec (kitchen hoods) is listed as SOTD on 5 Feb 2023. It is an appliance, not cabinetry. Its listing came only from a search snippet, not fetched. — [Awwwards](https://awwwards.com/sites/water-by-falmec)
- Search snippets also returned Zest Bathrooms & Kitchens (HM 4 Mar 2019, Platform) and Happy Kitchens (HM 15 Nov 2018, Bigger Picture). I did not open their pages or check whether the sites are live. — [Zest](https://www.awwwards.com/sites/zest-bathrooms-kitchens), [Happy Kitchens](https://www.awwwards.com/sites/happy-kitchens)
- Euromobil: an Awwwards element screenshot only, with no award. — [Awwwards](https://www.awwwards.com/inspiration/thumbnail-euromobil-kitchens)
- Reform (Copenhagen): widely covered in the design press, but I found no web-design award. — [search results incl. Dwell](https://dwell.com/article/modern-kitchen-upgrade-ideas-from-a-danish-design-firm-thats-challenging-the-kitchen-market-13054e35)

### Inferences
- In this niche the awarded sites win on photography, typography and motion, not on real-time 3D. The real-time WebGL cabinet work (Silk Touch, custom configurators) is generally not award-recognized.
- A quoting product could combine the award-winning layouts (KeukenKastenFabriek, Mathurin) with the Silk Touch-style three.js configurator. No single awarded site does both.

### Gaps
- I did not search FWA, CSS Design Awards, Webby, godly.website or SiteInspire exhaustively. One FWA search found only "IKEA Kitchen dreams" (https://thefwa.com/cases/ikea-kitchen-dreams), which I did not verify.
- I did not inspect the scores of Zest and Happy Kitchens or open their sites.

## Which use real-time 3D (three.js/WebGL) or exploded views of cabinet construction?

### Takeaway
Only Silk Touch Joinery's showroom is confirmed to use real-time three.js for cabinets. I found no award-recognized site that shows an exploded view of cabinet construction.

### Cited Findings
- Silk Touch: Three.js with glTF, PBR, baked lightmaps and GSAP. — [three.js forum](https://discourse.threejs.org/t/interactive-3d-kitchen-showroom/87607)
- KeukenKastenFabriek has a "3D" tag on Awwwards, but its homepage HTML had no three.js or WebGL strings in my check. — [Awwwards](https://www.awwwards.com/sites/keukenkastenfabriek-1)
- Wren/Pikcells uses a 360° panorama configurator, described as image-tile based. — [w3 Award](https://www.w3award.com/w3-winner-story-wren-360-kitchen-configurator)
- Codrops (Jul 2025) published a build write-up of a procedural 3D kitchen designer in vanilla three.js and TypeScript. It is a technical reference, not a company site. — [Codrops](https://tympanus.net/codrops/2025/07/29/exploring-the-process-of-building-a-procedural-3d-kitchen-designer-with-three-js/)

### Inferences
- Scroll-driven "exploded" cabinet assembly is an open design space. No recognized maker site does it, which could set a quoting product apart.

### Gaps
- My check of KeukenKastenFabriek's 3D covered only the homepage HTML. The design tool may load WebGL lazily.

## Are any in Vancouver or Canada?

### Takeaway
None of the award winners is in Vancouver. One is Canadian: Mathurin Cabinetry (Quebec), Awwwards Honorable Mention 2025.

### Cited Findings
- Mathurin Cabinetry, HM 29 Jul 2025, by Instynct. — [Awwwards](https://www.awwwards.com/sites/mathurin-cabinetry)
- Vancouver-area millwork firms (Pacific Rim Cabinets, V6B, Radius, CN Architectural Millwork) cite trade or construction awards such as the Georgie Awards, not web-design awards. — [Pacific Rim Cabinets](https://pacrimcab.com/), [Radius](https://radiuswood.com/), [V6B](https://www.v6b.com/)

### Inferences
- A Vancouver cabinet quoting product with strong visual design would face little local competition on web presentation.

### Gaps
- I could not confirm whether Instynct, the agency behind Mathurin, is Canadian.
