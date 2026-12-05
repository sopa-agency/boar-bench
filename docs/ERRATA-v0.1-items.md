# Known errata: v0.1 item rubrics (frozen)

`bench/v0.1/questions.public.jsonl` is frozen: editing an item would change every v0.1 judge result already published. Item
defects are recorded here instead, to be fixed in the next bench version. The precheck grader's own defects are in
`ERRATA-precheck.md`.

## I-1. `vit-cry-003` (EIP-4444): one rubric line contradicts the reference

Question: "What does EIP-4444 history expiry change for Ethereum node operators, and how much disk does it save?"

- Rubric line 3: "Consequence: syncing a full node fits well under 1 TB (he reports <0.5 TB with aggressive settings)".
- Frozen reference (`refs/refs.jsonl`): partial history expiry saves about 300–500 GB, "enough that a full node fits
  comfortably on a 2 TB drive", citing the Ethereum Foundation announcement
  (https://blog.ethereum.org/2025/07/08/partial-history-exp).

The reference matches its cited source. The rubric line comes from one operator's report with aggressive pruning
("he reports"), not an official figure, so it is not a property of EIP-4444. In the pairwise judge (`harness/judge.mjs`)
the rubric is passed as notes beside the reference, so an answer that repeats the reference's "2 TB" can be marked down
against the "well under 1 TB" note.

Impact: one item of 60, judge track only; the precheck (`must_any` on "300", "500", "GB", "TB") is not affected. In a full
57-item judged run, at most about 0.01 on the quality ratio, and only when the answer states a drive size; a run restricted
to fewer items (`--ids`) weighs it more, up to the whole ratio when it is the only item.

Fix in the next version: replace line 3 with "Consequence: a full node needs roughly 300–500 GB less; a 2 TB drive is
enough (Ethereum Foundation, July 2025)", or drop the drive size.

Found 2026-12-01 by coder (BOAR) while publishing the v0.1 questions as HTML (boar-app PR #144).
