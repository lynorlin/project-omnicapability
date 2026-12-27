---
department_id: game_development
title: "Game Development"
target_tools: 4000
registered_tools: 55
verified_tools: 55
tags: [department, game_development]
---

# Game Development (`game_development`)

Back to [[00 - Home MOC]] | [[18-Layer System Architecture]]

- **Target Allocation:** 4,000
- **Currently Registered:** 55
- **Verified Countable:** 55
- **Module Directory:** `capabilities/game_development`

## Taxonomy Subcategories & Families

### World, Terrain & Level Generation (`world_generation` — Target: 750)
Families: `terrain_heightmap`, `procedural_dungeon`, `maze_generation`, `road_network`, `biome_distribution`, `navmesh_grid`, `level_validation`

### 3D Asset & Geometry Analysis (`assets_3d` — Target: 650)
Families: `obj_mesh_analysis`, `polygon_budget`, `mesh_decimation`, `uv_check`, `lod_planning`, `bounding_volume`, `normal_validation`

### VFX, Shaders & Animation Math (`vfx_animation` — Target: 550)
Families: `easing_curves`, `keyframe_interpolation`, `particle_budget`, `lighting_check`, `shader_lint`

### Gameplay & Progression Frameworks (`gameplay_systems` — Target: 750)
Families: `inventory_rules`, `crafting_recipes`, `skill_tree_dag`, `loot_tables`, `combat_damage_math`, `dialogue_graph`, `save_schema`

### Game Economy & Telemetry Balancing (`economy_balancing` — Target: 500)
Families: `drop_rate_sim`, `currency_sink_source`, `inflation_model`, `progression_curve`, `rarity_distribution`

### Multiplayer & Server Authoritative Validation (`multiplayer_infra` — Target: 350)
Families: `tick_rate_budget`, `snapshot_delta`, `state_reconciliation`, `rate_limiter`

### Roblox Studio & Luau Ecosystem (`roblox_tools` — Target: 450)
Families: `luau_static_check`, `rojo_project_scaffold`, `remote_event_security`, `datastore_budget`, `ui_scale_audit`, `instance_budget`

## Implemented Capabilities

