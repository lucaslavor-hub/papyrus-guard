# Rights and attribution

LICENSE-MIT.txt covers original standalone code by Lucas Lavor. Existing Volume Cartographer material and combined upstream distributions remain subject to the upstream license (GPL-3.0, see https://github.com/ScrollPrize/villa/tree/main/volume-cartographer). This package does not relicense third-party work.

CT image credit — Vesuvius Challenge, CT Scans of Herculaneum Papyri, PHerc0009B, volume 20250521125136, published surface 20250919130642, https://scrollprize.org/data. Derived views, interpolation and overlays by Lucas Lavor. See https://creativecommons.org/licenses/by-nc/4.0/ and source-specific terms. Consult the original data terms before redistribution or commercial reuse. No raw CT blocks or mesh downloads are bundled. The MIT text excludes data, figures, and the paper.

Additional CT views in evidence/controlled.png and the paper use PHerc0139 (044 and 045), PHerc0211, PHerc0306B, PHerc0343, PHerc0814 and PHerc1667. Volume and segment identifiers are listed in assay/urls.json and holdout/urls.json. The same scan attribution and source-specific terms apply.

Prior ATLAS-15k results credit Samir Lerognon, https://huggingface.co/datasets/Qualzz20/ATLAS-15k. Koiter comparator credit kingsgold, ScrollPrize/villa PR 3090. The upstream source for the patch is fetched separately at reproduction time.

The paris4/ study uses Vesuvius Challenge PHercParis4 scan 20260411134726 and meshes 20260623143441-w038-045 and 20260701183126-w038-045. CT map and overlays by Lucas Lavor, CC BY-NC 4.0 where applicable. The code license excludes these data and images. ScrollPrize/villa #2923 documents the defect. The benchmark calls #3120 at beae556abbed2cfef86d4954eeef830610ce3239 separately and does not redistribute that implementation.

The paris4/relay viewer and screenshots include downsampled new_canon_autoresearch_recipe predictions from the Vesuvius Challenge for PHercParis4 20260623143441-w038-045 and 20260701183126-w038-045. Derived registration, comparisons and overlays by Lucas Lavor, CC BY-NC 4.0 where applicable. Data and images are outside the MIT code license. The optional line analysis calls Apoorv Darshan's MIT-licensed inkwind at d2065ea894522ca7b06735494f32d8fb551b7b37 separately. Source https://github.com/apoorvdarshan/inkwind.

The relay consistency study uses Chase Hendrick's letterclass-v1 image classifier from https://github.com/ChaseHendrick/Scrolls. Published tables are derived measurements by Lucas Lavor on Vesuvius Challenge data, CC BY-NC 4.0 where applicable. No third-party weights or classifier source are bundled.
