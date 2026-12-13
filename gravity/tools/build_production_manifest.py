#!/usr/bin/env python3
"""Build the full Gravity V1 production ledger from its frozen source maps.

This is a planning/coverage manifest, never an approval importer or renderer.
All 892 source segments remain distinct, even at map partition continuations.
Observed identities are copied verbatim; broad, provisional block resource
groups are kept separate from observed shot identities. No source media,
reference pixels/audio, V2 files, network calls, or image generation are used.

Run from any directory:
    python gravity/tools/build_production_manifest.py
    python gravity/tools/build_production_manifest.py --check

The index pins an immutable timeline Git object because current timeline
production states can change. If that object is absent from a shallow clone,
restore the exact commit before running; a changed working-tree timeline is
never silently substituted. A future approved ledger is not overwritten.
"""

from __future__ import annotations

import argparse
from collections import Counter
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import subprocess
import sys


SCHEMA = "gravity-production-manifest/2"
SOURCE_SHA256 = "b20791a83a5193b20554a2651c5d9606c2f7195cec93926b4168a41ef21ea95b"
FRAME_COUNT = 34015
SEGMENT_COUNT = 892
FPS = 30
OBSERVATION_FIELDS = ("characters", "environment", "props", "effects", "action", "camera")
ACTIVE_CANDIDATES = {"G_RISE_WIDE_A", "G_RISE_LEGS_CLOSE", "PART04_032"}
PLANNED_PROOF = {"PART04_012", "G_RISE_WIDE_B"}


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def pointer_token(value):
    return str(value).replace("~", "~0").replace("/", "~1")


class Sources:
    """Read each source once and retain exact bytes/hash provenance."""

    def __init__(self, root):
        self.root = root
        self.docs = {}
        self.snapshots = {}

    def read(self, path, expected=None, git_object=None):
        key = (path, git_object)
        if key in self.docs:
            require(expected is None or self.snapshots[key]["sha256"] == expected,
                    f"Inconsistent expected hash for {path}")
            return self.docs[key]
        file_path = (self.root / path).resolve()
        require(file_path.is_relative_to(self.root), f"Source outside gravity/: {path}")
        raw = file_path.read_bytes()
        if expected is not None and digest(raw) != expected:
            require(git_object is not None,
                    f"Frozen source hash changed: {path}; refuse stale-index reconstruction")
            commit, separator, object_path = git_object.partition(":")
            require(separator == ":" and len(commit) == 40
                    and all(char in "0123456789abcdef" for char in commit)
                    and object_path == "gravity/" + path,
                    f"Invalid immutable source binding: {git_object}")
            result = subprocess.run(
                ["git", "show", git_object], cwd=self.root.parent,
                check=False, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            )
            require(result.returncode == 0,
                    f"Restore the index-pinned Git object before generating: {git_object}")
            raw = result.stdout
        actual = digest(raw)
        require(expected is None or actual == expected,
                f"Frozen source mismatch: {path}; got {actual}, expected {expected}")
        snapshot = {"id": f"S{len(self.snapshots):02d}", "path": path, "sha256": actual}
        if git_object is not None:
            snapshot["git_object"] = git_object
            snapshot["binding"] = "IMMUTABLE_GIT_OBJECT_NOT_CURRENT_PRODUCTION_STATE"
        self.snapshots[key] = snapshot
        self.docs[key] = json.loads(raw)
        return self.docs[key]

    def ref(self, path, pointer="", git_object=None):
        return self.snapshots[(path, git_object)]["id"] + "#" + pointer

    def all_snapshots(self):
        return sorted(self.snapshots.values(),
                      key=lambda item: (item["path"], item.get("git_object", "")))

    def resolve(self, ref):
        input_id, separator, pointer = ref.partition("#")
        require(separator == "#", f"Invalid source reference: {ref}")
        keys = [key for key, value in self.snapshots.items() if value["id"] == input_id]
        require(len(keys) == 1, f"Unknown source reference: {ref}")
        value = self.docs[keys[0]]
        for encoded in pointer.split("/")[1:]:
            token = encoded.replace("~1", "/").replace("~0", "~")
            value = value[int(token)] if isinstance(value, list) else value[token]
        return value


