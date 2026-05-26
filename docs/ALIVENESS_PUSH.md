# THE ALIVENESS PUSH

**Branch:** `rhubarb/aliveness-push`
**Started:** May 25 2026
**Status:** Phases A-H code/test complete - aliveness push closed
**Scope:** Open-ended (no time cap)
**North star for all agents:** this document supersedes `IMPROVEMENT_PLAN.md` and `NEXT_PUSH.md` for active work.

---

## Vision

Dead Drift already has the bones: physics, NPCs, Bax, corridors, landing, meta-progression. This push is about making the world feel **lived in.** Every system gets the same treatment: it should reflect that there are other people in this universe, the player has a history, and the choices they make echo across runs.

The signature test for every item in this push: *does it make a returning player notice something they wouldn't have caught the first time?* If yes, it ships. If no, it's polish for polish's sake and we cut it.

**Theme keyword:** *witnessed*. The player should feel witnessed by the world — by Gary, by Bax, by the Union scanner, by the corridor lore. The universe notices them. That's what makes a run feel real.

---

## Sequence Strategy

**Bugs first, then features. Strict sequential, no jumping around.**

Land a clean baseline before stacking new systems on top. The eight phases below run in strict order — A finishes before B starts, B finishes before C, all the way through H. Within a phase, items can be batched, but the phase itself doesn't open until the prior closes. This is a deliberate choice to put real heart into each area instead of context-switching across the board.

**Post-C trust cleanup (May 25 2026):** Before opening Phase D, land the small current-main trust patch for terminal activation lifecycle, first-visible-terminal NLTK bootstrap, full SCANNING parity across the expanded NPC roster, and cargo-specific dialogue for the newer NPCs.

| Phase | Theme | Order |
|-------|-------|-------|
| A | Foundation: cursor merge + critical bugs | 1 |
| B | NPC schema overhaul + new characters | 2 |
| C | Gameplay mechanics | 3 |
| D | Graphics & visual feedback | 4 |
| E | Story & world | 5 |
| F | Bax depth | 6 |
| G | Landing & corridor | 7 |
| H | Audio & soundtrack | 8 |

---

## Phase A — Foundation (Bugs + Cursor Sync)

### A.1 Merge cursor branches into main — [x]
Bring `cursor/playtest-doc-updates-e5ad`, `cursor/improvement-plan-spec-52e5`, `cursor/soundtrack-master-plan-c565`, and `cursor/improvement-plan-doc-update-e5ad` into `main` so the cursor-only playtest findings + soundtrack plan are the new shared baseline. Resolve doc conflicts in favor of the most recent factual content; my Phase 1/2 status work and the cursor branch design locks should both survive.

### A.2 Shroom control inversion (Phase 0.6) — [x]
Ch.2 cargo periodic control inversion not firing in play. Reproduce, trace `cargo.update` → `controls_inverted` → `_read_input`, confirm overlay + Bax line. See cursor branch 0.6 spec.

### A.3 Barge intercept = Gary / Union only (Phase 0.7) — [x]
`run_manager.open_barge_terminal()` randomly assigns pirate/synthetic/insurance — wrong. Lock to Gary (or the new Union reps in B.6). Move pirate/DJ/fence to non-barge comm channels.

### A.4 Dock visuals = Union Local 404 + Gary (Phase 0.8) — [x]
Landing Beat 2 dock master = Gary (or chapter-appropriate Union contact). Union amber palette, Local 404 signage, repo bay markers in background.

### A.5 Non-Union NPCs get distinct ship hulls (Phase 0.9) — [x]
Pirates / Marrow / Kress / Sandra need their own in-flight silhouettes — not repo barges, not the courier wedge. Currently they're terminal-only.

### A.6 Ch.3 Paperwork corridor broken (Phase 0.10) — [x]
Clerk dialog modal + no pause in DELIVERY locks input. Repro and fix per cursor branch spec.