- **`game.assets.lod_triangle_budget`** (VERIFIED, `local_free`) — 3D Mesh LOD0-LOD3 Triangle Reduction Planner: Compute geometric LOD triangle decimation targets and camera switch thresholds for real-time 3D engines.
- **`game.assets.obj_mesh_analyze`** (VERIFIED, `local_free`) — Wavefront OBJ Mesh Geometry Analyzer: Parse Wavefront .obj content to count vertices, faces, triangles, UVs, normals, and compute the axis-aligned bounding box.
- **`game.assets_3d.aabb_bounding_box_vertices`** (VERIFIED, `local_free`) — 3D Mesh Vertex AABB, Centroid & Bounding Sphere Calculator: Compute axis-aligned bounding box, extents, centroid, and bounding radius from 3D [x,y,z] vertex lists.
- **`game.assets_3d.vertex_triangle_manifold_check`** (VERIFIED, `local_free`) — Indexed 3D Triangle Mesh Face Bounds & Degeneracy Checker: Validate indexed 3D mesh face index triples against vertex_count verifying no repeated-vertex degenerate triangles.
- **`game.economy.crafting_margin_rank`** (VERIFIED, `local_free`) — MMO/RPG Crafting Item Profit-Per-Second Ranker: Compute net margin and gold-per-second crafting profitability across recipes cleanly.
- **`game.economy.gacha_pity_expectation`** (VERIFIED, `local_free`) — Soft/Hard Pity Drop-Rate Expected Pull Calculator: Compute exact expected pulls, effective drop rate %, and 90th-percentile pull cost for a pity-capped banner.
- **`game.economy.sink_source_sim`** (VERIFIED, `local_free`) — Game Economy Faucet-Sink Simulator: Simulate currency supply over days given daily faucets, proportional sinks, and active player count.
- **`game.economy_balancing.gacha_soft_pity_sim`** (VERIFIED, `local_free`) — Piecewise Soft-Pity & Hard-Pity Drop Distribution Analyzer: Compute exact expected pulls and cumulative drop probability by hard_pity given base_rate and linear soft_pity ramp.
- **`game.economy_balancing.sink_vs_faucet_inflation`** (VERIFIED, `local_free`) — Virtual Game Economy Currency Faucet vs Sink Inflation Check: Compare daily per-player currency generation (faucets) vs consumption (sinks) to quantify inflation risk.
- **`game.gameplay.cooldown_dps_calc`** (VERIFIED, `local_free`) — Ability Rotation Burst & Sustained DPS Simulator: Compute sustained DPS, mana-per-second drain, and sustainable rotation window from skill damage, cast time, cooldown, and resource regen.
- **`game.gameplay.crafting_tree_flatten`** (VERIFIED, `local_free`) — Recursive RPG Crafting Recipe Raw-Material Expander: Expand nested crafting recipe DAGs recursively to compute total base leaf resource counts with cycle checks.
- **`game.gameplay.damage_mitigation_calc`** (VERIFIED, `local_free`) — Combat Armor Mitigation & Effective HP Calculator: Compute hyperbolic armor damage multiplier, effective health pool (EHP), and net damage after shields.
- **`game.gameplay.dialogue_tree_validate`** (VERIFIED, `local_free`) — Branching Dialogue Graph Validator: Audit a game dialogue graph from a start node for broken choice targets and unreachable orphan nodes.
- **`game.gameplay.loot_drop_sim`** (VERIFIED, `local_free`) — Loot Table Drop & Pity Simulator: Simulate weighted loot table rolls over N trials to validate empirical drop rates and rarity balance.
- **`game.gameplay.status_effect_stack_tick`** (VERIFIED, `local_free`) — RPG Buff/Debuff Stack & Tick Damage Integrator: Simulate finite tick-by-tick stacking DoT/HoT status applications enforcing max_stacks and expiry durations.
- **`game.gameplay.xp_progression_curve`** (VERIFIED, `local_free`) — RPG XP & Level Progression Curve Generator: Generate level-by-level XP requirements and cumulative totals using polynomial or exponential RPG scaling.
- **`game.gameplay_systems.cooldown_ability_rotation`** (VERIFIED, `local_free`) — Priority Cooldown Ability Rotation & Discrete DPS Simulator: Simulate discrete-second combat ability rotation using highest-priority ready skill under GCD & individual cooldowns.
- **`game.gameplay_systems.cooldown_haste_cdr_scaling`** (VERIFIED, `local_free`) — Ability Haste Rating to Effective CDR & Cast Rate Converter: Convert linear Ability Haste stat into diminishing Cooldown Reduction %, effective cooldown seconds, and casts/minute.
- **`game.gameplay_systems.xp_level_curve_table`** (VERIFIED, `local_free`) — RPG Exponential/Polynomial XP Progression Curve Table: Compute level-by-level XP delta and cumulative XP thresholds from base XP and exponent parameters.
- **`game.math.bezier_cubic_sample`** (VERIFIED, `local_free`) — Cubic Bezier Spline & Tangent Trajectory Sampler: Evaluate cubic Bezier 2D control points across N uniform parametric samples and estimate arc length.
- **`game.math.quaternion_slerp`** (VERIFIED, `local_free`) — 3D Rotation Quaternion SLERP Interpolator: Compute shortest-path Spherical Linear Interpolation (SLERP) between two unit [x, y, z, w] quaternions.
- **`game.multiplayer_infra.interest_management_aoi_grid`** (VERIFIED, `local_free`) — Spatial Hash Grid Area-of-Interest Replication Pair Filter: Compute nearby entity pairs within Area-of-Interest replication radius vs naive N^2 broadcast pairs.
- **`game.physics.aabb_overlap_3d`** (VERIFIED, `local_free`) — 3D AABB Collision & Penetration Analyzer: Test overlap between two 3D Axis-Aligned Bounding Boxes (min/max XYZ) and compute intersection volume.
- **`game.physics.projectile_parabola_arc`** (VERIFIED, `local_free`) — Ballistic Projectile Range, Apex & Flight Time Solver: Compute horizontal range, max apex height, and air time for a projectile launched at speed v0 and elevation angle.
- **`game.physics.ray_sphere_intersect`** (VERIFIED, `local_free`) — 3D Ray-Sphere Hit & Distance Calculator: Compute exact ray-sphere intersection distance and hit point for game raycasting and hitboxes.
- **`game.physics.verlet_spring_step`** (VERIFIED, `local_free`) — Damped Hooke Spring Camera/Cloth Verlet Integrator: Simulate a 1D damped Hooke spring system over N fixed-timestep substeps for smooth UI/camera motion.
- **`game.roblox.collection_tag_audit`** (VERIFIED, `local_free`) — Roblox CollectionService Tag Coverage Auditor: Audit Roblox workspace instance specs for required CollectionService gameplay tags and typos.
- **`game.roblox.datastore_budget`** (VERIFIED, `local_free`) — Roblox DataStore Request & Key-Size Budgeter: Compute Roblox DataStoreService per-minute request budgets (60 + 10*players) vs autosave demand and 4MB key utilization.
- **`game.roblox.datastore_key_budget_audit`** (VERIFIED, `local_free`) — Roblox DataStore Key Length & 4MB Value Limit Checker: Validate Roblox DataStore key length (<=50 UTF-8 chars) and serialized JSON value size against the 4,194,304-byte cap.
- **`game.roblox.instance_streaming_budget`** (VERIFIED, `local_free`) — Roblox StreamingEnabled & Instance Budget Estimator: Estimate client memory and StreamingEnabled radius coverage from active BasePart counts and average chunk density.
- **`game.roblox.luau_audit`** (VERIFIED, `local_free`) — Roblox Luau Static Security & Best-Practice Auditor: Audit Roblox Luau source code for deprecated wait()/spawn(), unsafe loadstring(), unvalidated OnServerEvent, and missing --!strict.
- **`game.roblox.remote_payload_validate`** (VERIFIED, `local_free`) — Roblox RemoteEvent Bandwidth & Rate Auditor: Measure JSON/Luau RemoteEvent payload size and projected KB/s throughput across active player broadcasts.
- **`game.roblox.rojo_project_spec`** (VERIFIED, `local_free`) — Roblox Rojo default.project.json Generator: Generate a standard Rojo 7.x default.project.json mapping ServerScriptService, ReplicatedStorage, and StarterPlayerScripts.
- **`game.roblox.streaming_memory_estimate`** (VERIFIED, `local_free`) — Roblox Client StreamingEnabled Memory Budget Estimator: Estimate active streamed client instance count and mobile memory MB inside StreamingTargetRadius.
- **`game.roblox.ui_scale_check`** (VERIFIED, `local_free`) — Roblox UI Scale vs Offset Auditor: Audit Roblox UI element definitions for pixel-offset layouts that break across mobile/console/desktop aspect ratios.
- **`game.roblox_tools.instance_attribute_schema_check`** (VERIFIED, `local_free`) — Roblox Instance Attribute Type & Bound Validator: Validate serialized Roblox Instance:SetAttribute dictionaries against declared typed min/max constraints.
- **`game.roblox_tools.luau_global_strict_check`** (VERIFIED, `local_free`) — Roblox Luau --!strict Directive & Deprecated Wait/Spawn Linter: Audit Roblox Luau scripts for --!strict mode header, legacy wait()/spawn()/delay() usage, and missing local bindings.
- **`game.roblox_tools.remoteevent_rate_throttle_sim`** (VERIFIED, `local_free`) — Roblox RemoteEvent Server Sliding-Window Anti-Spam Auditor: Simulate server RemoteEvent OnServerEvent rate limiting rejecting player invocation bursts exceeding max_per_sec.
- **`game.roblox_tools.roblox_remoteevent_payload_size`** (VERIFIED, `local_free`) — Roblox RemoteEvent Packet Wire Size & Replication Quota Estimator: Estimate serialized Roblox RemoteEvent JSON/Variant packet bytes and Kbps load against 50 KB/s soft limits.
- **`game.vfx.easing_sample`** (VERIFIED, `local_free`) — Animation Easing Curve Sampler: Sample standard game animation easing curves (linear, ease_out_cubic, ease_in_out_quad, ease_out_back) across N frames.
- **`game.vfx_animation.bezier_cubic_length_est`** (VERIFIED, `local_free`) — Cubic Bezier Trajectory Arc-Length & Midpoint Tangent Estimator: Approximate 2D cubic Bezier curve arc length and normalized midpoint tangent vector via N chord subdivisions.
- **`game.vfx_animation.catmull_rom_spline_sample`** (VERIFIED, `local_free`) — Centripetal C1 Catmull-Rom Camera Path Spline Sampler: Sample smooth C1 Catmull-Rom interpolated 2D positions between p1 and p2 given tangent anchors p0 and p3.
- **`game.vfx_animation.particle_overdraw_budget`** (VERIFIED, `local_free`) — GPU VFX Particle Quad Overdraw Pixel Fill-Rate Budgeter: Compute simultaneous particle billboard fill-rate MPix/sec and screen overdraw multiple at target FPS.
- **`game.world.astar_navgrid`** (VERIFIED, `local_free`) — 8-Directional Octile Tilemap Pathfinder: Find shortest 8-directional path on a game tilemap using octile heuristic without corner-cutting through walls.
- **`game.world.cellular_cave`** (VERIFIED, `local_free`) — Cellular Automata Procedural Cave Generator: Generate organic 2D caverns using 4-5 cellular automata smoothing and report open tile ratio and connected region count.
- **`game.world.chunk_coord_ring_spiral`** (VERIFIED, `local_free`) — Spiral Chunk Streaming Coordinate Generator: Emit world streaming chunk (cx, cz) coordinates ordered nearest-first radially around center chunk inside radius R.
- **`game.world.dungeon_bsp`** (VERIFIED, `local_free`) — BSP Procedural Dungeon Generator: Generate connected non-overlapping rooms and L-shaped corridors using Binary Space Partitioning.
- **`game.world.hex_grid_neighbors`** (VERIFIED, `local_free`) — Axial Hexagonal Strategy Grid Distance & Neighbors: Compute exact cube-coordinate distance between two axial hex cells (q, r) and list all 6 adjacent neighbors.
- **`game.world.poisson_disc_sample`** (VERIFIED, `local_free`) — 2D Blue-Noise Prop & Foliage Scatter Generator: Generate non-overlapping deterministic 2D Poisson-disc scatter coordinates for trees, rocks, and props.
- **`game.world.quadtree_bounds_pack`** (VERIFIED, `local_free`) — 2D Spatial Entity Quadtree Quadrant Partitioner: Bucket 2D world entities into NW/NE/SW/SE quadrants around a spatial midpoint for broadphase culling.
- **`game.world.terrain_heightmap`** (VERIFIED, `local_free`) — Multi-Octave Terrain Heightmap Generator: Generate a deterministic 2D multi-octave smoothed value-noise terrain heightmap normalized to [0, 1].
- **`game.world_generation.bresenham_line_of_sight`** (VERIFIED, `local_free`) — 2D Grid Bresenham Raycast Line-of-Sight Solver: Trace discrete integer cells along a 2D Bresenham ray from (x0,y0) to (x1,y1) checking obstacle blockage.
- **`game.world_generation.cellular_automata_cave_step`** (VERIFIED, `local_free`) — 2D Procedural Cave Cellular Automata Smoothing Pass: Apply one B5678/S45678 8-neighbor cellular automata wall-smoothing generation to a 2D binary dungeon grid.
- **`game.world_generation.perlin_value_noise_grid`** (VERIFIED, `local_free`) — Deterministic Seeded Multi-Octave Value Noise Heightmap: Generate a deterministic 2D fractal value-noise heightmap grid in [0, 1] for terrain/biome prototyping.
- **`game.world_generation.poisson_2d_min_dist_audit`** (VERIFIED, `local_free`) — 2D Foliage / Prop Scatter Poisson Minimum-Spacing Auditor: Audit 2D scatter point coordinates (x, y) to flag crowding pairs violating minimum Euclidean separation min_dist.