def closed_range(interval):
    start, end = interval
    require(type(start) is int and type(end) is int and 0 <= start <= end < FRAME_COUNT,
            f"Invalid inclusive source range: {interval}")
    return start, end


def overlap(first, second):
    start, end = max(first[0], second[0]), min(first[1], second[1])
    return [start, end] if start <= end else None


def validate_partition(intervals, expected_start, expected_end, label):
    cursor = expected_start
    for start, end in intervals:
        require(start == cursor,
                f"{label}: gap/overlap at {cursor}; next interval starts {start}")
        require(end >= start, f"{label}: reversed interval")
        cursor = end + 1
    require(cursor == expected_end + 1,
            f"{label}: coverage ended at {cursor}, expected {expected_end + 1}")


def routing_table():
    """Every selectable route has one explicit bounded source interval."""
    return [
        {
            "id": "legacy_rise_wide_a", "source_global_frames": [8058, 8117],
            "entrypoint": "build_scene.py", "generation": "PRESERVED_V1_LEGACY",
            "status": "CANDIDATE_NOT_APPROVED", "upgraded": False,
            "selector": {}, "explicit_selection_required": True,
            "final_eligible": False,
        },
        {
            "id": "legacy_rise_insert", "source_global_frames": [8118, 8143],
            "entrypoint": "build_closeup.py", "generation": "PRESERVED_V1_LEGACY",
            "status": "CANDIDATE_NOT_APPROVED", "upgraded": False,
            "selector": {}, "explicit_selection_required": True,
            "final_eligible": False,
        },
        {
            "id": "legacy_rise_return", "source_global_frames": [8144, 8265],
            "entrypoint": "build_scene.py", "generation": "PRESERVED_V1_LEGACY",
            "status": "LEGACY_ONLY_NOT_UPGRADED", "upgraded": False,
            "selector": {}, "explicit_selection_required": True,
            "final_eligible": False,
            "candidate_selection_blocked": True,
            "note": "Historical weight.press fallback is preserved, not an upgraded return-shot implementation.",
        },
        {
            "id": "volume_rise_wide_a", "source_global_frames": [8058, 8117],
            "entrypoint": "build_volume.py", "generation": "NEW_V1_VOLUMETRIC_CANDIDATE",
            "status": "CANDIDATE_NOT_APPROVED", "upgraded": "IMPLEMENTATION_PENDING_QA",
            "selector": {"shot": "rise"}, "explicit_selection_required": True,
            "final_eligible": False,
        },
        {
            "id": "volume_cup", "source_global_frames": [7954, 7994],
            "entrypoint": "build_volume.py", "generation": "NEW_V1_VOLUMETRIC_CANDIDATE",
            "status": "CANDIDATE_NOT_APPROVED", "upgraded": "IMPLEMENTATION_PENDING_QA",
            "selector": {"shot": "cup"}, "explicit_selection_required": True,
            "final_eligible": False,
        },
    ]


def select_candidate_route(manifest, route_id, start, end):
    """Resolve only an explicitly named candidate route; never auto-fallback.

    This helper returns metadata, does not dispatch Blender, and never selects
    a final route. Historical return content requires new implementation and
    is intentionally rejected by this candidate-production resolver.
    """
    require(bool(route_id), "An explicit candidate route ID is required")
    routes = {route["id"]: route for route in manifest["routing"]["routes"]}
    require(route_id in routes, f"Unknown candidate route: {route_id}")
    route = routes[route_id]
    require(route["status"] == "CANDIDATE_NOT_APPROVED",
            f"Route has no current approved candidate implementation: {route_id}")
    lower, upper = route["source_global_frames"]
    require(type(start) is int and type(end) is int and lower <= start <= end <= upper,
            f"Out of route scope: {route_id} allows [{lower}, {upper}], got [{start}, {end}]")
    return deepcopy(route)


