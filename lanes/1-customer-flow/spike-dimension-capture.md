# Spike: capturing cabinet dimensions from a phone

Question from the video (5:23–5:45): can the customer send correct dimensions
from a phone, for example with the iPhone Measure app, an iMessage app or an
MCP tool, so the agent can run the feasibility gate?

## Answer in one paragraph

Yes, roughly, but not to cutting accuracy. A phone can give the agent a
**good first number** (within about 1–2 cm on a cabinet-sized object in good
conditions, worse at range or on dark, glossy or featureless surfaces). That is
enough to pass or fail the feasibility gate and to price a quote. It is **not**
enough to cut panels: the business still verifies on site, or the customer
uses a tape or laser measure, before production. No phone tool sends a
measurement straight to an agent today; the customer sends a screenshot, a
typed number or a file, and the agent reads it and confirms it back.

## Options

Accuracy labels: **vendor** = the maker's claim; **tested** = an independent or
peer-reviewed test; **unverified** = no source found.

| Method | Device needed | Accuracy (label) | How the result reaches the agent | Verdict |
| --- | --- | --- | --- | --- |
| Tape measure + photo of the tape on the cabinet | Any phone | mm-level if read correctly (common knowledge, not sourced) | Photo and typed numbers in the chat | **Baseline.** Always works. |
| Bluetooth laser measure (e.g. Bosch GLM 50 C) | Laser tool + vendor app | ±1.5 mm (vendor) [9] | Customer reads or screenshots the app; export is a paid feature [9] | Best accuracy; few homeowners own one. |
| Apple Measure app | iPhone; LiDAR on Pro models is faster and more accurate (Apple) [1] | Apple publishes no figure, calls results approximate [1]. Hands-on tests: close on a 6 ft span, ~½ in off on small objects [2][3] (tested, informal) | Screenshot of the app; the agent reads numbers from the image. No API or export | **Usable for the gate**, not for cutting. |
| Third-party LiDAR scan apps (Polycam and others) | LiDAR iPhone/iPad | Varies a lot between apps; best app in a 2026 indoor test had ~50 mm positional RMSE [4] (tested); "centimetre-level" for building checks, degrading past ~5 m [4][5] (tested) | Export file (USDZ, OBJ, PDF) or a share link sent in chat | Overkill for one cabinet; useful for a whole kitchen. |
| Our own app on Apple RoomPlan | LiDAR iPhone/iPad, a native app we would build | No published error figure [6][7] (unverified). Detects 16 object categories including **storage**, sink, stove, refrigerator [6][8] | App uploads `CapturedRoom` JSON/USDZ to our backend; agent reads it | Strongest structured route; needs an App Store app. Out of scope for the hackathon. |
| Android AR measure | ARCore phone | Google's own Measure app was withdrawn in 2021 amid accuracy complaints [10] (tested, informal) | Screenshot | Weak; rely on tape. |
| Web page with WebXR hit-test (no install) | Android Chrome only | Unverified | Page posts numbers to our backend | **Not possible on iPhone**: iOS Safari does not ship WebXR [11]. |
| iMessage app extension | iPhone, our own extension | Unverified | MSMessage payload to the conversation | Camera use is allowed with a usage key [12]; we found no evidence that ARKit runs inside a Messages extension. Unproven; not worth the build for a demo. |
| Apple Messages for Business form / list picker | iPhone; business registered with Apple through a messaging provider | n/a (customer types numbers) | Structured reply with the selected options or form values [13][14] | Good for **collecting typed numbers** in a structured way; does not measure. |
| Photo + reference object (e.g. a letter-size sheet taped to the door) read by a vision LLM | Any phone | **Unverified.** Research benchmarks show vision-language models still struggle with metric size and depth [15][16] | Photo in chat | Use only as a cross-check ("your 60 cm looks plausible"), never as the number. |
| MCP server that measures | — | — | — | **None found.** We found no MCP server that wraps ARKit, LiDAR or the Measure app [17]. One could be built, but the measuring still happens in a phone app. |

## What is possible today

- The customer measures with the iPhone Measure app (or a tape) and sends a
  screenshot or photo; the agent reads the numbers, repeats them back in
  millimetres and asks the customer to confirm.
- On a LiDAR iPhone, Measure's rectangle detection can give width × height of
  a cabinet face in one go [1]; treat it as approximate [2].
- A whole-room scan (Polycam, RoomPlan-based apps) can be exported and sent
  as a file, for kitchen-run jobs.
- With Apple Messages for Business, the agent can send a form so the customer
  types width, height and depth into labelled fields [13][14].