### A.7 Harpoon visibility audit — [x]
Player has never seen a harpoon in play. Audit `physics/tether.py` render path; confirm projectile + tether line thickness/contrast; add muzzle flash on barge; verify AIM warning beam is visible.

### A.8 Barge slowdown on bullet hit — [x]
`RepoBarge.take_hit()` — apply brief velocity damp or speed clamp on each non-disruption hit so player can land follow-up shots. Currently hits don't slow them.

### A.9 Cockpit portrait glow verification (Epic 7.1) — [x]
Doc claims healthy/warning/critical/panic glow tiers shipped, but flagged suspect by audit. Play-verify all 4 tiers visible; fix if not.

### A.10 NLTK lazy bootstrap (Epic 1.10) — [x]
Move startup NLTK download to first-terminal-open trigger. Splash overlay + Bax line during wait. Boot to main menu instantly.

---

## Phase B — NPC Foundation

### B.1 NPC keyword/bribe schema — [x]
Standardize every NPC:
- **Keywords:** minimum 15 accepted pickup words per NPC
- **Bribes:** consistent `BRIBE [X cr]` format (no vague verbs)
- **Exploits:** comparable count and difficulty across NPCs
- Build a single audit table in `docs/NPC_SCHEMA.md` showing current vs target

### B.2 Universal cheat code easter egg — [x]
`fuck off` (case-insensitive) works on every NPC as guaranteed pass/escape. **Easter egg only:** never advertised in keyword hints, tutorial, README, docs, or in-game text. Players discover organically.

### B.3 Felix expansion — [x]
Add to 15+ keyword baseline. `gossip` either works or is removed from any hint. Re-audit exploits.

### B.4 Krellborn rework — [x]
Scarier tone. Keyword audit to 15+ baseline. Distinct pirate voice character — currently doesn't land as a threat.

### B.5 Dray rework — [x]
- New portrait (current one is weak)
- Expanded lore/background
- `gripe` either works or is removed
- `bribed` → `BRIBE [X cr]` standardized format
- Push to 15+ keywords

### B.6 Two new Union barge riders — [x]
Replace Gary monoculture in late sectors:
- **Idealist Union Rep** — true-believer, quotes Union charter unironically, talks "shared prosperity" while clamping your hull. Earnest, irritating to negotiate with.
- **Corrupt Union Rep** — crooked, organized crime ties, takes bribes but might rob you anyway. Different cynicism from Gary's.

Each needs: portrait, dialogue tree, 15+ keywords, exploits, bribe paths.

### B.7 NPC cross-references — [x]
Characters mention each other in dialogue. Marrow plays unauthorized Gary training videos on her pirate station. Kress mutters about Sandra's "perfect record." Builds a web through casual mention.

### B.8 Bribe negotiation mini-game — [x]
Bribes become 2–3 turn negotiations. Cheap NPCs accept low. Greedy ones counter-offer. Some refuse in character (*"I don't take bribes from Union men"* / *"…add another zero"*).

---

## Phase C — Gameplay Mechanics

### C.1 Speed-scaled collision damage — [x]
Impact damage multiplies with relative velocity at moment of collision. Rewards speed management near obstacles; punishes throttle-mashing.
**Shipped:** `ship/ship.py` `take_damage()` scales `_IMPACT_SOURCES` by excess speed above `COLLISION_SPEED_BASE`.

### C.2 Slingshot chains — [x]
Successive slingshots within ~3s stack a multiplier (1.0× → 1.5× → 2.0× → 2.5×). Skilled players chain wells. High skill ceiling on existing mechanic.
**Shipped:** `run_manager._on_slingshot()` chain window + credit multiplier; HUD floater via existing `EVT_SLINGSHOT`.

### C.3 Sector escalation timer — [x]
Every 30s in a sector, something escalates: another barge spawns, gravity wells intensify, scanner pings more often. Visible escalation cue. Forces forward momentum.
**Shipped:** `_apply_sector_escalation()` — odd levels spawn barge, even levels bump well mass; Bax line + `EVT_SCAN_PING`.

