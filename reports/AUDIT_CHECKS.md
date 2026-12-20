# Automated audit checks

Сформировано: 2026-12-19T18:10:35

Команда: `python3 scripts/run_audit.py` --engine-dir /tmp/opencode/RecoilEngine

| Шаг | Код возврата | Время, с | Статус |
|---|---:|---:|---|
| `validate_inventory` | 0 | 0.12 | OK |
| `generate_docs` | 0 | 0.29 | OK |
| `generate_projects_docs` | 0 | 0.09 | OK |
| `update_nav` | 0 | 0.12 | OK |
| `check_examples` | 0 | 0.58 | OK |
| `generate_coverage` | 0 | 0.47 | OK |
| `check_docs` | 0 | 1.76 | OK |
| `check_stale_docs` | 0 | 0.09 | OK |
| `unittest` | 0 | 2.95 | OK |
| `verify_source_links` | 0 | 0.5 | OK |
| `mkdocs_build_strict` | 0 | 49.85 | OK |

## validate_inventory

Команда: `/home/linuxbrew/.linuxbrew/opt/python@3.14/bin/python3.14 scripts/validate_inventory.py`

Код возврата: `0`; время: 0.12 с.

```text
Inventory validation OK: 12 files checked, 0 warning(s).
```

## generate_docs

Команда: `/home/linuxbrew/.linuxbrew/opt/python@3.14/bin/python3.14 scripts/generate_docs.py`

Код возврата: `0`; время: 0.29 с.

```text
Generated 118 reference pages.
```

## generate_projects_docs

Команда: `/home/linuxbrew/.linuxbrew/opt/python@3.14/bin/python3.14 scripts/generate_projects_docs.py`

Код возврата: `0`; время: 0.09 с.

```text
Generated 29 project/template pages from 26 projects.
```

## update_nav

Команда: `/home/linuxbrew/.linuxbrew/opt/python@3.14/bin/python3.14 scripts/update_nav.py`

Код возврата: `0`; время: 0.12 с.

```text
Updated mkdocs.yml nav (51 top-level entries).
```

## check_examples

Команда: `/home/linuxbrew/.linuxbrew/opt/python@3.14/bin/python3.14 scripts/check_examples.py`

Код возврата: `0`; время: 0.58 с.

```text
Projects found: 26/26; templates: 2; s3o examples: 1
Checked: Lua=305 (errors 0), Python=42, JSON=32
Examples checks OK.
```

## generate_coverage

Команда: `/home/linuxbrew/.linuxbrew/opt/python@3.14/bin/python3.14 scripts/generate_coverage.py`

Код возврата: `0`; время: 0.47 с.

```text
Coverage report generated:
  pages: 553 (generated 147, authored 406)
  Lua API entries: 1674/1674 (100.0%)
  call-ins: 175/175; constants: 966; config: 348
  subsystems: 15/15; examples: 26/26 (runtime 26)
  known gaps: 5
```

## check_docs

Команда: `/home/linuxbrew/.linuxbrew/opt/python@3.14/bin/python3.14 scripts/check_docs.py`

Код возврата: `0`; время: 1.76 с.

```text
Markdown files: 553 (generated: 147, authored: 406)
Relative links/images checked: 10445
Pages with pinned source/commit links: 520; with statuses: 487; with Mermaid: 112; with lesson nav: 129; with collapsibles: 445; words: 1334475
Documentation checks OK.
```

## check_stale_docs

Команда: `/home/linuxbrew/.linuxbrew/opt/python@3.14/bin/python3.14 scripts/check_stale_docs.py`

Код возврата: `0`; время: 0.09 с.

```text
No stale pinned source links found.
```

## unittest

Команда: `/home/linuxbrew/.linuxbrew/opt/python@3.14/bin/python3.14 -m unittest discover -s tests -v`

Код возврата: `0`; время: 2.95 с.