## What is not possible today

- No API lets an agent read the Apple Measure app directly; it has no export
  beyond screenshots and copy.
- iPhone web pages cannot measure in AR (no WebXR in iOS Safari) [11].
- No existing MCP tool measures a cabinet from a phone [17].
- A single ordinary photo cannot be trusted for cutting dimensions, with or
  without a vision model [15][16].
- No phone method found is documented at the ±1–2 mm a cabinet shop cuts to;
  only a laser measure or tape is [9].

## Recommendation for the demo

1. Ask for **width, height, depth** in the chat, with a one-line how-to and an
   offer: "a tape is best; the iPhone Measure app is fine for a first quote".
2. Accept a typed number, a screenshot of Measure, or a photo of the tape.
   The agent extracts the numbers and reads them back in mm and inches.
3. Ask for one photo of the space or cabinet; use it to cross-check the
   numbers for plausibility, never to replace them.
4. Mark the quote "based on customer-supplied dimensions"; the owner confirms
   on site, or with a laser measure, before cutting. This is the step that
   prevents recuts.
5. Later: a RoomPlan-based app or Messages for Business form for structured
   capture.

## Verified and not verified

- Verified by web search on 2026-12-05: the source statements cited below.
- Not verified by us: any accuracy figure on our own devices. A 10-minute
  test in the hackathon room (Measure app vs tape on the dark file cabinet,
  five readings each) would give us our own number for the pitch.
- RoomPlan's object category list comes from Apple's ML research page and a
  tutorial; check Apple's current `CapturedRoom.Object.Category` docs before
  relying on it.

## Sources

1. Apple Support, "Use the Measure app on your iPhone, iPad, or iPod touch": https://support.apple.com/en-asia/102468
2. SlashGear, "How Accurate Is The iPhone's Measuring App? We Put It To The Test": https://www.slashgear.com/1884872/how-accurate-iphone-measuring-app/
3. Digital Trends, "How to use the Measure app in iOS 12": https://www.digitaltrends.com/tablets/how-to-use-the-measure-app-in-ios-12/
4. ISPRS Archives XLIX-M-1-2026 (comparison of iPhone LiDAR scanning apps incl. Polycam): https://isprs-archives.copernicus.org/articles/XLIX-M-1-2026/1/2026/
5. ISPRS Archives XLVIII-2-W8-2024-431 (iPhone LiDAR accuracy vs range): https://isprs-archives.copernicus.org/articles/XLVIII-2-W8-2024/431/2024/isprs-archives-XLVIII-2-W8-2024-431-2024.pdf
6. Apple Machine Learning Research, "3D Parametric Room Representation with RoomPlan": https://machinelearning.apple.com/research/roomplan
7. Apple Developer, "Introducing RoomPlan": https://developer.apple.com/augmented-reality/roomplan
8. Apple Developer docs, CapturedRoom: https://developer.apple.com/documentation/roomplan/capturedroom
9. Bosch, GLM 50 C product page and MeasureOn service description: https://bosch-professional.com/sa/en/products/glm-50-c-0601072C00 and https://bosch-professional.com//measureon/measureon-servicedescription
10. 9to5Google, "Google Measure AR app sunset" (2021): https://9to5google.com/2021/06/08/google-measure-ar-app-sunset/ and Android Central: https://www.androidcentral.com/rip-google-measure-short-term-solution-long-term-problem
11. WebKit Bugzilla, WebXR metabug: https://bugs.webkit.org/show_bug.cgi?id=208988 ; Apple Developer Forums, WebXR on visionOS but not Safari: https://developer.apple.com/forums/thread/733772
12. Apple Developer docs, Messages framework / MSMessagesAppViewController: https://developer.apple.com/documentation/messages/msmessagesappviewcontroller
13. Apple, Messages for Business, interactive message types: https://register.apple.com/resources/messages/msp-rest-api/type-interactive
14. Apple, Messages for Business tutorial, list and time pickers: https://register.apple.com/resources/messages/msp-api-tutorial/list-time-pickers
15. "Understanding Depth and Height Perception in Large Visual-Language Models" (CVPRW 2025): https://arxiv.org/html/2408.11748v4
16. "Ill-Posed by Design: Probing Evidence Use in VLMs" (Metric VQA benchmark): https://arxiv.org/pdf/2606.24335
17. Web search for an ARKit/LiDAR MCP server, 2026-12-05: no result. Closest is building one around an ARKit app; see https://medium.com/slalom-build/ios-16-how-arkit-and-realitykit-help-measure-objects-accurately-9128f4ca57a0