### C.4 Gravity well orbital bonus — [x]
Orbit a well at the right velocity band for 3+ seconds → automatic slingshot multiplier. Rewards precision flying over brute force.
**Shipped:** `_check_orbital_bonus()` — 120–220 px/s band inside sling range for 3s → +1200 cr orbit payout.

### C.5 Barge detection cone — [x]
Visible amber sweep cone in `PATROL` state showing barge FOV. Functional (telegraphs detection range) and atmospheric.
**Shipped:** `vector_renderer._draw_barge_patrol_cone()` — 55° cone, 280 px, pulsing amber fill.

### C.6 Debt timer with teeth — [x]
Debt should *threaten*, not just tick. Every 500cr milestone closes off a skip option, adds a penalty event, or triggers a Bax line. Pick the cheapest version that lands.
**Shipped:** `_check_debt_recovered_milestones()` — Bax line every 500 cr recovered; even milestones add +1s sector timer pressure.

### C.7 Cargo damage as cumulative penalty — [x]
Every hit damages cargo by a percentage; on delivery, paid only for % surviving. Creates "deliver clean vs fast" tradeoff.
**Shipped:** `delivery_sequence._compute_result()` scales delivery bonus by cargo integrity; result card shows integrity %.

---

## Phase D — Graphics & Visual Feedback

### D.1 Progressive hull damage on ship sprite — [x]
60% → cracks. 30% → sparks venting from thruster nozzle. 10% → broken antenna, atmosphere leak particles. Hull state readable at a glance without HUD.
**Shipped:** `vector_renderer._draw_ship_damage_overlays()` adds scorch marks, blown panels, sparks, broken antenna, and atmosphere leak particles on low hull.

### D.2 Barge spotlight cone — [x]
Repo barge in PATROL casts swinging amber light cone. Atmospheric + functional (telegraphs C.5 detection range).
**Shipped:** `vector_renderer._draw_barge_patrol_cone()` upgraded from faint fill to layered amber spotlight with rim, spokes, and range arcs.

### D.3 Velocity chromatic aberration — [x]
Subtle RGB split on screen edges at high speed; obvious at overdrive. Reinforces physical sensation of going too fast.
**Shipped:** `vector_renderer._draw_velocity_chromatic_aberration()` adds red/cyan edge splits, speed streaks, and ship-adjacent RGB ghosting above the high-speed threshold.

### D.4 Cockpit viewport cracks — [x]
Heavy hits crack the cockpit window itself. Cracks expand with damage; repaired on next dock. Literal HP indicator framing player view.
**Shipped:** `vector_renderer._draw_viewport_cracks()` adds edge cracks below 62% hull, branching damage below 32%, and critical flicker/leak particles below 12%.

### D.5 Per-theme skyboxes — [x]
Each procedural sector theme gets a distinct background. Wreckage Belt = hull debris parallax. Frozen Trail = ice crystals. Flare Corridor = solar flares. Currently all sectors visually blur together.
**Shipped:** `EVT_SECTOR_START` now carries first-sector theme data; `vector_renderer._draw_theme_skybox()` renders theme-specific background accents for flare, frozen, mine, toll/compliance, junk, wreckage, and industrial sectors.

### D.6 Scan pulse render — [x]
`EVT_SCAN_PING` already fires — wire renderer. Expanding ring from off-screen point; if it touches you, brief UI ack: `[UNION PASSIVE SCAN — IDENTITY LOGGED]`.
**Shipped:** scan rings now detect ship contact and display `UNION PASSIVE SCAN // IDENTITY LOGGED` once the ring reaches the courier.

### D.7 Alien sighting render — [x]
`EVT_ALIEN_SIGHTING` already fires — wire renderer. Strange silhouette crosses sector at far edge. Bax has zero context: silence, or a single confused line. Builds intrigue across runs.
**Shipped:** renderer subscribes to `EVT_ALIEN_SIGHTING` and draws a brief screen-edge silhouette/glitch witness mark.