def make_map_records(sources, entry, entry_index):
    path = entry["path"]
    doc = sources.read(path, expected=entry["sha256"])
    require(doc["source"]["sha256"] == SOURCE_SHA256, f"Source identity mismatch in {path}")
    require(doc["source"]["fps"] == FPS, f"FPS mismatch in {path}")
    require(doc["scope"]["frames_inclusive"] == entry["frames_inclusive"],
            f"Index/map scope mismatch: {path}")
    shots = doc["shots"]
    require(len(shots) == entry["segments"], f"Index/map segment count mismatch: {path}")
    require(shots[0]["id"] == entry["first_segment"]
            and shots[-1]["id"] == entry["last_segment"], f"Index/map IDs differ: {path}")
    validate_partition([closed_range(shot["frames_inclusive"]) for shot in shots],
                       *entry["frames_inclusive"], path)
    records = []
    for index, shot in enumerate(shots):
        start, end = closed_range(shot["frames_inclusive"])
        require(set(OBSERVATION_FIELDS).issubset(shot["observed"]),
                f"Structured observation missing: {shot['id']}")
        pointer = f"/shots/{index}"
        detail_refs = {
            key: sources.ref(path, pointer + "/" + key)
            for key in ("within_shot_events", "motion_detail", "uncertainty")
            if key in shot
        }
        records.append({
            "id": shot["id"],
            "source_global_frames": [start, end],
            "index_entry": entry_index,
            "source_evidence": sources.ref(path, pointer),
            "observed_ref": sources.ref(path, pointer + "/observed"),
            "transition_kind": shot["transition_in"]["kind"],
            "inspected_frame_count": len(shot["inspected_frames"]),
            "source_detail_refs": detail_refs,
        })
    return records


def make_bridge_records(sources, entry, entry_index):
    bindings = {item["path"]: item for item in entry["paths_and_sha256"]}
    for binding in bindings.values():
        sources.read(binding["path"], expected=binding["sha256"],
                     git_object=binding.get("git_object"))
    timeline_binding = bindings["timeline.json"]
    frozen = sources.docs[("timeline.json", timeline_binding.get("git_object"))]
    timeline_rows = {item["id"]: (i, item)
                     for i, item in enumerate(frozen["active_scene_intervals"])}
    cuts = sources.docs[("analysis/verified_cuts.json", None)]["cuts"]
    cut_rows = {item["first_new_frame"]: (i, item) for i, item in enumerate(cuts)}
    notes = sources.docs[("qa/next_chamber_shots.json", None)]
    subshots = {tuple(item["frames_inclusive"]): (i, item)
                for i, item in enumerate(notes["subshots"])}
    records = []
    for interval in entry["intervals"]:
        start, end = closed_range(interval["frames_inclusive"])
        ti, timeline_row = timeline_rows[interval["id"]]
        require((timeline_row["start_frame"], timeline_row["end_frame"]) == (start, end),
                "Frozen bridge timeline and index disagree")
        ci, cut = cut_rows[start]
        observation_refs = {}
        detail_refs = {
            "bridge_boundary": sources.ref("analysis/verified_cuts.json", f"/cuts/{ci}"),
            "precision_limits": sources.ref("qa/next_chamber_shots.json", "/remaining_precision_gaps"),
        }
        if (start, end) in subshots:
            si, subshot = subshots[(start, end)]
            observation_refs["action"] = sources.ref(
                "qa/next_chamber_shots.json", f"/subshots/{si}/observed")
            if "camera_observed" in subshot:
                observation_refs["camera"] = sources.ref(
                    "qa/next_chamber_shots.json", f"/subshots/{si}/camera_observed")
            if "camera_inference" in subshot:
                detail_refs["camera_inference_not_observed_transform"] = sources.ref(
                    "qa/next_chamber_shots.json", f"/subshots/{si}/camera_inference")
        else:
            observation_refs["action"] = sources.ref(
                "analysis/verified_cuts.json", f"/cuts/{ci}/after")
        keyframe_refs = [sources.ref("qa/next_chamber_shots.json", f"/keyframes/{i}")
                         for i, keyframe in enumerate(notes["keyframes"])
                         if start <= keyframe["frame"] <= end]
        if keyframe_refs:
            detail_refs["keyframe_observations"] = keyframe_refs
        records.append({
            "id": interval["id"], "source_global_frames": [start, end],
            "index_entry": entry_index,
            "source_evidence": sources.ref("timeline.json", f"/active_scene_intervals/{ti}",
                                           timeline_binding.get("git_object")),
            "observation_schema": "bridge_narrative_fields",
            "observed_field_refs": observation_refs,
            "transition_kind": "cut",
            "inspected_frame_count": sum(start <= frame <= end for frame in entry["explicit_source_frames"]),
            "source_detail_refs": detail_refs,
        })
    require(len(records) == entry["segments"], "Bridge segment count mismatch")
    validate_partition([record["source_global_frames"] for record in records],
                       *entry["frames_inclusive"], "bridge")
    return records


