# What informed the coarse repair experiment

Lucas Lavor · 23 December 2026

This is a design review of the [official winners index](https://scrollprize.org/winners) through the December PHerc0358 announcement. The 39 award sections below are grouped by task. The index also credits foundational EduceLab tools. The review used the published descriptions. Only the explicitly identified software and data were run. Award amounts are not estimates of the value of this work.

| Award sections | Example or theme | Decision for Papyrus Guard |
|---|---|---|
| 2023 open source (April, November, December), segmentation tooling (June, October) | Scroll Viewer, Khartes and Volume Cartographer | Keep the original coordinates, record the inferred region and work on a copy. |
| 2023 ink challenge (July), follow-up (September), letters and ink (October), Grand Prize (December) | Ink benchmarks and the Nader, Farritor and Schilliger result | Distinguish recovering a surface from reading it. A lower distance error proves no letter. |
| 2024 open source (March through June) | Rendering, ink models, meshing and Volume Cartographer changes | Compare against the existing implementation and keep the command path intact. |
| 2024 open source (July through September) | Instances, segment browsing, fiber tracking | Use side-by-side CT context. Neighboring layers can be close enough to fool a distance metric. |
| 2024 open source (October through December), first automated segmentation (December) | Patch extraction and automated tracing | Retain observed samples. Hold out contiguous patches instead of isolated pixels. |
| 2025 open source (February, April, May, June, July) | William Stevens on stress and surface growth, Philip Allgaier on VC3D | Add a separate edge-length test. This is our own simple geometric diagnostic, not a reproduction of Stevens's metric. |
| 2025 First Title (May) | Interpretation of text | Require expert evidence before making any reading claim. |
| 2026 surface competition and open source (March) | Surface models and Paul Geiger's Scroll Slab Viewer | Inspect multiple slices at one location. |
| 2026 progress (May, June, July, August) | Ben Kyles and collaborators on ScrollFiesta, William Stevens on patches, validation and orientation work | Test different scales and show failed examples. No ScrollFiesta integration is claimed. |
| 2026 progress (September, October) | Samir Lerognon on fibers, Jaime Lomeli-Rodriguez on unwrapping | Keep independent layer evidence as an open requirement. Do not infer a correct winding from local smoothness. |
| 2026 progress (November) | Lerognon's ATLAS-15k, Adam Betka's HerculeX, HercUnwrap and Stevens's UV alignment | Test on ATLAS. Keep segmentation, local repair and downstream flattening separate. UV improvement remains unproven. |
| 2026 First Letters (October twice, November, December) | PHerc0343, 0306B, 0211, 0846A/B and 0358 | A test on the same manuscript is not a rediscovery or validation of its text. |

## Related villa changes

- [#3090](https://github.com/ScrollPrize/villa/pull/3090) by kingsgold is the direct numerical comparison. Run its separate Koiter entry point at the pinned snapshot. Report complete fills and errors separately. It wins on the fine set. The two approaches address different scales.
- [#2464](https://github.com/ScrollPrize/villa/pull/2464) and [#2476](https://github.com/ScrollPrize/villa/pull/2476) address initialization and spacing. Treat the stock baseline as version-specific.
- [#2790](https://github.com/ScrollPrize/villa/pull/2790) and [#2889](https://github.com/ScrollPrize/villa/pull/2889) illustrate scan support and drift checks. Human choices on CT slices are still subjective. Papyrus Guard has no automated sheet certification.
- [#3006](https://github.com/ScrollPrize/villa/pull/3006) motivates binding a decision to the surface being edited. The copy workflow verifies the decoded XYZ digest. It does not reproduce store-level revision handling.
- [#3008](https://github.com/ScrollPrize/villa/pull/3008) uses traced edges or overlapping surfaces. A useful next experiment would test against an independent overlapping trace after first checking registration and layer identity.

These are links to proposals and historical work. Only #3090 was run as a separate competitor in this supplement. No endorsement, merge status or cross-project compatibility is implied.