### D.8 Solar wind events — [x]
Random pulses visibly push everything in one direction for ~5s. Subtle handling effect. Bax: *"Brace — flare's pushin'."*
**Shipped:** random event pool and flare corridors can trigger `EVT_SOLAR_WIND`; wind applies a subtle impulse to ship/debris/canisters and draws directional streaks.

### D.9 Debris wake physics — [x]
Ship passing through debris field displaces chunks; they bounce off each other for a few seconds. Every run through a field looks different. Pure kinetic satisfaction.
**Shipped:** fast ship motion nudges nearby debris outward, carries some ship velocity into the rocks, and applies pairwise separation impulses among wake-affected chunks.

---

## Phase E — Story & World

### E.1 Gary and Sandra history — [x]
They were partners before Sandra became "gold standard." Gary resents her success. Sandra feels guilty. Fragments across Gary and Sandra terminal interactions + Bax gossip. Gives both characters texture beyond function.
**Shipped:** Gary has a Sandra path that reveals the Meridian-route incident and his resentment; Sandra has a Gary History path that admits guilt over becoming the Union's model courier after protecting Gary. SCANNING chips and dossier hints surface the threads without making them mandatory.

### E.2 The debt-trap reveal — [x]
Across runs, Bax progressively reveals that Nova Soma's interest rate is mathematically impossible to pay off. The system is built to perpetuate, not collect. Drip-feed via intercepted comms and Bax's darkening commentary. Cross-run state: tracked in `data/saves/lore_progress.json`.
**Shipped:** Bax advances a four-stage debt-trap reveal on run start. Persistence lives in the save-slot `MetaProgression.lore_progress` map rather than a global sidecar file, so separate campaigns do not contaminate each other.

### E.3 Kress owes you — [x]
After a player successfully exploits Kress in a terminal, on a future run he tips you off (scrambled comms, deniable) about a barge patrol route. No fanfare. Payoff for players who've stuck around.
**Shipped:** Winning Kress through Connie, Volkov, or regular-status paths sets a persistent "owes patrol tip" flag. A later run consumes it, sends a deniable Kress comm, and delays the next queued repo barge. The pending tip is checkpoint-safe.

### E.4 Local 404 internal schism — [x]
The new idealist (B.6) and corrupt (B.6) reps clash with each other. Play them right (specific keyword paths) → they pull each other off your case. Internal politics with mechanical consequence.
**Shipped:** Edmund and Vince now write persistent Local 404 schism state. Once both sides have been played, queued barges are removed, active barges retreat, and new barge spawns are suppressed briefly while the Union argues with itself.

### E.5 Persistent NPC death — [x]
First time you really screw an NPC, they're gone from your runs forever. Replaced by a colder slot or silent gap. Persistence layer in `data/saves/npc_state.json`.
**Shipped:** Marrow is the first irreversible proof-of-concept. Kress and the Union Dispatcher each have a Marrow betrayal path with explicit Bax warnings and a required confirmation turn. Once confirmed, `MetaProgression.npc_state` marks Marrow dead; future Marrow terminals map to `FREQUENCY LOST`, and Chapter 1 corridor Marrow lore becomes raid aftermath.

**First irreversible choice to ship: Marrow betrayal.** If the player gives up Marrow's broadcast location (a specific Union dispatcher dialogue path or a paid Kress sell-out), Marrow is gone from all future runs. Her pirate station shows as "FREQUENCY LOST" on the comms list. Any future Marrow-tagged corridor lore is replaced with raid aftermath. No undo.

Subsequent irreversible choices (Mira Voss left for dead, Dray sold out, etc.) get added in later passes — Marrow's the proof of concept for the persistence layer.

**Risk resolved:** Bax now warns before the irreversible choice fires, and both betrayal paths require an explicit confirmation turn.

---

## Phase F — Bax Depth

### F.1 Silence breaker — [x]
**Shipped:** `Bax.update()` tracks a `_silence_t` counter; after 20s with no priority event or contextual line, it draws from `_SILENCE_BREAKER` (twelve quiet observations, asides, and a "*low harmonica fragment, two notes, then nothin'*" stage direction). Resets on any successful `speak()`.