def phase_for_groups(groups):
    """Scheduling inference only, not an assertion of visible shot identity."""
    if {"gravity_chamber", "protagonist_child"}.intersection(groups):
        return 1
    if {"medical_lab", "guards_medical", "damaged_corridor_shaft"}.intersection(groups):
        return 2
    return 3


def add_planning(records, blocks, groups, sources, routes):
    scores = {}
    for record in records:
        interval = record["source_global_frames"]
        block_overlaps = []
        resource_ids = []
        for block in blocks:
            limits = block["source_frame_range"]
            intersection = overlap(interval, (limits["start_inclusive"], limits["end_exclusive"] - 1))
            if intersection is None:
                continue
            block_overlaps.append([block["id"], *intersection])
            for group_id in block["reuse_group_ids"]:
                if group_id not in resource_ids:
                    resource_ids.append(group_id)
        require(block_overlaps, f"No content-block mapping for {record['id']}")
        record["content_block_overlaps"] = block_overlaps
        record["resource_group_ids"] = resource_ids
        candidate_routes = [route["id"] for route in routes
                            if route["status"] == "CANDIDATE_NOT_APPROVED"
                            and route["source_global_frames"] == interval]
        active = record["id"] in ACTIVE_CANDIDATES
        require(active == bool(candidate_routes), f"Candidate routing mismatch: {record['id']}")
        if active:
            record["implementation"] = {"status": "CANDIDATE_NOT_APPROVED",
                                        "candidate_route_ids": candidate_routes}
        if record["id"] == "G_RISE_WIDE_B":
            record["implementation"] = {"preserved_legacy_route_id": "legacy_rise_return",
                                        "legacy_status": "LEGACY_ONLY_NOT_UPGRADED"}
        scores[record["id"]] = sum(len(groups[group_id]["block_ids"]) for group_id in resource_ids)
        if active or record["id"] in PLANNED_PROOF:
            phase = 0
        else:
            phase = phase_for_groups(resource_ids)
        record["planning_phase"] = phase
        record["priority_rank"] = None
        if not record["source_detail_refs"]:
            del record["source_detail_refs"]
    ordered = sorted(records, key=lambda record: (
        record["planning_phase"],
        0 if record["id"] in ACTIVE_CANDIDATES else 1,
        -scores[record["id"]],
        record["source_global_frames"][0],
    ))
    for rank, record in enumerate(ordered, 1):
        record["priority_rank"] = rank


def effective_implementation(manifest, record):
    return {**manifest["segment_defaults"]["implementation"], **record.get("implementation", {})}


def effective_qa(manifest, record):
    return {**manifest["segment_defaults"]["qa"], **record.get("qa", {})}


def verify_source_bindings(manifest, sources):
    field_count = 0
    for record in manifest["segments"]:
        source_row = sources.resolve(record["source_evidence"])
        require(source_row["id"] == record["id"], "Evidence pointer identifies a different segment")
        if "observed_ref" in record:
            observed = sources.resolve(record["observed_ref"])
            require(observed == source_row["observed"], "Observation pointer changed source identity")
            require(source_row["frames_inclusive"] == record["source_global_frames"], "Source range differs")
            for field, suffix in manifest["reference_contract"]["structured_observation_fields"].items():
                require(sources.resolve(record["observed_ref"] + suffix) == observed[field],
                        f"Invalid observation field pointer: {record['id']} {field}")
                field_count += 1
        else:
            require([source_row["start_frame"], source_row["end_frame"]] == record["source_global_frames"],
                    "Frozen bridge range differs")
            for ref in record["observed_field_refs"].values():
                require(sources.resolve(ref) is not None, "Bridge field points to missing data")
                field_count += 1
        for ref in record.get("source_detail_refs", {}).values():
            for item in ref if isinstance(ref, list) else [ref]:
                sources.resolve(item)
    return {"all_evidence_and_detail_pointers_resolve": True,
            "resolved_observation_field_pointers": field_count}