```text
wrote /tmp/tmp7yqm4dkx/cube.s3o (1047 bytes): pieces=1, vertices=24, indices=36, effective radius=13.856
wrote /tmp/tmp1pdadetk/cube.s3o (1047 bytes): pieces=1, vertices=24, indices=36, effective radius=13.856

test_cpp_reader_compiles_and_validates (test_s3o.TestCppReader.test_cpp_reader_compiles_and_validates) ... ok
test_cli_info_validate_roundtrip_convert (test_s3o.TestS3OConversionAndCLI.test_cli_info_validate_roundtrip_convert) ... ok
test_examples_run (test_s3o.TestS3OConversionAndCLI.test_examples_run) ... ok
test_json_dict_roundtrip (test_s3o.TestS3OConversionAndCLI.test_json_dict_roundtrip) ... ok
test_obj_conversion (test_s3o.TestS3OConversionAndCLI.test_obj_conversion) ... ok
test_array_offsets_out_of_bounds (test_s3o.TestS3OCorruptedFiles.test_array_offsets_out_of_bounds) ... ok
test_bad_magic (test_s3o.TestS3OCorruptedFiles.test_bad_magic) ... ok
test_cycles_and_shared_pieces (test_s3o.TestS3OCorruptedFiles.test_cycles_and_shared_pieces) ... ok
test_piece_negative_counts (test_s3o.TestS3OCorruptedFiles.test_piece_negative_counts) ... ok
test_root_offset_out_of_bounds (test_s3o.TestS3OCorruptedFiles.test_root_offset_out_of_bounds) ... ok
test_too_many_pieces_limit (test_s3o.TestS3OCorruptedFiles.test_too_many_pieces_limit) ... ok
test_truncated_header (test_s3o.TestS3OCorruptedFiles.test_truncated_header) ... ok
test_unterminated_strings (test_s3o.TestS3OCorruptedFiles.test_unterminated_strings) ... ok
test_hierarchy_example_and_flatten_order (test_s3o.TestS3OHierarchyAndPrimitives.test_hierarchy_example_and_flatten_order) ... ok
test_primitive_types_quads_strips_and_triangulation (test_s3o.TestS3OHierarchyAndPrimitives.test_primitive_types_quads_strips_and_triangulation) ... ok
test_reparent_piece_preserves_position_and_rejects_bad_moves (test_s3o.TestS3OHierarchyAndPrimitives.test_reparent_piece_preserves_position_and_rejects_bad_moves) ... ok
test_validator_reports_errors_and_warnings (test_s3o.TestS3OHierarchyAndPrimitives.test_validator_reports_errors_and_warnings) ... ok
test_empty_piece_and_empty_textures (test_s3o.TestS3OLayoutAndIO.test_empty_piece_and_empty_textures) ... ok
test_header_offsets_and_values (test_s3o.TestS3OLayoutAndIO.test_header_offsets_and_values) ... ok
test_piece_and_vertex_offsets (test_s3o.TestS3OLayoutAndIO.test_piece_and_vertex_offsets) ... ok
test_roundtrip_cube_example (test_s3o.TestS3OLayoutAndIO.test_roundtrip_cube_example) ... ok
test_roundtrip_simple_and_canonical_stability (test_s3o.TestS3OLayoutAndIO.test_roundtrip_simple_and_canonical_stability) ... ok
test_struct_sizes_match_engine (test_s3o.TestS3OLayoutAndIO.test_struct_sizes_match_engine) ... ok
test_unicode_and_arbitrary_name_bytes_roundtrip (test_s3o.TestS3OLayoutAndIO.test_unicode_and_arbitrary_name_bytes_roundtrip) ... ok
test_find_call_args (test_tooling.TestBuildInventoryHelpers.test_find_call_args) ... ok
test_mask_source_keep_strings (test_tooling.TestBuildInventoryHelpers.test_mask_source_keep_strings) ... ok
test_mask_source_keeps_length_and_newlines (test_tooling.TestBuildInventoryHelpers.test_mask_source_keeps_length_and_newlines) ... ok
test_normalize_function_names (test_tooling.TestBuildInventoryHelpers.test_normalize_function_names) ... ok
test_parse_typed_token_complex (test_tooling.TestBuildInventoryHelpers.test_parse_typed_token_complex) ... ok
test_split_chunks (test_tooling.TestBuildInventoryHelpers.test_split_chunks) ... ok
test_compare_tiny_inventories (test_tooling.TestCompareVersions.test_compare_tiny_inventories) ... ok
test_function_entry_separates_sections_and_sources (test_tooling.TestGenerateDocsRendering.test_function_entry_separates_sections_and_sources) ... ok
test_method_and_callin_examples (test_tooling.TestGenerateDocsRendering.test_method_and_callin_examples) ... ok

----------------------------------------------------------------------
Ran 33 tests in 2.865s

OK
```

## verify_source_links

Команда: `/home/linuxbrew/.linuxbrew/opt/python@3.14/bin/python3.14 scripts/verify_source_links.py --engine-dir /tmp/opencode/RecoilEngine`

Код возврата: `0`; время: 0.5 с.

```text
Pinned source links scanned: 14998
Checked source files: 14986 references; line ranges validated: 14293
Source links OK.
```

## mkdocs_build_strict

Команда: `/tmp/opencode/venv/bin/mkdocs build --strict --site-dir /tmp/opencode/recoil-docs-audit-site`

Код возврата: `0`; время: 49.85 с.

```text
[33m │  [1mMaterial for MkDocs reaches end of life on May 5, 2027.[0m
[33m │[0m  Critical fixes and security updates continue until that date.
[33m │[0m
[33m │[0m  Zensical is its maintained successor, built by the same team.
[33m │[0m  Try it alongside MkDocs with your existing mkdocs.yml:
[33m │[0m  [36m[4mhttps://zensical.org/docs/compatibility/mkdocs/migration/[0m

[90m  To disable this warning, set NO_MKDOCS_2_WARNING=1.[0m

INFO    -  Cleaning site directory
INFO    -  Building documentation to directory: /tmp/opencode/recoil-docs-audit-site
INFO    -  Documentation built in 49.38 seconds
```