### F.2 Cargo opinions — [x]
**Shipped:** One-shot per cargo per run via `_CARGO_OPINIONS` keyed by class name. Fires inside `_on_sector_start` on the first sector of the run before the generic cargo-start line. Acoustic Archive, Shrooms, Sentient Paperwork, and Schrödinger VIP each have a take.

### F.3 Near-miss scaling commentary — [x]
**Shipped:** `_on_close_call(distance=…)` now tiers reaction by miss distance — `_NEAR_MISS_FAR` (>15px), `_NEAR_MISS_CLOSE` (5–15px), `_NEAR_MISS_DEADLY` (<5px). Deadly tier is near-silent ("…don't do that again."). Per-tier cooldowns prevent spamming.

### F.4 Bax's harmonica — [x]
**Shipped:** First time hull crosses below 10% per run, `_maybe_auto_harmonica` emits `EVT_BAX_HARMONICA` (for the audio side to wire up a procedural voice in Phase H.2) and Bax speaks a stage-direction line ("*Bax pulls a harmonica out of nowhere and plays four mournful notes.*"). One-shot per run.

### F.5 Bax learns the player — [x]
**Shipped:** `MetaProgression.player_style` counters bump on every terminal close based on the path keyword (`BRIBE`/`EXPLOIT`/`SYMPATHY`/`HOSTILE`/`PAID`). On run start, if a style has a clear lead, Bax queues a deferred line (~6s post-clone-count) from `_PLAYER_STYLE_LINES`. Persists across runs in the slot save.

### F.6 Run-count NPC recognition — [x]
**Shipped:** `MetaProgression.npc_encounters` increments on every `EVT_TERMINAL_OPEN`. `_NPC_RECOGNITION` for `gary`/`kress`/`sandra` has tier-3 and tier-10 lines keyed by `meta.clone_count`. Fires once per (npc, tier) so the recognition feels like quiet escalation, not nagging.

### F.7 Sector theme entry commentary — [x]
**Shipped:** `_THEME_OBSERVATIONS` covers all eight procedural themes (compliance, wreckage_belt, industrial_graveyard, junk_belt, mine_strip, frozen_trail, flare_corridor, toll_authority). `_on_sector_start(theme=…)` reads the kwarg and fires once per save via `MetaProgression.mark_theme_seen`.

---

## Phase G — Landing & Corridor

### G.1 Gary at the dock — [x]
**Shipped:** Beat 3 wind-down line bank now opens with two Gary-explicit references for chapter 1 — Bax flags Gary on the receiving window *before* the player taps through. Stacks with Epic 5.4's `_DOCK_CONTACT_BY_CHAPTER` (Gary is already the named receiving officer on the overlay).

### G.2 Dock Control radio clearance — [x]
**Shipped:** During approach (~1.6s in), `_DOCK_CONTROL_CLEARED` or `_DOCK_CONTROL_IRREGULARITY` fires through `EVT_DOCK_CONTROL`. Irregularity narrows the speed-dock green band by ~30% via instance-shadowed `_DOCK_ZONE_LO`/`_DOCK_ZONE_HI`. Caption renders with scanline jitter and a colour shift (blue cleared / red flagged).

### G.3 Cargo offload glimpse — [x]
**Shipped:** Beat 3 cutscene (t > 2.5s, ~2.3s window) renders two hi-vis dock workers walking the cargo across the bay. `_draw_cargo_silhouette` switches the silhouette by cargo class (vinyl crate / bio-canister / paper bundle / sealed VIP box). Reads in two seconds and grounds the delivery.

### G.4 Landing damage echo — [x]
**Shipped:** When `_land_hull_pct < 0.30`, `_draw_landing_damage_echo` overlays smoke plumes from the contact points, RNG-arc sparks, a flashing "STAND CLEAR — HULL UNSTABLE" warning, and dock crew silhouettes physically backing away from the pad over a 2.5s retreat.