def validate_manifest(manifest):
    records = manifest["segments"]
    blocks = {block["id"]: block for block in manifest["content_blocks"]}
    groups = manifest["resource_groups"]
    input_ids = {item["id"] for item in manifest["frozen_inputs"]}

    def check_ref(ref):
        if isinstance(ref, list):
            for item in ref:
                check_ref(item)
            return
        input_id, separator, pointer = ref.partition("#")
        require(separator == "#" and input_id in input_ids
                and (pointer == "" or pointer.startswith("/")), f"Invalid source pointer: {ref}")
    require(len(records) == SEGMENT_COUNT, f"Expected {SEGMENT_COUNT} segments")
    require(len({record["id"] for record in records}) == len(records), "Duplicate segment IDs")
    validate_partition([closed_range(record["source_global_frames"]) for record in records],
                       0, FRAME_COUNT - 1, "full production timeline")
    counts = [0] * FRAME_COUNT
    for record in records:
        start, end = record["source_global_frames"]
        for frame in range(start, end + 1):
            counts[frame] += 1
        require(effective_qa(manifest, record) == {"G1": False, "G2": False, "G3": False},
                "Generated manifest cannot import an approval")
        implementation = effective_implementation(manifest, record)
        require("observed" not in record, "Observation prose must remain in canonical source maps")
        check_ref(record["source_evidence"])
        if record.get("observation_schema", "structured_map") == "structured_map":
            check_ref(record["observed_ref"])
        else:
            require(set(record["observed_field_refs"]).issubset(OBSERVATION_FIELDS),
                    "Unknown observed field")
            for ref in record["observed_field_refs"].values():
                check_ref(ref)
        for ref in record.get("source_detail_refs", {}).values():
            check_ref(ref)
        require(implementation["final_route_id"] is None,
                "No final route is approved")
        mapped = [item[1:] for item in record["content_block_overlaps"]]
        validate_partition(mapped, start, end, f"block overlaps {record['id']}")
        expected_resources = []
        for item in record["content_block_overlaps"]:
            block = blocks[item[0]]
            exact = overlap((start, end), block["source_global_frames"])
            require(item[1:] == exact,
                    f"Inexact content-block overlap in {record['id']}")
            for group_id in block["resource_group_ids"]:
                require(group_id in groups, f"Unknown resource group {group_id}")
                if group_id not in expected_resources:
                    expected_resources.append(group_id)
        require(record["resource_group_ids"] == expected_resources,
                f"Resource overlap differs from declared content blocks in {record['id']}")
        require(manifest["segment_defaults"]["production_blocked"] is True, "Unexpected production clearance")
        require(implementation["status"] == ("CANDIDATE_NOT_APPROVED"
                if record["id"] in ACTIVE_CANDIDATES else "UNIMPLEMENTED"), "Unexpected implementation status")
    require(all(count == 1 for count in counts), "Frame coverage is not exactly once")
    require(sorted(record["priority_rank"] for record in records)
            == list(range(1, SEGMENT_COUNT + 1)), "Invalid priority ranking")
    require(manifest["routing"]["default_route"] is None
            and manifest["routing"]["unknown_range_policy"] == "ERROR_NO_PLACEHOLDER_OR_LEGACY_FALLBACK",
            "Routing must fail closed")
    for route in manifest["routing"]["routes"]:
        if route["status"] == "CANDIDATE_NOT_APPROVED":
            select_candidate_route(manifest, route["id"], *route["source_global_frames"])
    rejected = [
        (None, 8058, 8117), ("volume_rise_wide_a", 8118, 8143),
        ("legacy_rise_wide_a", 8118, 8143), ("legacy_rise_insert", 8144, 8265),
        ("volume_cup", 7995, 8057), ("legacy_rise_return", 8144, 8265),
    ]
    for route_id, start, end in rejected:
        try:
            select_candidate_route(manifest, route_id, start, end)
        except ValueError:
            continue
        raise ValueError(f"Unsafe routing accepted: {(route_id, start, end)}")
    return {
        "segment_count": len(records), "unique_segment_ids": len(records),
        "covered_frames": len(counts), "gap_frames": counts.count(0),
        "overlap_frames": sum(count > 1 for count in counts),
        "all_source_frames_covered_exactly_once": True,
        "content_block_overlap_partition_verified": True,
        "resource_group_exact_overlap_verified": True,
        "observations_stored_as_source_pointers": True,
        "quality_gates_validated_after_expanding_defaults": True,
        "source_order_preserved": True, "all_quality_gates_false": True,
        "all_final_routes_null": True, "routing_rejection_checks": len(rejected),
        "implementation_status_counts": dict(Counter(
            effective_implementation(manifest, record)["status"] for record in records)),
        "numeric_validation_is_visual_or_motion_approval": False,
    }


