# Questions the agent asks, in order

Generated from lane 2's `catalog.schema.yaml` by `scripts/questions.py`. Do not edit by hand.

Stages run in this order: intake, **gate (dimensions: can this be done?)**, product, options, delivery.
Ask only the options the chosen product allows (`allowed` in catalog.yaml).


## intake

| Field | Ask | If the customer does not know |
| --- | --- | --- |
| `customer.name` | Who am I speaking with? | Use the channel handle; ask again before sending the quote. |
| `customer.contact` | What's the best email or number to send your quote to? | Reply on the same channel. |
| `customer.postal_code` | What's your postal code, so I can check delivery? | Quote pickup only; owner confirms delivery. |
| `job_type` | Is this for new cabinets, replacing ones you have, or fixing an existing cabinet? | Ask for a photo of the space or the cabinet and decide with the customer. |
| `items[].family` | Is this for a kitchen, a washroom, storage, or a room like an office? | Infer from the photo or the room named; confirm with the customer. |
| `customer.channel` | (Set from the channel the customer wrote in on; not asked.) |  |
| `repairs[].component` | Can you send a photo of the cabinet, and close-ups of the hinges, drawers, handles and lock? |  |
| `repairs[].condition` | Does the key turn and the lock hold? Do the doors and drawers close all the way? | Mark not_checked; owner checks on the call-out. |

## gate

| Field | Ask | If the customer does not know |
| --- | --- | --- |
| `dimension_source` | How did you measure: tape measure, a phone measuring app, or should we come measure? | Treat sizes as estimates; quote is marked 'subject to site measure'. |
| `items[].width` | How wide is the space, wall to wall or edge to edge, in inches? | Ask for a photo with a tape measure in frame, or book a site measure. |
| `items[].height` | How tall can the cabinet be, floor to the underside of anything above it? | Use the product's standard height; flag for site measure. |
| `items[].depth` | How deep can it be, from the wall to the front? | Use the product's standard depth. |

## product

| Field | Ask | If the customer does not know |
| --- | --- | --- |
| `items[].sku` | Which of these is closest to what you need? (agent shows the family's products with photos) | Pick from the dimensions and the use described; confirm. |
| `items[].quantity` | How many of these do you need? | Work it out from the run length divided by cabinet width; confirm. |

## options

| Field | Ask | If the customer does not know |
| --- | --- | --- |
| `items[].material` | What should the cabinet be made of: melamine (most affordable), thermofoil, maple plywood or oak veneer? | Use the product default. |
| `items[].finish_colour` | What colour would you like? Same as your current cabinets, or something new? | Ask for a photo of the room; propose the product default. |
| `items[].door_style` | Flat slab doors like these, shaker doors with a recessed panel, or glass inserts? | Use slab. |
| `items[].handle` | Which handle: bar pulls, knobs, edge pulls, or push-to-open with no handle? | Use the product default (brushed steel bar pull). |
| `items[].key_lock` | Do you need it to lock with a key? One key for all your cabinets, or a key each? | Use the product default; only asked for lockable products. |
| `items[].countertop` | Do you need a top on it: none, white laminate, or white quartz? | Use the product default; only asked when the product takes a top. |
| `items[].stack_count` | Do you want units stacked on top of each other? How many high? | 1 (not stacked); only asked for stackable products. |

## delivery

| Field | Ask | If the customer does not know |
| --- | --- | --- |
| `installation` | Will you pick up, want delivery only, or delivery and installation? | Propose the product default; tall cabinets need installation. |