### G.5 Per-chapter dock wind-down Bax — [x]
**Shipped:** `_DOCK_WIND_DOWN_BY_CHAPTER` keyed on chapter 1–4 with reflective two-line pools. Replaces the generic `_BAX_LAND_SMOOTH`/`_BAX_LAND_ROUGH` slot inside `_update_beat3` (falls back to legacy if no entry).

### G.6 Corridor lore rooms — [x]
**Shipped:** New `WallNote` element — passive lore beacon that triggers a Bax read-aloud and persists into Bax's Records via `EVT_LORE_FOUND`. One per chapter, placed in the dead zone of an existing room (rent invoice / Voss lab note / personhood petition / 1408 concierge note).

### G.7 NPC corridor shortcuts — [x]
**Shipped:** New `Shortcut` element — interactable wall panel cracked by a named NPC. `[E]` near it debits credits from the corridor stash and warps the player forward via `_try_use_shortcut`. Fires `EVT_CORRIDOR_SHORTCUT`. One per chapter: Kress (Ch.1, engine oil), Marrow (Ch.2, pinned flyer), Holt (Ch.3, pre-stamped 'CLEARED'), Concierge (Ch.4, staff door).

### G.8 Bax's corridor unease — [x]
**Shipped:** New `_CORRIDOR_UNEASE` pool — seven lines about the ship system being routed through station circuitry. `_on_corridor_run` picks the unease pool ~40% of the time instead of the standard coaching pool.

### G.9 Cargo-affects-corridor mutators — [x]
**Shipped:** New `delivery/corridor/mutators.py` with shared `CorridorMutator` base + three concrete mutators, factory `make_mutator(cargo)`, and Corridor-side hooks for `mutator.update(self, dt)` and `mutator.draw_overlay(surf, …)`.

- **Shrooms cargo (`EpistemologicalShrooms`):** `ShroomsMutator` — breathing magenta ceiling/floor lips, per-tile pulse line, soft full-screen haze. Ties the Ch.2 Mycorrhizal theming to any corridor where shrooms are the cargo.
- **Biohazard cargo (`SchrodingerVIP`, re-themed as quantum-decon):** `BiohazardMutator` — periodic decon flashes every 12–18s (~0.4s blow-out), amber pre-flash strobe, "DECON IN PROGRESS" stencil, Bax voices "Brace — automated decon."
- **Paperwork cargo (`SentientPaperwork`):** `PaperworkMutator` — misleading exit/drop-off arrows pinned to the ceiling, flickering and switching colour. Pure chrome (room geometry stays honest).

Acoustic Archive intentionally has no mutator — the vinyl run is the clean baseline so the other three read clearly against it.

### G.10 Corridor time-pressure variant — [x]
**Shipped:** Optional `time_pressure` flag on `make_corridor` (hardcore engages it automatically). Sets `corridor.pressure_kind`/`pressure_total`/`pressure_t`; HUD renders a top-bar timer that pulses faster as the clock drops. Expiry registers a hit and restarts at 40% budget so the threat keeps biting. Emits `EVT_CORRIDOR_PRESSURE` every frame. Per-chapter labels: ATMOSPHERE LEAK / MYCELIAL BLOOM / DOCK CLOSING / QUANTUM COLLAPSE.

---

## Phase H — Audio & Soundtrack

### H.1 Soundtrack implementation — [x]
**Shipped:** Music subtitle channel (`EVT_MUSIC_SUBTITLE`) and new `renderer/music_subtitle_renderer.py` — italic, bracketed, dim amber-grey lower-third, rate-limited (max one new line per 1.5s), with optional disable for streamers. All adaptive cues from SOUNDTRACK_PLAN §7.5.2 are wired through the bus: slingshot key-up, tether-snap release, barge motif arrival/drone/resolves, Bax hum (with title and `n/12` progress), decanting slide/printer beats, and radio-station banner. Audio responses for the previously-orphan F.4 / G.2 / G.7 / G.10 events now ship — see H.2 and `_on_dock_control` / `_on_corridor_shortcut` / `_on_corridor_pressure` (pulse cadence sharpens as `seconds_left` drops). The remaining recorded-stems work from the plan stays on the recorded-stems backlog — graceful degradation is already in place so every drop-in is an upgrade, never a blocker.