def build_manifest(root):
    sources = Sources(root)
    index = sources.read("analysis/shotmap_index.json")
    source = sources.read("analysis/source.json")
    content = sources.read("analysis/content_blocks.json")
    reuse = sources.read("analysis/reuse_candidates.json")
    require(source["source_sha256"] == index["source"]["sha256"] == SOURCE_SHA256,
            "Canonical source identity changed")
    require(index["source"]["picture_frame_count"] == FRAME_COUNT
            and index["source"]["fps"] == FPS, "Canonical source timing changed")
    require(index["coverage"]["indexed_segment_count"] == SEGMENT_COUNT,
            "Unexpected frozen index size")
    require(content["source"]["sha256"] == SOURCE_SHA256
            and reuse["source"]["sha256"] == SOURCE_SHA256, "Planning source identity differs")
    require(len(content["blocks"]) == 23, "Expected 23 content blocks")
    require(len({block["id"] for block in content["blocks"]}) == 23, "Duplicate content block ID")
    validate_partition([
        (block["source_frame_range"]["start_inclusive"], block["source_frame_range"]["end_exclusive"] - 1)
        for block in content["blocks"]
    ], 0, FRAME_COUNT - 1, "content blocks")
    groups = content["reuse_groups"]
    for group_id, group in groups.items():
        expected_blocks = [block["id"] for block in content["blocks"]
                           if group_id in block["reuse_group_ids"]]
        require(expected_blocks == group["block_ids"], f"Reuse group block membership differs: {group_id}")
    require(all(group_id in groups for block in content["blocks"]
                for group_id in block["reuse_group_ids"]), "Unknown resource group")

    records = []
    require(len(index["entries"]) == 17, "Expected 16 frozen maps plus the bridge")
    for entry_index, entry in enumerate(index["entries"]):
        if entry["kind"] == "frozen_source_map":
            records.extend(make_map_records(sources, entry, entry_index))
        elif entry["kind"] == "verified_chamber_bridge":
            records.extend(make_bridge_records(sources, entry, entry_index))
        else:
            raise ValueError(f"Unsupported index entry: {entry['kind']}")
    routes = routing_table()
    for route in routes:
        require((root / route["entrypoint"]).is_file(), f"Missing route file: {route['entrypoint']}")
    add_planning(records, content["blocks"], groups, sources, routes)

    partitions = []
    for i, entry in enumerate(index["entries"]):
        row = {"index": i, "kind": entry["kind"], "source_global_frames": entry["frames_inclusive"],
               "segment_count": entry["segments"], "incoming_boundary": entry["incoming_boundary"]}
        if entry["kind"] == "frozen_source_map":
            row["source_root"] = sources.ref(entry["path"])
            row["sampling_limits_ref"] = sources.ref(entry["path"], "/verification/limits")
            row["audio_limits_ref"] = sources.ref(entry["path"], "/verification/audio")
        else:
            row["source_roots"] = [sources.ref(item["path"], git_object=item.get("git_object"))
                                   for item in entry["paths_and_sha256"]]
            row["sampling_limits_ref"] = sources.ref("qa/next_chamber_shots.json", "/remaining_precision_gaps")
            row["inspected_frames_ref"] = sources.ref("analysis/shotmap_index.json", f"/entries/{i}/explicit_source_frames")
        partitions.append(row)

    manifest = {
        "schema": SCHEMA,
        "status": "FULL_FILM_PLANNING_INDEX_NO_APPROVED_FINAL_SCENES",
        "generator": {"path": "tools/build_production_manifest.py",
                      "sha256": digest(Path(__file__).read_bytes()),
                      "status_policy": "ALL_GATES_FALSE_NO_HISTORICAL_APPROVAL_IMPORT"},
        "source": {
            "sha256": SOURCE_SHA256, "fps": FPS, "resolution": [1920, 1080],
            "picture_frames_inclusive": [0, FRAME_COUNT - 1], "picture_frame_count": FRAME_COUNT,
            "picture_duration_seconds": FRAME_COUNT / FPS,
            "container_audio_end_seconds": source["source_duration_seconds"],
            "frame_indexing": "ZERO_BASED_SOURCE_GLOBAL_INCLUSIVE",
            "media_bytes_checked_by_this_generator": False,
            "identity_basis": "EXISTING_CANONICAL_SOURCE_METADATA_AND_FROZEN_MAPS",
        },
        "frozen_inputs": sources.all_snapshots(),
        "reference_contract": {
            "format": "Sxx#/RFC6901/JSON/pointer; Sxx resolves in frozen_inputs including its exact hash/Git object",
            "structured_observation_fields": {field: "/" + field for field in OBSERVATION_FIELDS},
            "structured_observation_resolution": "Append each field pointer above to the segment observed_ref",
            "bridge_resolution": "Use observed_field_refs; an omitted field is null/unstructured, never inferred",
            "structured_transition_ref": "source_evidence + /transition_in",
            "structured_inspected_frames_ref": "source_evidence + /inspected_frames",
            "block_overlap_tuple": ["block_id", "start_inclusive", "end_inclusive"],
            "resource_overlap_rule": "For each group ID, use exactly the block-overlap tuples whose block declares that group; these are provisional resource associations, not observed actor identity",
            "segment_count_rule": "end_inclusive - start_inclusive + 1",
            "defaults_rule": "Absent segment fields inherit segment_defaults; implementation/qa dictionaries merge by key",
        },
        "segment_defaults": {
            "observation_schema": "structured_map", "source_detail_refs": {},
            "implementation": {"status": "UNIMPLEMENTED", "candidate_route_ids": [],
                               "selected_route_id": None, "final_route_id": None,
                               "approved_frame_count": 0},
            "qa": {"G1": False, "G2": False, "G3": False},
            "production_blocked": True,
            "foundation_dependency": "foundation_validation",
            "scene_dependency": "scene_spec_pose_camera_contact_fx_audio_and_QA",
            "resource_dependencies": "segment.resource_group_ids",
            "blocker_set_by_status": {"UNIMPLEMENTED": "foundation_and_scene_implementation",
                                      "CANDIDATE_NOT_APPROVED": "candidate_requires_QA"},
            "resource_mapping_status": "PROVISIONAL_BLOCK_GROUPS_NOT_CONFIRMED_SHOT_IDENTITIES",
        },
        "interpretation": [
            "892 records are source editorial/index segments, not 892 completed scenes or necessarily 892 distinct cuts.",
            "Partition continuations are retained verbatim; do not introduce cuts at research-map seams.",
            "Observed characters/environment/props/effects/action/camera resolve to frozen source fields without copying prose or normalizing identities.",
            "Resource group mapping is exact temporal overlap with provisional content blocks, not proof every group appears in a shot.",
            "Block proper names, age labels and ASR context remain provisional; observed shot identities are authoritative within sampling limits.",
            "Bridge narrative records have null structured fields where the source did not provide them; no identities are fabricated.",
            "All 34015 frames still need scene-specific implementation/validation; preserved candidates are not final-approved footage.",
            "No source pixels/audio are included, and neither current timeline statuses nor historical QA passes are imported.",
        ],
        "partition_entries": partitions,
        "content_blocks": [{
            "id": block["id"], "title": block["title"],
            "source_global_frames": [block["source_frame_range"]["start_inclusive"],
                                     block["source_frame_range"]["end_exclusive"] - 1],
            "resource_group_ids": block["reuse_group_ids"],
            "source_ref": sources.ref("analysis/content_blocks.json", f"/blocks/{i}"),
            "uncertainty_ref": sources.ref("analysis/content_blocks.json", f"/blocks/{i}/unresolved"),
            "boundary_status": "PROVISIONAL_CONTENT_BOUNDARY_NOT_CERTIFIED_SHOT_CUT",
            "planning_phase": phase_for_groups(block["reuse_group_ids"]),
        } for i, block in enumerate(content["blocks"])],
        "resource_groups": {group_id: {
            "block_ids": deepcopy(group["block_ids"]),
            "source_ref": sources.ref("analysis/content_blocks.json", "/reuse_groups/" + pointer_token(group_id)),
            "assets_ref": sources.ref("analysis/content_blocks.json", "/reuse_groups/" + pointer_token(group_id) + "/assets"),
            "notes_ref": sources.ref("analysis/content_blocks.json", "/reuse_groups/" + pointer_token(group_id) + "/notes"),
            "status": "PROVISIONAL_RESOURCE_FAMILY_NOT_ASSET_READY",
        } for group_id, group in groups.items()},
        "planning_policy": {
            "basis": "SCHEDULING_INFERENCE_FROM_FOUNDATION_SPEC_AND_EXISTING_BLOCK_REUSE_GROUPS",
            "foundation_spec": "docs/FOUNDATION_SPEC.md",
            "foundation_spec_sha256": digest((root / "docs/FOUNDATION_SPEC.md").read_bytes()),
            "phases": {"0": "Actual Gravity foundation proofs, including required proofs still unimplemented",
                       "1": "Chamber and child resource families",
                       "2": "Medical, support and connected damaged-interior families",
                       "3": "Remaining city, hero, crowd, broadcast and special-setting work"},
            "within_phase": "Active candidates first, then descending block-reuse frequency, then source frame",
            "priority_is_quality_or_identity_evidence": False,
            "shared_foundation_gates": ["geometry_and_identity", "rig_deformation_and_contacts",
                                        "NPR_lines_and_shadows", "camera_and_space", "continuous_motion"],
            "blocker_sets": {
                "candidate_requires_QA": ["G1_graphics", "G2_motion_contact_camera", "scene_specific_completeness", "G3_full_film"],
                "foundation_and_scene_implementation": ["foundation_validation", "resource_validation",
                                                        "native_scene_implementation", "G1", "G2", "G3"],
            },
            "render_reuse_approved": False,
            "reuse_evidence_ref": sources.ref("analysis/reuse_candidates.json", "/conclusion"),
        },
        "routing": {"default_route": None, "default_final_route": None,
                    "unknown_range_policy": "ERROR_NO_PLACEHOLDER_OR_LEGACY_FALLBACK",
                    "all_paths_relative_to": "gravity/", "routes": routes},
        "validation": {},
        "segments": records,
    }
    manifest["validation"] = {**validate_manifest(manifest), **verify_source_bindings(manifest, sources)}
    return manifest


