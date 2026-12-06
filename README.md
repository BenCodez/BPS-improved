![BPS Logo](img/icon.png)

# BLE Positioning System (BPS) — BenCodez fork

I'm forking [**maxi1134/BPS-improved**](https://github.com/maxi1134/BPS-improved)
as [**BenCodez/BPS-improved**](https://github.com/BenCodez/BPS-improved) to improve
outdoor dog tracking while keeping the existing BPS setup working. It builds on
maxi1134's improvements to the original [**Hogster/BPS**](https://github.com/Hogster/BPS).

Quick list of changes in this fork:

- Optional [GPS map alignment and receiver placement](docs/gps-map-setup.md)
- Optional [phone receiver height survey](docs/phone-height-survey.md) with a shared floor reference and explicit phone barometer discovery
  uses known property anchors and stationary browser/selected phone observations,
  with explicit preview, conservative accuracy and normal floor-plan saving.

- A known-position snapshot captures all current BLE diagnostics while marking
  where a dog actually is. Group markers compare both member beacons and the
  group, rank current range disagreements, and report stale/missing readings,
  map crossings and prior solver evidence separately from current observations.
- Adjustable tree/building influence adds stronger obstruction trust penalties
  and tree-depth weighting while leaving raw distances and calibration intact.
- Home Assistant device links and registry iteration support the 2026.8/2026.9
  API changes while retaining compatibility with older cores.
- Receiver matching uses Bermuda names and proven hardware identities. Old and
  current aliases work across renames; missing readings show Unknown or Unmatched
  status rather than falsely implying Offline.
- Optional outdoor tracking with buildings, trees, and fences. Buildings support
  different materials per wall; open fence lines support solid or thin/wire
  styles, including metal. Crossings adjust measurement trust.
- Multiple beacons for one dog: one fused main icon plus small, subdued numbered
  icons showing each beacon's estimated position in the panel and Lovelace card.
- Estimated uncertainty, stale-fix styling, receiver trust controls, and
  diagnostics explaining beacon disagreement and possible reflection risk,
  with displayed circles smoothed against brief radius spikes.
- Robust residual weighting for uncertainty circles, with each group member's
  radius inputs and smoothing/clamping displacement visible in diagnostics.
- Dedicated selectable group position entities, distance circles for all group
  members, and protection against brief beacon jumps and BLE quality reversals.
- Fresh close readings from receivers inside buildings supply soft indoor
  evidence. Optional per-station expected distance error reduces noisy readings'
  influence; receiver and individual beacon hardware notes appear in diagnostics.
- Outdoor receiver trust favors fresh, reliable readings within 5 metres and
  reduces the influence of more distant ranges beyond 10 metres, while retaining
  distant receivers for direction and coverage.
- Receiver height controls accept metres or feet. Outdoor estimates can extend
  beyond the map; one or two reporting stations still show a clearly labelled
  receiver-centred detection with unknown direction.
- Diagnostic recordings and known-position tests, with an offline accuracy
  report and a read-only comparison of tracking with proposed calibration corrections.
- Guarded auto calibration: fresh samples, independent validation, gradual
  updates, visible skip reasons, and a measured-position regression veto when
  a compatible Diagnostics recording is available.
- Read-only Bermuda RSSI correction previews use its actual attenuation and
  scanner mapping, with separate current-factor transfer and measured validation
  for new proposals to avoid applying the same correction twice.
  The preview defaults to eligible changes of at least 0.5 dB; blocked and
  unchanged rows remain available in receiver details and the full JSON export.
  Calibration shows material factor changes first, with the complete probe
  matrix collapsed below. This summary does not filter the manual Apply action.
- Group motion confirmation survives noisy anchor changes when fresh member
  beacons corroborate the direction of travel, reducing prolonged group lag
  while retaining the initial confirmation and speed limit for large moves.
- Outdoor obstruction geometry uses immutable pure Python data rather than
  shared GEOS objects, with bounded tracking batches and protection from late
  results after map edits or reloads. See [stability details](docs/outdoor-geometry-stability.md).
- Existing BPS storage, individual beacon sensors, calibration, and history are
  preserved; outdoor changes are opt-in and do not automatically retune calibration.

The initial outdoor features landed in [PR #1](https://github.com/BenCodez/BPS-improved/pull/1)
and release [1.0](https://github.com/BenCodez/BPS-improved/releases/tag/1.0).
The group entity, visible map tools, per-wall materials and calibration comparison
landed in [PR #2](https://github.com/BenCodez/BPS-improved/pull/2) and release
[1.1](https://github.com/BenCodez/BPS-improved/releases/tag/1.1). Release
[1.1.1](https://github.com/BenCodez/BPS-improved/releases/tag/1.1.1) includes the
range-weighted uncertainty calculation and one-circle-per-tracker behavior.
The robust residual weighting and expanded member diagnostics described here
require a subsequent release containing those changes. The sections below also document features inherited from
maxi1134's fork.

**New here?** Read the upstream project first — this fork does not repeat it:

- [**Upstream README**](https://github.com/Hogster/BPS/blob/main/README.md) — what
  BPS is, how it trilaterates BLE distances into a position, and the Bermuda
  dependency.
- [**Upstream Wiki**](https://github.com/Hogster/BPS/wiki/) — the full setup
  walkthrough (placing receivers, defining zones, the Lovelace map card).

Everything in the upstream docs still applies. This README documents **only what
this fork changes or adds**.

Full credit for the original integration goes to [@Hogster](https://github.com/Hogster),
to [@maxi1134](https://github.com/maxi1134) for the improved BPS fork,
and to [@agittins](https://github.com/agittins) for [Bermuda](https://github.com/agittins/bermuda),
which BPS builds on.

---

## What this fork adds

Positioning & sensors
- [Nearest-zone sensor](#nearest-zone-sensor) — a room even when the fix is between zones.
- [Per-device grouping](#per-device-grouping) — each device's BPS sensors live under their own HA device, nested beneath its Bermuda tracker.
- [Positions stay on the map](#positions-stay-on-the-map) — no more fixes flung into walls or off the plan.
- [Away detection](#away-detection) — trackers disappear when nobody's home, instead of lingering forever.
- [Reliable across reboots](#reliable-across-reboots) — sensors come back on their own after a restart.

The setup panel
- [Modern, dark, zoomable panel](#modern-dark-zoomable-panel) — dark theme, zoom/pan, a distance grid, a zone-grouped sidebar.
- [Polygon zones](#polygon-zones) — any shape, not just rectangles.
- [Sub-zones](#sub-zones) — smaller areas (a couch, a bed, a desk) inside a zone, with their own sensor.
- [Zone colours](#zone-colours) — each zone tinted a unique colour with a matching name pill; pick or remove one per zone, or toggle all colours off.
- [Adjust zones](#adjust-zones) — one-click clean-up: square rooms, snap neighbours together, remove overlaps.
- [Pre-populated receiver picker](#pre-populated-receiver-picker) — pick receivers from a searchable list instead of typing names.
- [Match an existing receiver](#match-an-existing-receiver) — select Bermuda names and proven hardware identities for one placement; retain its position and properties.
- [Offline receivers](#offline-receivers) — confirmed offline proxies are red; missing identities and uncertain liveness are shown as Unmatched or Unknown.
- [Debugging tab](#debugging-tab) — a live view of how every receiver and beacon links to Bermuda, to untangle naming mismatches and quiet nodes.
- [Diagnostic recordings](#diagnostic-recordings) — export receiver readings and known-position tests for accuracy analysis.

Accuracy
- [Receiver auto-calibration](#receiver-auto-calibration) — the probes calibrate each other, continuously.
- [Outdoor dog tracking](#outdoor-dog-tracking) — optional obstruction-aware weighting, estimated uncertainty, and multi-beacon tracker groups.
- [Kalman position smoothing](#kalman-position-smoothing) — a motion-aware filter replaces the fixed moving average: less lag when walking, steadier when still.
- [Trilateration visualization](#trilateration-visualization) — see the distance circles that place each device.
- [Trace path](#trace-path) — replay the route a tracked device took during the session, faded by age.
- [Position history](#position-history) — scrub back through where a device has been, hours or days later, with a time slider and playback under the map.
- [Receiver distances](#receiver-distances) — measured vs real distance between every receiver pair, colour-coded on the map to spot bad values fast.

The Lovelace card
- [Receivers on the map card](#receivers-on-the-map-card) — show your proxies, colored by online/offline status.

---

## Installation

This repository is configured for HACS release downloads using a `bps.zip`
asset. Release 1.1.1 includes the group entities, map tools, per-wall materials,
calibration comparison and one-circle-per-tracker behavior. Robust residual
weighting and expanded member diagnostics require a subsequent release;
publishing a prerelease can make those changes available through HACS before
merging the PR.

Once a release is available, install this fork through HACS as a custom repository:

For a **new installation**:

1. HACS → **Integrations** → ⋮ → **Custom repositories**.
2. Repository: `BenCodez/BPS-improved`, Category: `Integration`. Click **Add**.
3. Install **BLE Positioning System**, restart Home Assistant, then add the
   integration under **Settings → Devices & Services → Add Integration → BPS**.

Configure which Bluetooth devices to track through Bermuda, exactly as in the
upstream docs.

### Replacing an existing BPS installation

**This fork replaces the existing BPS code; it is not a second integration.**
It uses the same `bps` domain and configuration entry, layout/calibration storage
keys, and history location. An existing BPS setup should be reused after restart.
Older flat-file layouts and calibration data use the existing migration path.

Take a full Home Assistant backup and obtain the replacement files before
switching. **Keep the existing BPS entry in Settings → Devices & Services**;
do not delete it or add another BPS entry. Keep `.storage` and `bps_maps`
intact as well.

**HACS replacement:** HACS can display **Integration is configured** and tell
you to delete its configuration first. That would work against retaining your
existing setup. In current HACS, the dialog offers **Ignore** as well as
navigation to Integrations. If your version has **Ignore**, choose it, then
confirm removal of the older HACS download and install this fork's release
before restarting Home Assistant. HACS removes the downloaded component files;
this path keeps the Home Assistant BPS configuration entry. If your HACS UI
requires deleting that entry and provides no **Ignore** option, use the manual
replacement below instead.

**Manual replacement:** Leave HACS and the BPS configuration entry in place.
Replace only the code directory at `config/custom_components/bps` with this
fork's `custom_components/bps` directory. The feature branch can be downloaded
as a source ZIP while the PR is unmerged. A release's `bps.zip` contains the
component files directly; extract those into `config/custom_components/bps`,
without an extra nested `bps` directory. Complete the replacement before
restarting Home Assistant.

After either path, restart Home Assistant, refresh the BPS panel/dashboard
browser cache, and verify existing entities, maps, receivers, calibration, and
history. Leave Outdoor Tracking off initially, then enable it when ready.

After the HACS replacement, use `BenCodez/BPS-improved` for updates. A manual
replacement does **not** change the repository HACS manages: do not update BPS
from the older HACS repository, or it will overwrite this fork. Manage subsequent
updates manually until you can switch the HACS source while retaining the BPS
entry. Compatibility is covered by automated tests, but replacement on a live
Home Assistant installation still needs verification.

### Floor-plan image storage

Floor-plan images live in the private Home Assistant config directory
`bps_maps`. Back up both map folders before upgrading. On startup, BPS moves
images from the old `www/bps_maps` only after verifying the private copy.
When a different image already has the same name, BPS keeps it active and
archives the old copy under `bps_maps/.legacy-conflicts`, with a warning that
identifies the image. A failed migration leaves the original in place and logs
a warning for the next retry.

Built-in BPS cards still accept existing `map_file` and same-origin
`image: /local/bps_maps/…` settings. Other card types or direct links that
rely on public floor images are not automatically converted. Tracker icons
are unchanged.

### Release update notifications

HACS provides the Home Assistant update entity for this fork. Register and download
**BenCodez/BPS-improved**, select a numbered release rather than `main`, and restart
Home Assistant. Releases appear after HACS refreshes its repository information;
use the repository's **Update information** action to check sooner.

If HACS shows a newer release but Home Assistant's **Settings → System → Updates**
does not, check **Settings → Devices & services → Entities**, filter by **HACS** and
the `update` domain, and enable this repository's update entity if disabled. A
manual file replacement does not register the fork with HACS or create its update
entity. If no update entity exists, reload the HACS integration or restart Home
Assistant. Keep your existing BPS integration configuration when switching packages.

For maintainers: publish a new, higher numeric version tag such as `1.2.2` or
`v1.2.2`, targeting the commit containing the release workflow. Wait for the
**Release** action to attach `bps.zip`; the ZIP's manifest version is stamped from
the tag and verified. The component domain remains `bps`. Draft releases do not
trigger packaging. Prereleases such as `v1.2.2-beta.1` require beta releases enabled
in HACS; use a normal release for standard update notifications. Publishing a
release does not push an immediate notification to Home Assistant.

### SciPy dependency

This integration depends on SciPy, which requires native binary support.

- Supported: 64-bit Home Assistant installs (aarch64 / ARM64 or x86_64).
- Not supported: 32-bit systems (e.g. ARMv7).

Even on supported hardware, installation can fail inside the restricted Python
environment some HA installs use. If you hit that, run Home Assistant in a
container where you control the Python environment.

---

## Nearest-zone sensor

Each tracked device already exposes `sensor.<device>_bps_floor` and
`sensor.<device>_bps_zone`. This fork adds a third:

- **`sensor.<device>_bps_nearest_zone`** — always the *closest* zone on the
  device's floor. Inside a zone it matches `_bps_zone`; it reads `unknown` when
  the device is out of range (no receiver currently measures a distance to it),
  or when the elected floor has no zones.

The two zone sensors differ in how they handle a device that leaves:
`_bps_nearest_zone` drops to `unknown` as soon as the device goes out of range
(within ~30 s — Bermuda's distance timeout), a clean "which room is this person
in, or is nobody home" signal to automate on. `_bps_zone` (and `_bps_floor`)
instead **keep their last value** through a grace period, so a brief detection
gap doesn't blink someone out of their room — see [Away detection](#away-detection).

(With Outdoor Tracking disabled, a fix that lands between rooms is snapped back
into the nearest zone before it's published — see [Positions stay on the
map](#positions-stay-on-the-map) — so `_bps_zone` no longer flickers to
`unknown` from trilateration jitter.)

## Per-device grouping

Every tracked device's BPS sensors — `_bps_zone`, `_bps_floor`,
`_bps_nearest_zone`, and `_bps_sub_zone` — are grouped under **their own Home
Assistant device**, named `<device> (BPS)`, instead of piling into one shared
list. That BPS device is **nested under the matching Bermuda tracker device**
(its `via_device_id` on Home Assistant 2026.8 and later, `via_device` before
that), so a device's positioning sensors sit alongside the rest of its entities.

![The BPS integration page: one "(BPS)" device per tracked device, each holding that device's four positioning sensors](img/screenshots/per-device-grouping.png)

Only genuine Bermuda trackers get BPS sensors: entities from other integrations
that merely expose a `_distance_to_*` sensor (for example an mmWave presence
sensor's `_distance_to_detection_object`) are no longer mistaken for trackers.

## Positions stay on the map

With Outdoor Tracking disabled, positioning is constrained to the indoor plan
in two ways:

- The trilateration solver is **bounded to the floor** (the extent of its
  receivers and zones), so a fix can never leave the map — when an
  unconstrained solve would escape, the result lands on the boundary instead.
- A fix that still sits outside every zone is **snapped to the nearest point of
  the nearest zone** before it's published.

The map card, `/api/bps/cords`, and the zone sensors all see the same corrected
position. Outdoor Tracking allows estimates beyond the plan and displays them
at the map edge instead; see [Outdoor dog tracking](#outdoor-dog-tracking).

## Away detection

Previously a person who left home stayed frozen on the map at their last
position indefinitely, with the zone and floor sensors stuck at their last
values.

Now a tracker that **no receiver has detected for 5 minutes** disappears from
the map, and its `_bps_zone`, `_bps_floor` and `_bps_nearest_zone` sensors go
to `unknown`. It reappears on the first fix once it's back in range. Tune the
grace period with a top-level `"position_timeout"` (seconds) in `bpsdata.txt`.

(For a faster "out of range" signal, `_bps_nearest_zone` already reacts within
~30 s — Bermuda's own distance timeout — while the map position keeps the
5-minute grace so brief detection gaps don't blink people off the map.)

## Reliable across reboots

BPS used to stop producing data after a full restart until you manually
reloaded the integration. The sensors are now recreated correctly on boot even
when their registry entries survived an unclean shutdown, and BPS cancels its
background tasks promptly at shutdown so restarts stay clean.

## Outdoor dog tracking

Outdoor Tracking is an optional extension for outdoor maps and multi-beacon
trackers. It defaults to **off**; existing layouts without its settings keep
using the normal BPS solve and Bermuda `sensor.<tracker>_distance_to_<receiver>`
inputs. Bermuda remains required and no Sextant migration or Bermuda changes are
needed. Enabling it does not change the existing beacon trackers or their
entities.

Select a saved floor under **Map & Setup** and use **Tools → Add building**
or **Add trees**. These visible buttons enable Outdoor Tracking and open its
settings automatically. You can also enable it directly under **Outdoor tracking:
trees, buildings & dog groups**. Click at least three corners on the map, name the shape, press **✓
Save**, then **Save Floor Plan**. Use **Environment type → Light vegetation**
or **Custom** with **Draw environment polygon** for other areas. Click a saved
shape's name to edit it, or **×** to delete it. Building polygons also have
a default material: **Unknown**, **Light**, **Wood**, **Heavy**, or **Metal / reflective (shop)**.
While drawing or editing a building, numbered walls appear on the map and each
has its own material selector. Use **Building default** to inherit the default,
or set wood and metal separately on a mixed building. Each wall runs from its
numbered corner to the next (the last closes the polygon). Adding a corner
splits the closing wall; deleting a corner merges its adjoining walls, keeping
the material if they match and reverting to the default if they differ.
These are conservative starting weights, not universal dB values. BPS examines
the receiver-to-fix path: for example, an indoor receiver reaching outdoors can
cross one building boundary, while a path through a building can cross two.
Indoor receivers remain usable; set a receiver override to **Auto**, **Normal**,
**Prefer**, **Deprioritize**, or **Ignore for positioning** only when useful.
Auto is the default. Vegetation reduces trust modestly and never invalidates a
reading by itself.

Environment data is stored with the floor as `environment` polygons, each with
an `id`, `name`, `type`, `material`, and `points` array of `{x, y}` map
coordinates. Each floor supports up to 128 environment polygons; the editor
rejects another polygon at capacity while allowing existing ones to be edited.
Outdoor settings are stored under `outdoor_tracking`:

```json
{
  "outdoor_tracking": {
    "enabled": false,
    "show_uncertainty": true,
    "hide_uncertainty_below_m": 0
  }
}
```

The environmental model changes how much BPS trusts a measurement; it does not
rewrite Bermuda's measured distance or the receiver's calibration correction.
Outdoor tracking also applies soft distance trust to receiver inputs. Corrected
slant ranges within **5 m** receive the strongest trust, falling smoothly to half
trust at **10 m** and a nonzero floor at **30 m**. Trust is relative to the best
eligible receiver on that floor, so a dog heard only by distant stations remains
trackable. Only fresh observations with adequate jump, accuracy and policy trust
can establish that reference. Missing timestamps, stale readings, ignored stations
and noisy close receivers do not establish the distance-priority reference.
The weighting is applied once alongside the existing range variance, station
accuracy, freshness and obstruction controls; it does not change measured ranges
or Bermuda/BPS calibration. Receiver diagnostics show **distance trust**, its
corrected slant range and the reference range. One or two receivers still report
unknown direction. A short RSSI-derived distance remains an estimate, and one
close station alone cannot determine an accurate position or prove a building.
Floor election scores the solved position with this extra distance priority
removed, retaining jump, accuracy, freshness, policy and path trust. Distant
contradictory readings still count as evidence against a wrong floor. Sparse
detection likewise uses reception evidence independent of its display anchor.

The optional diagnostics show measured and corrected distances separately,
reading age, path classification, boundary crossings, and reliability. For a
metal building path, `reflection_risk` flags possible multipath. It does not
predict reflected rays, and a nearby clear path around a metal building is not
marked as a reflection risk.

When enabled, BPS can draw an **estimated uncertainty** circle around a fix.
Its radius uses the solver's reliability / measured-range² weights and soft-L1
robust influence for both residual and receiver geometry, with a range-dependent
noise floor. Conflicting readings lose influence consistently with the position
fit rather than dominating an ordinary squared residual. Freshness
and obstruction already affect reliability and are not multiplied in again;
normal movement does not inflate the radius. Kalman lag and map clamping still
add the measured raw-to-published displacement. It is useful as a relative
quality cue, but it is not a guaranteed confidence interval or GPS-like accuracy
radius. The circle can be hidden globally or below a configured metre threshold
from 0 to 10,000 metres.
Stale last-known fixes have a distinct dashed grey circle. Distances are in
metres; circle radii use the floor's pixels-per-metre scale before zooming.

The panel and map card smooth the displayed circle radius to reduce brief BLE
spikes. A large increase needs three distinct elevated fixes spanning at least
five seconds, then grows gradually; smaller changes and recovery are smoothed.
Stale data and repeated polls cannot confirm an increase. Floor changes or a
fresh fix after a stale gap reset the display history. This affects the circle
only: diagnostic uncertainty and confidence update immediately, and the marker,
group fusion, calibration and receiver-distance debug circles retain their values.
**Show tracking diagnostics** reports the residual before and after robust
weighting, the number of readings downweighted by the robust loss, and the
raw-to-published shift. For a group, the same breakdown appears for each beacon.
This changes uncertainty estimates and consequently the quality weights used
by group fusion; it does not change the individual position solver or calibrate
the radius to a known physical error. Use a known-position diagnostic recording
to measure actual accuracy and circle coverage on your property.

To represent one dog with multiple beacons, use the **Dog / tracker group**
controls to give a group a name and stable ID and select its Bermuda tracker
slugs. A layout supports up to 32 groups, with up to 16 beacons per group;
group IDs and beacon slugs use 1–64 lowercase letters, digits or underscores.
Choose an ID whose `bps_group_<id>` does not match an existing beacon. The
editor prevents creating or enabling a conflicting group, and the server checks
current tracker IDs on every group save; disable/delete a
conflicting saved group and recreate it with another ID. Real Bermuda beacons
whose slugs start with `bps_group_` can still be members; generated group
positions cannot be used as members. A temporarily missing member remains
configured and counted in the total, including a real beacon with that prefix.
The group produces a dedicated `sensor.bps_group_<id>_bps_position` entity, plus
zone and floor sensors. The position entity is `tracking` with a valid fix and
`unknown` without one; its zone is an attribute, so a floor without zones can
still show it on the map. The original
beacon trackers and their sensors remain available. BPS combines their existing
position fixes using estimated quality, and reports beacon count, disagreement,
and fusion confidence as attributes. It does not combine raw BLE or Bermuda
measurements. A group only combines fixes on the same floor; stale or unavailable
beacons do not produce a fix, and disagreement lowers confidence instead of
being hidden by an unconditional average. Select the group in the existing
Tracking picker to display it on the map. **Tools → Group trackers** opens the
editor. Applying an enabled group enables Outdoor Tracking; save the floor plan
to create its entities. Add the position entity (for example,
`sensor.bps_group_rover_bps_position`) to the Lovelace BPS map card’s `entities`.
If it is renamed in Home Assistant, the card resolves its stable tracker metadata.

When widely separated beacon fixes disagree, the group retains its fresh preferred
beacon through a brief quality reversal. Switching to the challenger requires two
distinct new source observations; polling or re-solving cached readings does not
confirm a switch. A missing/stale preferred beacon permits immediate handoff.
Nearby agreeing fixes still use a quality-weighted average. This reduces source
switching caused by BLE spikes; it cannot determine which of two persistently
disagreeing beacons is physically correct. Diagnostics include `anchor_beacon`
and `anchor_switch_pending`.

The panel and Lovelace card keep one main group icon and show small, subdued
numbered icons at each member beacon's estimated position on that floor.
Numbers follow the saved group's beacon order, so beacon 2 stays 2 when beacon
1 is unavailable. Member icons are 30% of the main icon size, capped at 24 canvas
pixels (also capped under panel zoom), without extra name labels or animation.
Stale or excluded member fixes appear grey and faded. Enable diagnostics for
member names, uncertainty values, and connecting lines; those extras stay hidden
during normal tracking. Each displayed tracker has one uncertainty circle; a
group keeps just its main circle even with diagnostics enabled. Member markers
remain small and do not draw extra uncertainty bubbles. Overlapping member
icons sit underneath the main icon. The separate **Distance circles** toggle is
a receiver range visualization, with circles centred on receivers rather than
tracker accuracy bubbles.
The group circle combines member uncertainty using the same weights as its
published position, plus their positional spread. Agreeing beacons can reduce
the radius, with a floor of 75% of the best member's uncertainty because they
share RF conditions. Disagreement enlarges it; a lone available member retains
its own radius. Diagnostics show the combined beacon uncertainty and spread.

With `reading_max_age: 0`, the receiver reading-age gate is disabled for ordinary
outdoor fixes and groups. Map freshness then follows the last position solve and
`position_timeout` (300 seconds by default). Re-fusing a retained position does
not refresh its timestamp. Original measurement observation timestamps remain
available for diagnostics. Positive reading-age cutoffs continue using the source
measurement observation time.

Group history dates the published fused result, so a position or zone change
caused by an expiring member reaches the time scrubber without waiting for a
new observation. The usual history movement, interval, and heartbeat gates
still apply; API observation timestamps retain the source age.

Group sensors are `sensor.bps_group_<id>_bps_zone` and
`sensor.bps_group_<id>_bps_floor`, with the fused pixel position, uncertainty,
receiver count, beacon count, disagreement and observation time in attributes.
Unchanged group results do not write sensor states on every poll. Sensor
attributes retain source timestamps; live ages are derived in the API/UI.
The sensor unique IDs follow the stable group ID, so keep that ID when renaming
the dog. Disable or delete a group to remove its additional sensors.
The panel and card clear a group's marker and diagnostics when a successful
position snapshot no longer contains it, including when all member fixes
expire. Network failures retain the last-known fix with stale styling.

Constants in `environment.py`, `uncertainty.py` and `tracker_groups.py` are
centralized starting heuristics for later tuning from property recordings.
Geometry is cached until the polygon definitions change. Outdoor tracking runs
in HA's executor and performs at most two solves per candidate floor; a clear,
fresh path needs only the original solve. No battery/solar entities are required,
and the existing reading-age cutoff still excludes stale receiver measurements.

Outdoor positions are classified against zones without snapping them into a
zone. An estimate beyond the map shows a subdued marker at the image edge;
diagnostics retain its actual coordinates. With only one or two fresh receivers,
BPS shows a detection at a reporting receiver, retaining its range rather than
claiming a position or zone. Map captions keep the normal tracker labels;
detection-only details remain in outdoor diagnostics. These detections do not
become position-history records. Indoor tracking keeps its existing zone-snapping
behaviour.

Group movement rejects brief large member excursions, then approaches persistent
new evidence gradually. Its diagnostics explain held or limited movement. Group
**Show distances** includes member ranges, while the main uncertainty circle
combines the accepted members. Display circles are smoothed and limited to 125%
of the distance to the third-nearest distinct fresh reporting receiver when at
least three are available. The unclipped estimated uncertainty remains in
diagnostics; the visual limit is not a promise of accuracy.

### Receiver units, hardware and trust

Open a receiver's properties to choose **m** or **ft** for height and optional
expected distance error. Heights and errors are stored in metres. Switching
units preserves the current physical value; old layouts are not automatically
converted. If an old height was entered in feet while BPS treated it as metres,
select **ft** and re-enter the measured number before saving the floor.

Receiver properties show automatic manufacturer/model information from the
matched Bermuda scanner. The custom Bermuda fork supplies HA/ESPHome hardware
metadata directly; older versions use the selected HA device only when its
physical MAC connection is proven. Unmatched hardware remains unknown.
Leave the model override empty to follow automatic information. Choose
**External antenna**, **Built-in antenna**, or inherit the Bermuda setting.
Antenna presence cannot be detected from BLE readings. Save the floor to keep
manual overrides. Automatic information refreshes with the scanner inventory
and is included in full diagnostics, without copying it into saved placements.

Add receiver model/antenna notes there, and use **Beacon hardware** for the
selected individual tracker. These descriptions are included in full diagnostics, not
automatic RSSI presets. Populate expected distance error from measured tests:
larger errors reduce influence. Building crossings already reduce trust in
indoor receivers heard through walls; fresh short indoor readings provide soft
evidence, without forcing a dog into a building.

Use the **Fence** map tool to draw an open line with two or more points. Choose
its material and solid or thin/wire style, edit its vertices, and save the floor.
Fences do not enclose an area. Obstruction weights are tuning heuristics rather
than measured attenuation for a particular wall or antenna.

### Moving receiver corrections into Bermuda

In **Receiver Calibration**, select the saved floor and click **Preview Bermuda
RSSI corrections**. This reads the installed Bermuda model and scanner mapping;
it changes no settings. The preview separates transferring an existing BPS
factor from applying a new calibration proposal. New proposals require matching
source settings, adequate samples and improvement at measured stationary
locations. Blocked rows explain missing evidence or regressions.

To transfer existing corrections manually, disable BPS auto calibration, apply
only eligible scanner offsets in Bermuda, then set only the transferred BPS
receiver factors to **1**. Use the floor-wide reset only after all non-unit
factors have been transferred. Leaving both active doubles the correction.
Recheck offsets and attenuation before applying, then collect fresh readings
and test again: the conversion preserves distance scale, but Bermuda's smoothing
and velocity history can respond differently. Hardware labels alone cannot
determine the correct RSSI offset or beacon reference power.

---

## Modern, dark, zoomable panel

![The Map & Setup tab: dark theme, grouped toolbar, tracking bar, zoomable map, and the zone-grouped sidebar](img/screenshots/panel-map-tab.png)

The BPS side panel was reworked into a modern, dark-themed layout split across
three tabs — **Map & Setup** (the floor plan, tools, and tracking), **Receiver
Calibration** (the matrix, on its own tab so it no longer crowds the setup
page), and **[Debugging](#debugging-tab)** (the full receiver-to-Bermuda linking
picture). The map itself is interactive:

- **Zoom** with the mouse wheel (cursor-centered, 1×–8×) and **pan** by
  dragging. A **Reset view** button sits in the lower-left corner. Zooming and
  panning never change your placed coordinates — it's purely a view.
- **Distance grid** overlay (toggle in the toolbar), spaced from the floor's
  calibration scale, in **meters or feet**. Grid labels stay pinned to the
  visible edges and readable at any zoom.
- **Zones & Receivers sidebar** replaces the old floating list: one section per
  zone, with the receivers that physically sit inside each zone listed under it,
  plus a delete button on every row.
- If you have a **single floor**, the panel opens straight onto it. The **Select
  existing** floor dropdown lists floors by their **name**, not the image
  filename.
- **Zone names** are centered in their room. **Receiver names are hidden by
  default** so they can't pile up on top of one another — hover a receiver's icon
  (or its row in the Zones & Receivers sidebar), or focus it, to reveal its full
  name.

![The panel with receiver names decluttered: only the hovered receiver (bermuda_workshop_wall_probe) shows its name, while every other beacon icon stays label-free](img/screenshots/declutered_view_example.png)

### Moving and focusing receivers

- A **Move receivers** toggle (off by default) controls dragging. With it on,
  drag a receiver to reposition it, then **Save Floor Plan**. With it off,
  dragging pans the map.
- With Move off, **clicking a receiver focuses it** — only that receiver, its
  distance circle, and the tracked device stay on the map, so you can study one
  receiver's contribution. Click it again, or click empty space, to show
  everything.
- You can also **click a receiver's row in the Zones & Receivers sidebar** to
  focus it — the same effect as clicking its icon. The focused row is
  highlighted, and clicking it again clears the focus.

![Zoomed and panned in with one receiver focused — only its distance circle is drawn](img/screenshots/receiver-focus.png)

### Offline receivers

A receiver the system can't currently reach is flagged **in red** in the panel:
its **Zones & Receivers row** and its **map label** read `(Offline) <name>`, and
— when distance circles are off — the **beacon icon itself turns red**. The
markers refresh live, without reloading the panel.

![Two offline receivers on the panel map: red (Offline) labels and red beacon icons, while the working receivers stay black](img/screenshots/offline-receivers.png)

"Offline" here means the proxy is actually down, not merely that no tracked
device is near it: the panel uses the same automatic tiers as the
[map card](#receivers-on-the-map-card) — Bermuda scanner liveness, then a
`connectivity` status sensor, then the proxy's Home Assistant device
availability — so a probe that drops off the map only because everyone left the
house is *not* flagged. Missing distance readings alone never mark a receiver
offline. A placement with no known Bermuda identity is **Unmatched**; a known
scanner without liveness evidence is **Unknown**.

### Light or dark theme

The panel opens in dark mode, but a **theme toggle** (🌙 / ☀️) at the right of
the tab bar flips the whole panel — map, sidebar, toolbar, and the calibration
matrix — between dark and light. Your choice is remembered across reloads.

![The Map & Setup tab in light theme, tracking a device in the Salon](img/screenshots/light-theme-example-panel-map-tab.png)

### Ultrawide layouts

The panel uses the full width of the window at every resolution. On a very wide
screen (32:9 and similar) it goes a step further and reflows into three
columns — the Floor, Tools, and Tracking cards stacked on the left, the map
enlarged in the center, and the Zones & Receivers list on the right — so nothing
is cramped and the map gets the space it deserves.

![The panel on a 32:9 ultrawide display: setup stacked on the left, an enlarged map in the center, and the zones sidebar on the right](img/screenshots/ultrawide-demo.png)

## Polygon zones

Zones are no longer limited to rectangles. When drawing a zone:

- **Click the floor plan to place each corner**, one by one — any shape with
  three or more corners, including L-shaped rooms.
- **Drag a corner** to adjust it, or **drag inside the zone** to move the whole
  shape. Dragging is clamped so a corner can never end up off-screen (the old
  trap where an off-canvas handle became ungrabbable).
- **Right-click a corner to delete it** (right-clicking empty space removes the
  last corner you placed); deleting the last remaining corner cancels the shape.
  A zone needs at least three corners to be saved.

Zones drawn with the old rectangle tool keep working unchanged.

**Editing a saved zone:** click the ✎ pencil next to a zone in the **Zones &
Receivers** sidebar to reopen it in the editor — drag its corners, drag the whole
shape, add or right-click-delete corners, then **Save Zone**.

## Sub-zones

Sub-zones are smaller polygons drawn **inside** a zone — a couch, a bed, a desk,
a reading nook — for when "which room" isn't precise enough.

![Sub-zones drawn inside zones — a Bed in the Bedroom, plus Desktop and Television areas — each in its own color](img/screenshots/sub-zones.png)

- Click **Draw Sub-Zone**, then click inside the zone you want it in (that becomes
  its **parent**) and place corners just like a zone. Every corner is **kept inside
  the parent zone**, and each sub-zone is drawn in its own shade of the parent's
  colour (see [Zone colours](#zone-colours)). Sub-zones are editable the same way
  zones are (✎ pencil in the sidebar).
- Sub-zones are listed under their parent in the sidebar, each with edit and delete
  buttons; deleting a zone removes its sub-zones with it.
- Each tracked device gets a **`sensor.<device>_bps_sub_zone`** entity whose state
  is the sub-zone it is currently in (`unknown` when in none), with a
  **`parent_zone`** attribute naming the enclosing zone.
- The Lovelace map card can draw sub-zones too — enable **Show sub-zones**
  (`show_sub_zones: true`) in the card config.

## Zone colours

Every zone is tinted its own colour on the panel map — a light translucent fill
with a solid **black outline** — and the room name sits in a **colour pill** (the
zone's colour at full opacity, black text) so it stays legible over any fill.
Colours are assigned automatically, so no two zones look alike.

![A floor plan with every zone in a distinct translucent colour, room names in matching colour pills, and sub-zones (Bed, Desktop, Television) drawn as darker shades of their parent zone](img/screenshots/colored_zone_demo.png)

- **Sub-zones** are drawn in **shades of their parent zone's colour**, each sibling
  a distinct shade, so you can tell them apart while still reading them as "part of
  that room."
- **Pick a colour** for any zone from the swatch beside it in the **Zones &
  Receivers** sidebar, or **remove** a zone's colour to leave it plain.
- The sidebar's zone headers are tinted to match the map.
- A **`Colours: on` / `Colours: off`** button in the sidebar header hides or
  restores every zone colour at once, for when you want a plain map.

Colouring is purely cosmetic — it never changes zone geometry or any sensor.

## Adjust zones

Hand-drawn rooms rarely line up: walls overlap a little, corners miss by a few
centimetres, and rooms meant to be square aren't quite. Two buttons clean this
up — **Adjust Zones** for the main rooms and **Adjust Sub-zones** for the areas
inside them — each with its own preview, so the two are never actuated at once.

**Adjust Zones** squares rooms that are already nearly rectangular, snaps
neighbours so they share edges (both at shared corners and where a corner meets
the middle of a wall), and removes overlaps.

![Before: adjacent rooms with small gaps and overlaps between them](img/screenshots/pre_adjusted_map.png)

Clicking **Adjust Zones** draws the proposal as a **green dashed overlay** on top
of your current zones, with a control bar — a **Snap** slider (how large a
gap/overlap to close, in cm), a **Square rooms** toggle, and **Cancel** /
**Apply** — plus a summary of what changed. Moving the slider re-previews live.

![The Adjust Zones preview: current zones in red, the proposed clean-up in green dashed, and the control bar with the Snap slider and Apply](img/screenshots/adjusted_function.png)

**Apply** writes the proposal into the floor; nothing is persisted until you
click **Save Floor Plan** (reloading discards it).

![After: the same floor with rooms squared and sharing clean edges](img/screenshots/adjusted_map.png)

It is deliberately **conservative**: only rooms already close to rectangular are
squared (L-shaped and diagonal rooms are left alone), only gaps small enough to
be drawing slop are closed (a real gap — say, to a closet — is kept), and it
never invents area. Contested overlaps go to the larger room. If a result isn't
what you want, **Cancel** and lower the Snap tolerance.

**Adjust Sub-zones** does the same for the smaller areas, one parent room at a
time: it squares each sub-zone, snaps it to its parent's walls and to its
siblings, removes overlaps between siblings, and clamps each one inside its
parent. Run it after adjusting zones if a room moved and left a sub-zone poking
out.

## Pre-populated receiver picker

Placing a receiver no longer means typing its Bermuda scanner name from memory.
You now pick it from a **searchable dropdown of every receiver Bermuda currently
reports** (from owned Bermuda distance entities and scanner runtime identities) — type to filter
the list — with a "Custom name…" option for receivers Bermuda hasn't seen yet.

Receivers already placed on the **selected floor** are hidden from the list.
The same scanner can have a placement on another floor.
Save checks a fresh Bermuda inventory. If scanner identities changed while the
panel was open, review the refreshed choice and save again; the marker, height
and other inputs are retained.
Editor saves support up to 256 receiver placements per floor and 1,024 across
the layout. Existing larger layouts remain readable.

![Placing a receiver: pick its name from the list of receivers Bermuda reports](img/screenshots/receiver-picker.png)

### Match an existing receiver

Use the **↔ Match Bermuda receiver** button beside a placement in **Zones &
Receivers**, or **Match receiver…** in the selected floor's unmatched list.
Choose from actual Bermuda scanner slugs with their friendly names and proven
scanner MACs when available. A unique hardware match is shown as a hint; nothing
is selected or applied automatically, and similar names are never proof.

**Apply match** changes only that placement's scanner binding and stored hardware
identity. Coordinates, height, correction, hardware notes and other properties
stay in place. **Cancel**, Escape and closing the overlay leave it unchanged,
including cancellation during the fresh inventory check. Use **Save Floor Plan**
to persist an applied match.

Old and current scanner names work as aliases when Bermuda-owned filtered range
entities prove the same full scanner MAC and config entry. BPS uses the freshest
valid reading for each beacon and physical scanner, retaining its source timestamp.
Similar names or matching MAC suffixes alone do not establish an alias. Matching
stores the scanner MAC and owner so a later rename can still resolve when the old
entity name disappears.
For scanners with different Wi-Fi and Bluetooth MACs, the binding uses Bermuda's
retained entity identifier. Bermuda's explicit address relationship links that
identifier to Bluetooth calibration observations and scanner ages; BPS does not
guess MAC offsets. Previously saved Bluetooth bindings can resolve through this
proven relationship without moving the receiver.

Equivalent same-floor placements of that physical scanner count once. If their
positions, heights, corrections or tracking policies conflict, BPS excludes that
scanner and reports the conflict in **Debugging → Receivers** and full diagnostics.
Resolve the conflicting placement before relying on it. Distinct physical scanners
at the same location remain independent. Receiver calibration uses the same
identity evidence and deduplicates physical scanner observations.
Applying a correction keeps equivalent same-floor aliases synchronized. Automatic
calibration uses each floor's own geometry when a scanner is shared between floors.
Receiver discovery runs once per automatic calibration refresh across all floors.
An existing saved full scanner MAC and Bermuda owner can disambiguate a shared
receiver name. Tracking, calibration and automatic station status use only that
hardware's sources; a shared name without hardware proof remains unresolved.
The receiver self-test also uses each floor's placements and routes raw sample
links through proven aliases, counting equivalent same-floor placements once.
Manual results capture the scanner MAC and owner so their corrections follow the
same hardware after a rename. Legacy results without that proof need a fresh
solve before applying to a renamed placement.
Changing a receiver's identity or geometry during a manual run discards the
affected sample pairs and their old provenance before another solve.

The chooser checks the inventory again before applying and rejects stale choices,
a changed floor or placement, ambiguous identities and another binding to the
same scanner on the selected floor. Separate scanners can share coordinates;
matching never removes a co-located placement. A scanner can be bound on other
floors. Renamed HA distance entities that BPS cannot address are shown with an
instruction to restore their Bermuda distance entity IDs and cannot be chosen.
Disabled distance entities remain known receivers; enable them in Home Assistant
to restore distance readings.

Scanner linking and **Copy full BPS + Bermuda report** include these read-only
matching labels, aliases, selected source entities and identity diagnostics, including disabled and renamed distance
entities. Only the public scanner MAC suffix is extracted from Bermuda range
identities; tracker unique IDs, IRKs and arbitrary Bermuda options are not included.

## Debugging tab

A third panel tab, **Debugging**, shows the full picture of how BPS is wired to
Bermuda right now — the tool to reach for when a device won't place or a receiver
seems ignored. It's a live snapshot; press **Refresh** to re-check. It has two
sub-tabs, both laid out as tables.

**Receivers** lists every placed receiver with its floor, a status chip
(**Live** / **No reading** / **Unmatched** / **Unknown** / **Offline**), its hardware token, and the per-device
Bermuda distance sensors feeding it. Each sensor is a pill showing the device and
its current reading, coloured by state:

- **green** — a live distance,
- **amber** — matched but no value right now (usually just no recent BLE contact),
- **bright orange-red** — `unavailable` (the entity is actually gone).

A summary counts Live / No reading / Unmatched, and a second table lists scanners
that carry distance sensors but aren't placed on any floor. Together this makes it
easy to tell a real naming mismatch (**Unmatched** — no distance sensor carries
that name) apart from a receiver that's linked correctly but simply quiet
(**No reading**).

![The Debugging tab's Receivers view: a table of placed receivers with Live/No reading status chips and per-device distance pills — green for live readings, amber for unknown, bright orange-red for unavailable](img/screenshots/receivers_debug.png)

**Beacons** is the inverse view: one row per tracked device (beacon), with the
receivers currently detecting it listed **closest first** as distance pills.
Beacons that nothing detects sort to the top with a **None** status, so a device
that's dropped off the system stands out at a glance.

![The Debugging tab's Beacons view: one row per tracked device with a Detected/None status, a receiver count, and the detecting receivers as distance pills ordered closest first](img/screenshots/beacons_debuging.png)

(The Map & Setup tab keeps a compact heads-up of any receivers that are linked but
not reporting right now; the Debugging tab is where the full per-entity detail
lives.)

---

## Live actual-location marks

**Debugging → Download all diagnostic data** downloads a private ZIP containing
the live report, fuller Bermuda direct measurements, complete retained actual-location
snapshots, available diagnostic recordings, recent tracking, GPS sources and map
alignment, saved layout context, editor context, and your phone survey candidates.
`manifest.json` identifies every included file, source limit and unavailable section.
**Copy full diagnostics** includes bounded actual-location summaries for quick pastes.
Each mark retains its own capture ID, precise UTC timestamp, software versions and
settings fingerprint; old labels are never applied to a later live position.

New actual-location marks preserve per-pair raw/filtered RSSI and distances,
effective reference power, scanner offset and attenuation, model consistency,
packet/filter ages, rejection reasons, recent raw history with its original
clocks, BPS corrections and receiver/beacon hardware. Older history is unlabelled
context and is never scored against the new instant's location. This evidence
is retained for the marked dog even when the general Bermuda clipboard view is
truncated. Receiver properties include an optional **Advertised antenna gain
(dBi)** field; this describes hardware and does not change RSSI or transmit power.

The ZIP's `radio_survey.json` compares retained marks by canonical beacon/receiver,
hardware, model, saved map and mapped path classification. It separates raw-model,
filter and BPS errors into measured-range bands: under 5 m, 5–10 m, 10–25 m,
25–50 m and 50 m or farther. This helps detect a model that works nearby but
becomes biased at outdoor distances. These bands do not assert a 10 m radio limit.
Packets older than three seconds, ambiguous identities, missing 3D geometry and
model inconsistencies have explicit exclusions. Repeated packets count once.
Older marks without radio evidence remain available and are counted as missing.

For useful comparisons, let the dog settle at 3–5 accurately marked locations
with different distances and clear/obstructed paths, then mark each location.
The label describes only that instant. Repeated presses without fresh packets
or distinct locations add no independent evidence. The export reports sample
diversity; it does not fit or apply corrections. Validate any later adjustment
at separate measured locations before leaving it enabled.

Fresh Bermuda signal-quality data can also provide an asymmetric **signal-variation
range**. It propagates ±2 observed RSSI standard deviations (with a stated 0.5 dB
quantization floor) through the effective model. This is not a confidence interval
and does not bound bias from walls, antenna direction or a wrong model. The survey
reports whether measured truth fell within those bands, separately by distance.
With at least three marked locations spanning a factor of two in range, each
pair also reports an exploratory RSSI-error trend against log distance. A
constant error suggests an offset; a changing slope can suggest attenuation
or path-model trouble. Locations have equal weight, so repeated presses at one
spot cannot dominate the trend. This is not verified calibration: label/map/
height error and antenna/body orientation can produce similar patterns.
**Show distances** displays available distant bands as a light shaded ring for
an isolated tracker/group, with range labels; unavailable or stale bands disappear.

To compare positioning, use **Long-range mode (experimental)** beside **Start
tracking**. It saves immediately without committing staged map edits and enables
Outdoor Tracking when needed. Switch it off in the same place to compare normal
outdoor positioning. It is off by default. Eligible
distant ranges use a soft interval constraint with a weak centre tie-break;
nearby readings and readings without fresh, accepted quality data keep the
existing calculation. BPS retains the original solve if refinement fails.
Diagnostics record the actual mode, interval inputs and fallback reason, and each
actual-location mark retains the setting. Test the same measured locations with
the toggle off and on; it does not change Bermuda offsets or calibration.

Phone GPS choices remain listed when their fix becomes stale or unavailable. Only
fresh fixes qualify for placement. **Refresh trackers** updates BLE choices without
reloading or discarding map edits; API-only Bermuda trackers keep stable identities.
Hover a receiver to see its Home Assistant area when that scanner identity is known.

In **Map & Setup**, start live tracking and select a dog group in the tracking
list. Press **Mark actual location**, then click or tap where the dog actually
is. Repeat whenever needed. Each click saves an independent full BLE snapshot,
the group and individual positions, captured group membership, map/environment
context, source timestamps and a measured comparison. It does not declare the
dog stationary between marks or change tracking/calibration.

The latest five marks show their measured position errors. **Copy marked
history** exports all retained snapshots for analysis, including both members of
a group. Marks survive integration/HA restarts in private `.storage/bps_ground_truth`
and retain up to 500 snapshots and 128 MiB. Marks older than 30 days are removed
when history is accessed; expired and evicted counts are reported.
Use the map's **Live** mode when marking. Existing stationary recording labels
remain available for calibration validation.

For a phone range survey, start tracking and press **Phone survey** beside the
tracking buttons, or **Phone survey view** below the map. This hides the setup
cards and keeps the map, dog/group selector and
large capture buttons together. Drag with one finger to pan; pinch to zoom.
Press **Choose survey spot**, tap the dogs' measured location, then press
**Collect 5 snapshots**. Keep the beacons still: BPS waits 30 seconds and saves
five independent full BLE snapshots at least 10 seconds apart. It does not
change calibration or declare a location between those snapshots.

Press **Stop / cancel spot** before moving. Collection also stops when the page
is hidden, the selected tracker or saved map changes, live tracking ends, or a
capture fails. A snapshot already being saved can finish after Stop; no further
snapshot is scheduled. **Exit survey view** restores the normal controls and
stops collection. Snapshots remain in Home Assistant, so you can collect on
your phone and open BPS on a desktop later to use **Download diagnostic ZIP**.
The retained count and current age/count/size limits appear beside the map;
whichever limit is reached first removes the oldest snapshots. The larger
ZIP export includes every retained mark and compresses saved captures one at
a time. The download includes raw Bermuda
measurements, retained location marks, settings and map context. Collect near
and far samples with the same settings. Existing saved marks are kept when
upgrading; previously expired or evicted snapshots cannot be recovered by this
change.

For a moving reference, open **GPS walk / ride survey** in the same phone view.
Select the dog/group, choose walking or a slow ride, set the maximum distance
between the dog and your phone, then press **Start GPS survey**. This uses the
phone browser's live GPS and your saved map alignment. It saves a full GPS/BLE
snapshot at most every 15 seconds, with separate original timestamps and a
conservative allowance for GPS error, map alignment, dog separation and motion
during GPS age. It skips stale/poor GPS, stops when hidden or the map/tracker
changes, and limits each session to 30 minutes or 120 captures. Stop if the dog
moves beyond your allowance. Moving references help diagnose large errors and
lag; they are excluded from stationary radio-model summaries and do not change
calibration. See [GPS survey details](docs/gps-map-setup.md#gps-walk--ride-references).

Every confirmed point is saved immediately in Home Assistant. You can collect
several stationary or moving surveys and download their combined ZIP later on a
desktop; downloading after each survey is unnecessary. The displayed retention
limits still apply.

Android users can enable **Request HA high accuracy during survey**, load phones
and explicitly select their Companion App notification service. BPS requests ON
while collecting and OFF afterward, with server cleanup after a 90-second
disconnect or restart. This requires an administrator and Android location
permissions. Requests do not prove delivery or a particular GPS accuracy. See
the [phone command details](docs/gps-map-setup.md#android-companion-app-high-accuracy).

Authenticated APIs: `GET /api/bps/ground_truth` lists marks;
`GET /api/bps/ground_truth?download=1` exports their captured data. A local monitor
can use these point labels to distinguish position error from range disagreement.
See [OpenCode monitoring suggestions](docs/opencode-tracking-monitor.md) and
[GPS map alignment and receiver surveys](docs/gps-map-setup.md).

## Diagnostic recordings

For an easy copy/paste report, open **BPS → Debugging → Full diagnostics** and
click **Copy full diagnostics**. It gathers all current beacons and groups,
receiver readings and corrections, uncertainty and fusion details, saved floor
geometry/wall materials, scanner mismatches, calibration apply/skip reasons,
and version/runtime information. Bermuda diagnostics include its configured and
runtime distance settings (reference power, attenuation, smoothing, velocity,
sensor update interval and scanner RSSI offsets), per-beacon reference-power
number entities, enabled/disabled Bermuda sensors, raw and filtered distances,
and per-receiver RSSI/advert ages when exposed by the installed version.
Registry ownership includes renamed Bermuda entities and excludes sensors from
other integrations. Missing runtime data and collection limits are identified;
defaults are shown only when available from the installed Bermuda version.
No settings are changed and no additional Bluetooth scan or dump is requested.

When the installed Bermuda exposes its version-1 local measurement API, BPS
uses its filtered metre ranges and packet timestamps for tracking, scanner
identity/freshness for receiver matching and liveness, and raw metre ranges for
scanner calibration. Existing BPS receiver corrections, tracker trims, layouts
and entity IDs continue to apply. Disabled distance entities can still prove an
existing tracker identity; a device name alone cannot. Newly tracked devices
with proven registry anchors receive their BPS sensors during tracking without
requiring a reload or enabled distance entities. Bermuda is optional at
the API level: older versions, unsupported snapshots and unavailable/failed
entries retain the existing entity, runtime and service paths. A direct pair
that is stale, rejected or missing does not fall back to a newer HA publication
of its old range. Pet/stationary held ranges retain their last accepted packet
age, even when a newer raw spike arrives.

The optional API is prepared through Home Assistant's import executor before
BPS sensor setup. Tracking and diagnostics only read an already loaded API;
an unavailable module keeps the legacy paths available without repeated
filesystem imports on Home Assistant's event loop.
Bermuda added after BPS starts also triggers one asynchronous preparation per
entry roster; concurrent reads share that request and missing APIs keep their
legacy fallback without a per-cycle retry.

Full diagnostics also include the direct source choice/fallback reason,
scanner bindings, raw/filtered RSSI and ranges, source and accepted-data ages,
quality/rejection details, effective per-pair model/version, and up to five
recent runtime history readings. Allowlisted toolkit settings, hardware
profiles, filter modes, calibration decisions, history/shadow summaries and
performance health appear when available. Profiles and quality metadata do not
become BPS coordinates or certified accuracy. Captures prioritize tracked
devices; scanner calibration data is requested separately by scanner address.
Direct debug exports share a byte/count budget across entries and report omitted
data. Rich profile descriptions also share a UTF-8 byte budget across entries
and configured/effective settings. Omitted text fields have explicit counts and
a signature; profile identities, numeric settings and initial descriptions stay
available. Automatic recent-history contexts retain compact radio settings and
deterministic model/settings signatures. Scanner identity recovery mappings
explain retained HA entity IDs in both contexts. The history is recent runtime
context, not a recorded replay. These reads
stay local and do not require HTTP requests or installing a particular Bermuda
fork. Keep one automatic calibration system active while validating changes;
moving a correction into Bermuda requires deliberately updating the relevant
BPS factor afterward.

The BPS section includes saved receiver coordinates, heights and corrections,
zones/sub-zones, building/tree outlines and wall materials, tracker tuning,
entity states, history settings and tracking/calibration task health. A separate
**BPS panel context** shows the selected map, image/canvas dimensions, viewport,
displayed tracker positions and smoothed circle sizes, plus editor placements
that may contain unsaved changes. These are separate from the saved layout used
by the backend; a map image or Lovelace card configuration is not embedded.
No recording or tracker selection is needed.

To diagnose a dog whose icon is off, use **Where is the dog actually?** in the
same card. Load dogs/floors, select the dog group, then **Pick actual location
on map** (or enter X/Y metres from the map's top-left). Keep the dog stationary
for 30–60 seconds and press **Capture and copy at this location**. Save map
edits first. This freezes a new full report with an instant-only truth mark;
it does not move the tracker, start a recording, or change calibration.

The comparison ranks current receiver range discrepancies against saved 3D
geometry and shows the group/member position errors. Stale, missing, ambiguous,
duplicate and unit-unknown readings are explicitly unscored. Mapped paths are
evaluated at the supplied point, while prior solver evidence retains its older
clock and evaluated path. At most 256 highest-error paths are assessed per
snapshot, subject to a shared 250,000-unit geometry budget that accounts for
vertex complexity before compilation and each path assessment. Omitted path
assessments are labelled. One snapshot is prepared at a time per BPS instance;
concurrent requests are rejected, including while a disconnected caller's
worker is still finishing. All original BLE data remains
in the report. A geometric disagreement can reflect smoothing, obstruction,
incorrect placements/heights or calibration; it does not prove hardware failure.

Start with **Map & Setup → Outdoor tracking → Tree / building influence →
Standard**, which preserves previous behavior. Higher levels account for depth
through tree areas and reduce trust in wall/fence crossings, with bounded minimum
trust; raw distances and receiver factors remain unchanged. Stronger influence
can worsen position accuracy even when the mapped shapes are correct. Compare
known-position snapshots at the same stationary locations before keeping an
increase. Incorrectly placed obstructions can also worsen tracking.

Bermuda scanner identity evidence includes source/Bluetooth/Wi-Fi address field
types and validation outcomes. Invalid address values are omitted rather than
exporting unknown identifiers or guessing MAC relationships.
If clipboard access is unavailable, use the selectable text box and
**Select report for manual copy**. Paste the report into your support message.
It contains property geometry and tracker locations, but excludes map images,
icons, authentication tokens, BLE identity-resolving keys and unrelated entity
states. Bermuda scanner MAC identifiers are included to link offsets and paths.
With Outdoor Tracking enabled, the report also includes **recent_tracking**:
an automatic rolling history of completed tracking batches, sampled at most
once every two seconds. After an unexpected jump or grey mini beacon, copy the
report promptly. It retains original beacon and group positions, source
timestamps, solver receiver inputs, selection weights/reasons and motion gates.
Saved map placements, wall/fence materials, receiver corrections/hardware,
calibration status and allowlisted Bermuda settings are versioned alongside it.
Grey means stale or excluded from fusion; it does not establish which beacon
was physically correct. Last-known original fixes remain identifiable even
when a group excludes them.

Recent history stays in Home Assistant memory and clears on integration unload,
restart or disabling Outdoor Tracking. Retention is up to **10 minutes, 300
samples and 2 MiB**, whichever limit is reached first. Large samples use lossless
compression so detailed receiver paths and distance ranges can be retained with
the tracking batch. Each sample is limited to 64 KiB stored and 1 MiB expanded,
settings contexts to 256 KiB, and includes up to 128 positions. Oversized or
malformed samples are skipped and counted. The copy report exports the newest
history fitting a 1 MiB history budget (less when the live report is large), with
actual time coverage, retained/exported sample counts and truncation/drop counters.
**Download full diagnostics** includes a separate `recent_tracking.json` with up
to 16 MiB of history, subject to the archive's total limit; use it when the copy
report shows truncated history.
Only a suffix within that expanded byte budget is decoded for export; the report
contains normal JSON with the original values and timestamps. It does not upload anything,
write additional history files, trigger extra Bluetooth scans or change tracking.
Sampling timestamps never refresh the underlying BLE observations. Very brief
events between completed batches can be missed. Current full Bermuda sensors
and RSSI adverts remain in the live snapshot, rather than being polled again for
each history sample. Use a recording below for longer sessions and measured
known-position accuracy tests; its controls are independent of recent history.

Open **BPS → Debugging → Diagnostic recording**, click **Load trackers / refresh**,
choose an original Bermuda tracker or an enabled dog group, and start a 5, 10,
or 30 minute recording. A group records its constituent beacons as well as the
fused result. Membership is fixed at recording start: editing a group's beacon
list does not switch the session's subjects. Start a new recording to capture
the updated membership. Its original tags continue recording if the group or Outdoor
Tracking is disabled during the session, allowing comparisons. Recording works
with Outdoor Tracking enabled or disabled.
It never applies corrections or changes tracking, layout, or calibration.

For useful accuracy evidence:

1. Save the receiver positions, map scale, and environment polygons first.
2. Keep the actual collar still at a measured location. Use **Place known
   position on map**, then click or tap its actual location. BPS records the
   marker directly and converts the point to metres. Manual X/Y entry remains
   under **Enter coordinates manually (optional)**. Leave it there for 30–60 seconds.
3. Click **Clear known position before moving**. Repeat at several locations:
   open yard, near the metal shop, behind a building, and among trees. Add notes
   for collar orientation, doors, weather, or an observed jump. Walking without
   a known-position marker still records useful availability and route data.
4. Stop and **Download recording**. Attach `bps-diagnostics.json` when asking
   for a diagnosis or improvements. Include what looked wrong and when.

The authenticated export includes raw Bermuda distance states and units,
normalised/corrected ranges, reading timestamps/ages, missing/stale/invalid
readings, receiver heights and corrections, tracker power trims, original and
group fixes, pre-filter coordinates, exact published solver radii, outdoor
weights/classifications/reflection flags, calibration results/state/pair counts,
offline receivers, notes, and known-position intervals. Configuration versions
are retained when geometry or calibration changes during recording. Map images,
icons, HA tokens, and unrelated entity states are not included. Sensor snapshots
and previously published fixes keep separate timestamps: a poll does not claim
to be an atomic solve or a BLE/RSSI packet capture.

Capture is **off by default** and adds no sampling task until started. Samples
are taken about every two seconds, with limits of 30 minutes, 16 MiB of encoded
data, 128 receiver placements, and 16 constituent beacons (API: up to eight
selected tracker keys). Limits or failures stop recording while preserving
previous frames. Data stays in memory, survives a BPS reload, and is lost on an
HA restart. Download before starting another recording, which replaces the old
one. **Clear recording** removes the buffered data. The file contains property
geometry, tracker identifiers, and location history; share it deliberately.

For an offline report, run on any machine with Python 3:

```sh
python3 tools/bps_diagnose.py bps-diagnostics.json --out diagnosis.json
```

The report shows receiver availability, known-position range bias, wrong-floor
fixes, raw versus filtered median/p95 error, and empirical uncertainty coverage.
Unchanged fixes/readings are deduplicated for error measurements. Cached/future
observations and fixes from before a known-position marker are excluded. A
group's timestamps are checked against its recorded original fixes. After a
layout/calibration context change, contributing measurements and receiver samples
must be observed at or after the first frame with that context, even if an older
reading was reused in a newly published solve. Without valid known-position
samples, accuracy metrics are `null`; availability still helps diagnose failures.
This evidence can guide receiver placement, height/scale corrections, path
weighting, or calibration work. Bias can also reflect wrong map geometry or
collar height, so the analyser does not automatically change calibration.

## Receiver auto-calibration

BLE distance estimates vary per receiver (antenna, enclosure, mounting, TX
power). This fork can measure and correct that automatically — the same idea as
ESPresense-companion's node calibration, but with zero manual configuration.

The receivers calibrate **each other**: every probe advertises an iBeacon, so
its siblings range it, and comparing those probe-to-probe distances against the
receivers' placed positions reveals each receiver's error.

### Prerequisite: make each probe advertise

Add one block to your ESPHome proxies. The whole fleet shares the UUID; make the
`minor` unique per probe (deriving it from the static IP's last octet needs no
per-device edits):

```yaml
esp32_ble_beacon:
  type: iBeacon
  uuid: fde3b150-2f64-43ba-aee9-867f75ee4a6f
  major: 1
  minor: ${ static_ip.split('.')[3] | int }
  min_interval: 500ms
  max_interval: 1000ms
```

Nothing needs to be set up in Bermuda — BPS reads the probe-to-probe
measurements through the `bermuda.dump_devices` service.

### Running it

In the panel's **Receiver Calibration** section, select a floor and start a run
(10 minutes is a good default). The result is a matrix: rows transmit, columns
receive; **blue cells measure short, red cells measure long**. Through-wall
pairs showing red is expected — walls only lengthen BLE estimates, and the fit
accounts for that by trusting each receiver's cleanest paths and the wall-free
difference between the two directions of every pair. Receivers flagged ⚠ got an
aggressive correction or had too few usable pairs (typically no line of sight to
any sibling) — verify their placement before applying.

![The Receiver Calibration tab: the auto-calibration switch and the full matrix — rows transmit, columns receive; blue measures short, red measures long](img/screenshots/panel-calibration-tab.png)

**Apply corrections** stores a per-receiver factor in `bpsdata.txt`, and the
backend multiplies every distance that receiver reports from then on. Because
Bermuda's path-loss model is exponential, this is exactly equivalent to a
per-scanner RSSI offset — and the result lists the equivalent Bermuda
"Calibration 2" `rssi_offset` per scanner if you'd rather calibrate at the
source. Corrections are **relative** (normalized so they never rescale all
distances at once); the absolute scale stays with Bermuda's own
`ref_power`/`attenuation`. **Reset corrections** removes them.

### Auto calibration

Toggle **Auto calibration** and it runs permanently: sampling every 30 seconds
into a rolling window and checking every 15 minutes for every floor. It retains
your saved corrections until there is enough independent evidence to update:

- At least four connected receivers, each with three bidirectional neighbours
  and ten distinct observations per link spanning at least four minutes.
- Recent observations from the last 30 minutes; cached adverts do not count
  again. Receiver placement/height/identity changes require fresh evidence.
- Separate earlier/later sampling periods must agree within 15%. Corrections
  reaching the 0.2 or 5.0 limits are held for manual review.
- The actual proposed update must improve relative receiver distance errors
  on the later observations, without worsening the error tail or hiding a
  significant regression for one reference transmitter.
- Accepted changes are limited to 10% per check, preserving the existing
  geometric mean. Unsupported receivers retain their corrections.

The Calibration status explains whether a change was applied, unchanged or
skipped. Validation removes each reference beacon's common transmit-power
offset; it measures receiver consistency, **not dog position accuracy**. Stable
walls/reflections can still bias BLE, so use the marked-location tracking test
to check accuracy on your property. If a compatible marked Diagnostics recording
is available, auto mode also replays it against the **current saved corrections**
and vetoes updates that worsen measured beacon tracking. An insufficient or
outdated recording does not establish tracking improvement; fresh reference
checks still apply. Manual Apply remains available.

The toggle and corrections use Home Assistant's BPS layout storage, while the
latest solve and rolling sample window use its separate calibration storage.
Both survive restart, and existing corrections stay active. Saved raw samples
retain the receiver identity and geometry that produced them. Changed receivers
lose their affected samples; legacy windows without that evidence are discarded
when auto mode resumes. Automatic updates wait for new independent observations
after restart or re-enabling the toggle; restored samples alone cannot trigger
an automatic change.

## Kalman position smoothing

Published positions used to be smoothed with a fixed 3-sample moving average —
every fix weighted equally, so the map always trailed a walking person by the
same lag, still or moving. That average is replaced by a **constant-velocity
Kalman filter** (the same family of filtering ESPresense and other BLE
positioning projects apply to their signals, applied here at the position
level, since Bermuda already smooths the distances BPS reads):

- The filter carries a velocity estimate, so while you walk it **predicts along
  your motion** instead of dragging behind the average of old fixes — and while
  you're still it trusts its accumulated estimate and **damps jitter harder**
  than a 3-sample mean ever could.
- Its noise model is defined in **metres** and converted through each floor's
  scale, so smoothing behaves identically on floor plans of any resolution.
- The state resets whenever the tracker changes floors, goes out of range, or
  is pruned — no ghost velocity carrying over from before an absence.

The spike gate feeding the solver got smarter too: a receiver whose distance
jumped since the last update used to be **discarded outright** (a hard 50%
cut-off), which could starve the solver below the three receivers it needs —
precisely while you were walking, when every distance legitimately changes.
Spiky readings are now **down-weighted instead of dropped**: the solver keeps
every receiver, trusting sudden jumps proportionally less.

## Trilateration visualization

During tracking, a **Distance circles** toggle draws each receiver's measured
distance as a circle around it — the tracked device sits where the circles
intersect, which makes the trilateration (and any mis-calibrated receiver)
visible at a glance.

- Each receiver's **icon takes the color of its circle**, so you can tell which
  circle belongs to which receiver even when they overlap.
- Receiver distance labels and live receiver/beacon readings default to **metres**.
  Choose **View → Distances → Feet (ft)** to show feet instead. The choice is saved
  in your browser and is independent of the grid. BLE, map and difference labels
  use the same unit; stored ranges and tracking calculations remain in metres.
- The circles and distances are the **exact radii the solver used**, including
  any calibration corrections — not a separate estimate.

![Distance circles during tracking: each receiver's circle and distance pill in its own color](img/screenshots/distance-circles.png)

## Trace path

A second tracking toggle, **Trace path**, draws the route the tracked device
has taken since the session started — handy for judging how stable and
responsive the positioning really is (does the path hug the hallway, or
zig-zag through walls?).

- The path **fades with age**: the newest stretch is brightest, so the
  direction of travel reads at a glance. A dot marks where the session began.
- It draws **on top of everything** — distance circles included — so it stays
  visible with both debugging overlays on.
- Fixes are recorded for the whole session even while the toggle is off, so
  flipping it on mid-session shows the full route so far. Starting a new
  session clears the previous trace.
- Only fixes belonging to the floor on screen are drawn; a stretch spent on
  another floor breaks the line instead of connecting through it.

Like Distance circles, the toggle appears only during an active tracking
session, is **off by default**, and remembers its state.

It makes the value of clean distance data obvious. Below is the **same ankle
beacon** tracked at once on Bermuda's **unfiltered** vs **filtered** distance:
the unfiltered feed (`…_unfiltered`, centre) smears into a jittering tangle
that never settles, while the filtered feed (lower-right) holds a stable,
accurate fix — a stark reminder to track the filtered distance, and to keep
receivers well calibrated (see [Receiver distances](#receiver-distances)).

![The same ankle beacon tracked on unfiltered vs filtered Bermuda distance: the unfiltered trace is a chaotic tangle in the centre of the floor while the filtered position is a single stable fix at lower-right](img/screenshots/filtered_unfiltered_difference.png)

## Position history

Trace path only knows the tab you have open. **Position history** is the
recorded version: BPS keeps every fix it publishes, so you can come back hours
or days later and ask *where was this device at 3 pm?*

The scrubber sits **under the map**, shown by default — the **History** toggle
in the Tracking column hides it (and its trail) when it is in the way:

- **Device** and **how far back** to load, then drag the **slider** to move
  through the recording. The trail is solid up to the marker and a faint dashed
  ghost beyond it, so the moment you are looking at is unmistakable.
- The **room band** under the slider shows which room the device was in across
  the whole window, in each zone's own map colour. Rooms it was never in take no
  space, so a glance answers "when was it in the kitchen?" — hover to read a
  moment off, click to jump there. A stretch where nothing was recorded is drawn
  as a hole and reads as *not recorded* rather than guessing the last room.
- **Click a device** — in the tracked-device list, or its beacon on the map —
  and the scrubber follows it, so the trail on screen belongs to the device you
  just clicked. It works the other way too: picking a device in the scrubber
  highlights it in the list.
- The **time picker** jumps straight to a moment and reloads the window
  *centred* on it — the point of it is to see the movement **around** that time,
  not just the instant.
- **▶** replays forward on its own at 1× to 600×; **Live** jumps back to now and
  keeps following.
- Off-floor stretches are excluded and the status line says so, exactly like
  Trace path — the coordinates are real, they just aren't for the map on screen.

**How long is kept** is set by *Position history* in the Tracking column
(off, 1 hour … 7 days; 6 hours by default), and **Clear** forgets everything
immediately.

Some deliberate choices worth knowing:

- The record is **BPS's own**, under `config/.storage/bps_history/`, not the
  Home Assistant recorder. The recorder purges in whole days for the whole
  database, which cannot express "keep six hours of this"; and at roughly one
  fix per second per device it would add tens of megabytes a day to your
  database for data only this map can use.
- Positions are stored in **metres on their floor**, not pixels. Re-export a
  floor plan at a different resolution and the past still lands where it
  actually happened.
- It is **not** in `www/`, so it is never served to anyone who guesses a URL.
- Points are only kept when the device actually moved (or every 30 s as a
  heartbeat), so a phone sitting on a table costs about 120 points an hour, not
  3600.
- Breaks are recorded as breaks: a floor change, a restart, or a device that
  went missing for a while starts a new line instead of drawing a straight
  segment across the gap.

## Receiver distances

The live-tracking **Distances** control defaults to **BLE + estimated**.
Dashed circles show corrected, height-adjusted BLE ranges. Solid circles show
the horizontal distance from each reporting receiver to the estimated beacon
position, or the combined position of a group. One estimated circle is drawn
per receiver location. These circles describe the estimated position; they do
not independently verify its accuracy. Walls, trees and fences affect the
position solver's trust rather than inventing a new range correction.
Select **BLE ranges** or **Estimated position** to see just one view. With
multiple devices shown, lines replace circles; select a beacon to isolate it.
Receiver icons become smaller on screen as you zoom in, with click targets scaled
to match. Hover a receiver in the sidebar to highlight its map icon in blue.
Tracking and history icons also shrink gently as you zoom in, including the main
group icon and its small member markers. Tracker click targets follow the visible
icon with a little extra room for selecting it.
Live-tracker and receiver-to-receiver labels default to metres. The **Distances**
selector under **View** changes BLE, map and difference labels to feet together,
independently of the grid. The selection persists in this browser.

Grouped positions also check proximity to stations that are confirmed online but
have no fresh distance for any member beacon. A group is not published within
3 metres of such a station: BPS selects a supported member fix within the motion
limit or retains a recent supported group fix with its original timestamp. If
neither is available, the group position becomes unknown rather than inventing a
new point. An unavailable result retains its private motion baseline and consumed
observations until expiry, including across empty/pruned member cycles, so cached
readings cannot bypass the jump limit. Offline
stations, unknown health, disabled/missing pair entities,
ambiguous identities or pairs, incomplete exports, invalid clocks, manually
ignored receivers and current raw packets awaiting filter acceptance do not create
exclusions. The check uses Bermuda's direct
scanner/packet data when available and recent proven liveness for older versions.
Diagnostics show the rejected point, affected stations and the chosen action;
full reports retain the reason even when the group position is unknown.
The **Δ** value is BLE distance minus the comparison distance: positive means
the range reads farther, negative means closer. Live tracking compares against
the estimated beacon/group position, so its disagreement does not prove a bad
receiver. Receiver pairs compare against placed map positions. Moved pairs are
marked for recalibration instead of showing a fresh calibration error.

A **Receiver distances** toggle in the Tracking column draws a line between
every pair of receivers that measure each other, straight on the floor plan.
**Hover a line (or a receiver)** to read a pill with **`measured (real)`** — the
distance the receivers measure between themselves (after calibration
corrections) next to the true map distance between their placed positions. The
pills stay hidden until you hover so a dense floor's colour map stays readable;
the lines themselves are the at-a-glance signal. While you hover, every **other**
line dims to 10% so the one path (a hovered line, or all of a hovered receiver's
links) stands out of the mesh.

- Lines take the **calibration table's colour code**: green measures
  accurately, red measures long, blue measures short — a mis-behaving receiver
  stands out at a glance. A two-way link is coloured by its **worse
  direction**, so a receiver that only transmits badly can't average itself
  green. A **legend** overlaid on the map's top-left spells the gradient out.
- A **grey dashed line** means one of its receivers was moved after the last
  solve: the old judgement would be meaningless over the new geometry, so the
  pill switches to the live map distance and asks for a recalibration instead.
- A **Closest selector** next to the toggle limits how many lines each
  receiver contributes (its 1–5 nearest neighbours by map distance, or all
  links) — on a dense floor the full mesh is a lot of lines.
- A **colour selector** filters by calibration result: show only the accurate
  (green), too-short (blue), or too-long (red) links, or every off-colour one
  (red **and** blue together) to see just the receivers that need attention.
- A **distance selector** switches the detected distance between **Calibrated**
  (after the per-receiver correction — the residual error) and **Raw** (the
  uncorrected reading — the sensor's own error). It drives both the pill value
  and the line colour, so flipping it shows exactly what calibration is doing:
  a link that's red raw and green calibrated is one the correction fixed.
- **Click a receiver** to declutter: only that receiver and the lines to the
  receivers it exchanges measurements with stay visible. Click a neighbour to
  move the focus there; click the focused receiver again (or empty space) to
  show everything.
- **Click a line or its distance pill** to isolate that single link — it's
  drawn highlighted and every other line is hidden, so you can read one pair
  without the surrounding mesh. Click it again, or an empty spot, to show all.
- The values come from the **latest calibration solve** for the floor (run one
  from the Calibration tab, or leave auto calibration on to keep them fresh);
  distances use the **Distances** display unit (metres by default, optionally feet), and the pills stay a fixed
  on-screen size while you zoom, like every other distance pill.
- Unlike the two toggles above it needs **no active tracking session**; it is
  off by default and remembers its state.

## Receiver mount heights

BLE distances are **slant ranges** — the straight line through the air — but
the map is flat. That mismatch costs accuracy twice:

- **In calibration:** two receivers 3 m apart on the map, one on a shelf at
  0.3 m and one on the ceiling at 2.2 m, are really **3.55 m** apart. Judged
  against the flat 3 m, that pair reads "18% long" and the fit bakes the
  phantom error into the receivers' corrections — shrinking **all** their
  distances during tracking.
- **In tracking:** a ceiling probe at 2.5 m reading 1.6 m to the person right
  below it is really ~0.6 m away horizontally (with the beacon carried at
  ~1 m). The inflated circle drags the fix toward nowhere — and it's worst on
  the **nearest** receivers, exactly the ones the solver trusts most.

Setting a receiver's **mount height** fixes both. Enter it when placing the
receiver, or later via the **ruler button on its sidebar row** (the current
value shows as a badge; leave it empty to keep the old flat behaviour):

- Calibration judges each pair against the **true 3D distance** — heights
  apply when **both** receivers in a pair have one. The Receiver-distances
  overlay uses the same 3D truth, so changing a height flags its links to
  other height-set receivers grey ("recalibrate") just like moving the
  receiver would.
- During tracking the vertical leg is removed from every reading
  (`horizontal = √(slant² − Δz²)`) before trilateration, assuming trackers are
  carried ~1 m above the floor (override with a top-level `"tracker_height"`
  in `bpsdata.txt`, 0–5 m — e.g. `0.3` if you mostly track a pet; values
  outside that range fall back to the 1 m default).
- The **floor election is untouched** — it still compares the calibrated
  slant ranges, because "which receiver is nearest" must be judged before any
  floor-specific geometry can be assumed.
- Alongside this, the solver's inverse-square distance weighting now caps the
  influence of readings **under 0.5 m** (they are all equally "right here"):
  previously a spuriously tiny reading could single-handedly own the fix by
  a million-fold weight. This applies to every setup, heights or not.

**Recalibrate after setting or changing heights**: existing corrections were
learned against the flat distances and would double-correct otherwise. (The
panel reminds you, and blocks a calibration Apply while unsaved layout edits
are pending.)

## Floor election by hypothesis competition

Which floor a tracker is on used to be decided by **one number**: the floor
of the single receiver reporting the smallest distance. BLE passes straight
through ceilings, so one noisy reading from the floor above could steal the
tracker for a cycle — the kitchen ↔ bedroom flapping of
[#94](https://github.com/maxi1134/BPS-improved/issues/94).

The election is now a **competition between floors**, each judged on how
well it explains *all* of its receivers (the way ESPresense scores its
per-floor scenarios) instead of on a single loudest reading:

- Each cycle, the nearest floors that have **at least three receivers
  hearing the tracker** are each solved (the incumbent floor always defends
  its title when it can solve), and each fit is scored by how well the
  position agrees with **every reporting receiver on that floor** (weighted
  residual, in metres, corrected for receiver count) plus how many receivers
  corroborate it. A through-ceiling reading fits one receiver and
  contradicts the rest — it scores poorly.
- Scores feed **smoothed per-floor probabilities**. A challenger must lead
  the incumbent for **several consecutive cycles** before the floor
  switches (~3 s when you really change floors), and a cycle where the
  incumbent floor briefly drops below three receivers simply **holds the
  last position** instead of handing the tracker to whoever else was
  solvable that instant. A single blip no longer flaps the floor, the
  published zone, or the position filter.
- The probabilities are published per tracker (`floors` in
  `/api/bps/cords`), so "why did it pick this floor" is now inspectable.
- Bonus: a tracker heard by too few receivers on the nearest floor but by
  three or more on another now gets a position instead of none.

## No-go zones

Some spots on an upper floor are physically impossible: the upper footprint
of a **double-height foyer or great room open to the floor below**. Nothing
can stand there — but the downstairs receivers hear a beacon in that shared
air just fine, so the upper floor sometimes "wins" it and the tracker hovers
in mid-air over the void
([#60](https://github.com/maxi1134/BPS-improved/issues/60)).

Mark such a zone **no-go** with the no-entry button on its row in the Zones &
Receivers sidebar. It draws as **grey hatched dead space** on the map, and in
tracking it:

- **Down-weights the floor whose fit lands in it.** Because the floor
  election is now a [competition](#floor-election-by-hypothesis-competition),
  a no-go hit just makes that floor score poorly — so the floor where the
  same spot is a real room (the one open below) wins on its merits. No
  hard-coded override, and it rides the same anti-flap smoothing.
- **Never strands a tracker.** If the no-go floor is the *only* one that can
  solve (nobody downstairs hears the beacon), it still gets a position — the
  point is just **snapped out** of the dead space to the nearest real room,
  and the zone sensors never report the no-go zone.

Marking a zone no-go changes only tracking; it doesn't need a recalibration.

---

## Receivers on the map card

The Lovelace map card can now draw your receivers (bluetooth proxies), colored
by whether they're working:

```yaml
type: custom:bps-map-card
floor: first
entities:
  - sensor.eriks_iphone_16
show_receivers: true
show_receiver_labels: true   # optional: print the receiver name next to the icon
scale_receiver_icon: 100     # optional: receiver icon size (defaults to scale_icon)
scale_receiver_labels: 75    # optional: receiver label size (defaults to scale_labels)
receiver_status:             # optional: explicit status entity per receiver
  nsp_kitchen: binary_sensor.nsp_kitchen_status
```

![The map card with show_receivers: each proxy drawn as a beacon icon — black where it's working, red where it's offline — alongside the tracked devices](img/screenshots/lovelace-card.png)

The beacon icon is drawn **black when the receiver is working** and **red when
it is offline/unavailable**. The decision is made per receiver, first match
wins:

1. **`receiver_status` mapping** (if given): the mapped entity decides — an
   offline-like state (`off`, `none`, `false`, `not_home`, `offline`, or
   `disconnected`) shows red; missing, `unknown`, `unavailable` or empty states
   show Unknown. Other states show online. Any entity of the device works
   (e.g. an uptime sensor). Map a receiver
   to `false` (or `heuristic`) to skip tiers 2–4 and force the distance
   heuristic.
2. **Bermuda scanner liveness** (automatic): the card asks Bermuda
   (`bermuda.dump_devices`) and resolves proven scanner identities and aliases. A
   receiver is working while its scanner heard *any* advertisement within
   `receiver_timeout` seconds (default 30, min 10). This is the strongest tier —
   it catches a proxy whose BLE scanning died while its network stayed up.
3. **`binary_sensor.<receiver>_status`** with device class `connectivity` — the
   conventional ESPHome `status` sensor. Unknown or unavailable automatic status
   falls through to the following tiers.
4. **Device availability** (automatic): the HA device whose name matches the
   receiver is online while any of its entities isn't `unavailable`. A
   connectivity-class entity of that device is authoritative.
5. **Bermuda distance sensors** (fallback): a fresh, enabled, filtered reading
   proves the receiver is online. Missing or stale contact leaves it Unknown;
   it does not prove that the scanner is offline.

Tiers 2–4 need no configuration and match by the receiver name you used in the
panel (normally the proxy's HA device name), including uniquely proven aliases.
Conflicting or unavailable saved scanner identities remain Unknown until matched.
The card refreshes Bermuda identity evidence while open. If that authenticated
inventory is unavailable, automatic status remains Unknown until it can be checked.
If a receiver shows red while the
device is online, map it explicitly in `receiver_status`.

BPS automatically alerts when a **placed, matched receiver has sent no BLE data
for three hours**. A warning appears under Zones & Receivers in the BPS web page
and in Home Assistant's persistent notifications. It clears when reception
resumes. One notification lists all affected receivers; duplicate placements or
old/current aliases of the same scanner count once. Tracking does not need to
be started, and the dogs do not need to be nearby.

The silence timer prefers Home Assistant's Bluetooth received-packet timestamps,
falling back to Bermuda's scanner timing on older installations. Reception from
other devices counts; hearing a receiver's transmitted beacon at a different
station does not reset its HA reception time. Scanner startup and watchdog clocks
also cannot clear an existing alert. A live network connection alone
does not reset the timer. Monitoring
requires a known scanner or previously established timing; unmatched or ambiguous
receivers and installations exposing only per-tracker distances cannot establish
scanner silence. Newly registered scanners without a first packet get a full
three-hour grace period. Match unknown receivers first or check Bermuda's scanner data.
Previously proven bindings retain their timers through a Bermuda API or scanner
inventory outage while the same placement remains saved, including after restart.
Removing or rematching the placement discards its old timer. Activity times are
stored locally every five minutes, at alert/recovery transitions and on graceful
shutdown. An abrupt stop can lose up to five minutes of recent activity until
fresh source timestamps reconcile it. Full diagnostics include the alert state;
storage failures also appear in the BPS warning.

The full card guide (all options, per-floor behavior, labels/icons/zones,
troubleshooting) is in the [upstream wiki](https://github.com/Hogster/BPS/wiki/Lovelace-map-card).

---

## Feedback & contributions

Issues and pull requests for these additions are welcome on
[maxi1134/BPS-improved](https://github.com/maxi1134/BPS-improved). For the core integration and
general BPS discussion, see [Hogster/BPS](https://github.com/Hogster/BPS) and
the [Home Assistant Community thread](https://community.home-assistant.io/t/bps-the-indoor-precise-tracking-system/843429).

This is teamwork on top of two great projects — [Bermuda](https://github.com/agittins/bermuda)
by [@agittins](https://github.com/agittins) and [BPS](https://github.com/Hogster/BPS)
by [@Hogster](https://github.com/Hogster). Improving Bermuda's precision and
stability benefits BPS directly.

### Test proposed calibration against actual tracking

After solving receiver calibration, use **Calibration → Test tracking with corrections**.
First record **Diagnostics** while the tracker stays at a measured, marked position,
clear the position marker **before moving**, then mark a second measured position.
A group recording tests its member beacons. Stop the recording when finished.

The test replays the same observations with recorded versus proposed receiver
corrections and reports median and 95th-percentile position errors in metres.
It ignores duplicate polls, stale/future observations, unknown distance units,
and recordings whose floor geometry differs from the current floor. It samples
at most 128 distinct beacon observations spread across the recording. At least
five paired fixes at each measured location and two locations per tested beacon
are required before claiming improvement, including group members that supplied
no usable readings at any stop. Missing readings or replay truncation
at a marked stop leave an explicit coverage gap. Median and p95 must improve
for every tested beacon by at least 0.25 m or 10%, whichever is larger,
without a measured-location regression or additional candidate solve failures.
Otherwise it reports worse or
inconclusive. The result names the candidate solve time.

This is a read-only raw-fix comparison using the live solver, height projection,
nearby range trust when Outdoor tracking is enabled, and obstruction weights.
It omits temporal jump weights, Kalman smoothing,
group fusion, floor election and zone snapping, so field tracking can still
differ. It does not apply corrections or suspend auto calibration; auto mode
continues checking for accepted updates every 15 minutes. For testing before application,
use a manual calibration run with auto mode off.

If the test cannot start, its error message explains the missing prerequisite,
such as recording Diagnostics or solving calibration for the selected floor.
The matrix's predicted error measures the fitted receiver/transmitter distance
model; it is not a measurement of tracker position accuracy. Use marked-location
recordings to assess tracking. A recording made after applying corrections uses
those corrections as its baseline, so it cannot establish the improvement over
the previous settings.