### H.2 Bax harmonica synth — [x]
**Shipped:** New `audio/synth.bax_panic_harmonica()` — 2.6s bluesy distress wail (A2 → Bb2 bend over the first 55%, then back; thin E2 drone underneath; 3.5% breath noise; soft-clip output). Built into `AudioManager._sfx["bax_panic_harp"]`. `EVT_BAX_HARMONICA` (F.4) triggers it on the harp channel at boosted volume, pushes the next idle lick to "panic" mood, and emits `[harmonica — distress wail]` subtitle.

### H.3 Per-chapter music verification — [x]
**Shipped:** Confirmed every `audio/chapter_{1..4}.py` module exposes the full contract — `HOME_KEY_ROOT`, `HOME_KEY_NAME`, `MODE`, `SIGNATURE_NAME`, `KIT_INFLECTION_DESC`, `CARGO_HOOK_DESC`, `signature_instrument()`, `kit_inflection()`, `cargo_alarm_callback()`, `STEM_GATES`. `AudioManager.load_chapter(n)` retunes the engine drones to each chapter root and applies the stem gates (Chapter 4 now correctly silences bass). Corridor signature loop (Epic 4.6) is verified per chapter with the new tests; chapter-4 silence-as-signature also covered.

### H.4 NPC voice expansion — [x]
**Shipped:** Edmund Marlowe (idealist tenor, clean formants, light vibrato) and Vince Brogan (corrupt gravel, lower fundamental, comm-static rasp) both get distinct `VoiceProfile` entries in `audio/voices.py`. While I was there, every recently-shipped NPC without a bespoke profile got one too: Mira Voss (high research-clarity), Dray (mid-baritone with sweep), Lost Frequency (heavy comm crush + wobble), Nova Soma Collections (corporate-flat), Nervous Fence (wobble-heavy mid), Cargo Inspector (mid-low procedural). `_SPEAKER_ALIASES` updated to route display labels through to the right keys.

---

## Out of Scope (deferred)

- Epic 8.4 — Hardcore mode (post-this-push)
- Daily/weekly seeded challenges (infrastructure exists, content design deferred)
- Steam release prep
- Tutorial overhaul (current tutorial framework holds)

---

## Execution Plan

**Branch strategy:** single branch `rhubarb/aliveness-push` off the post-A.1 main.

**Commit strategy:**
- One commit per logical item, message format: `aliveness(X.Y): <item>`
- Per-phase summary commit when the phase closes
- Push after each commit so the branch stays live

**Tracking:**
- This document holds the canonical checkbox state
- `WORKING_ON.md` gets a row when a phase starts, removed when it closes
- `docs/DOCUMENTATION_STATUS.md` updated when each phase ships

**Verification:**
- Play-verify every visible item before checkboxing it (no doc-only ships)
- Each phase ends with a sync to local for Chris play-verify
- Items that fail play-verify get a `[~]` and a follow-up note

**Risk gates (revisit before starting):**
- G.9 (Cargo corridor mutators) — confirm scope before building per-cargo overlays
- H.1 (Soundtrack implementation) — may need sub-plan; flag before starting

---

## Resolved Decisions (May 25 2026)

- **E.5 first irreversible choice:** Marrow betrayal (Union dispatcher path or Kress sell-out). Proof-of-concept for persistence layer.
- **G.9 cargo mutators:** Design all three up front, ship as cohesive batch with shared `CorridorMutator` interface.
- **H.1 soundtrack:** Strict sequential — Phase H runs after G, no interleave.
- **Phase ordering:** Strict A → B → C → D → E → F → G → H. No parallel tracks. Heart over throughput.

---

**Status legend:**
- `[x]` shipped + play-verified
- `[~]` shipped but partial / failed play-verify
- `[ ]` not started