def serialize(manifest):
    """Readable metadata, one compact source-segment record per line."""
    header = {key: value for key, value in manifest.items() if key != "segments"}
    prefix = json.dumps(header, ensure_ascii=False, indent=2)[:-2]
    rows = ",\n".join("    " + json.dumps(record, ensure_ascii=False, separators=(",", ":"))
                       for record in manifest["segments"])
    return (prefix + ',\n  "segments": [\n' + rows + "\n  ]\n}\n").encode("utf-8")


def guard_prior_approvals(output):
    if not output.exists():
        return
    previous = json.loads(output.read_text())
    defaults = previous.get("segment_defaults", {})
    for record in previous.get("segments", []):
        qa = {**defaults.get("qa", {}), **record.get("qa", {})}
        implementation = {**defaults.get("implementation", {}), **record.get("implementation", {})}
        require(not any(qa.values()) and implementation.get("final_route_id") is None,
                "Existing ledger contains approvals; preserve and merge them explicitly instead of resetting")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verify deterministic manifest without writing")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    output = root / "production_manifest.json"
    try:
        manifest = build_manifest(root)
        raw = serialize(manifest)
        # Validate the persisted representation, not only the in-memory object.
        validate_manifest(json.loads(raw))
        if args.check:
            require(output.exists() and output.read_bytes() == raw,
                    "Manifest absent or stale; rerun generator after reviewing source changes")
        else:
            guard_prior_approvals(output)
            output.write_bytes(raw)
        print(json.dumps({"action": "CHECKED" if args.check else "GENERATED",
                          "path": str(output), "bytes": len(raw), "sha256": digest(raw),
                          "frozen_inputs_verified": len(manifest["frozen_inputs"]),
                          **manifest["validation"]}, ensure_ascii=False, indent=2))
    except (ValueError, KeyError, OSError, json.JSONDecodeError) as exc:
        print(f"Production manifest validation failed: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc


if __name__ == "__main__":
    main()
