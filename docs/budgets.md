# Budgets

Where each size number comes from. All count int8 weights, one byte per parameter. A row that rests on an assumption is only as good as that assumption.

| Number                    | Origin                                                                   |
| ------------------------- | ------------------------------------------------------------------------ |
| Core download, 150 MB     | **Assumed** in the first design. No device or user measurement behind it |
| Image backbone, 86 MB     | **Derived**: a ViT-B/16 has about 86 million parameters × 1 byte         |
| Other heads, 14 MB        | **Assumed**. No head is designed yet                                     |
| Text tower, 50 MB         | **Derived**: 150 − 86 − 14. It moves if any of them moves                |

## Measured so far

| Part                               | Size     | Origin                                                            |
| ---------------------------------- | -------- | ----------------------------------------------------------------- |
| Text tower weights                 | 46.9 MB  | **Measured** in experiment 004: 64,000 word pieces and 12 layers  |
| Text pack, one language and English | 25.3 MB | **Measured** in experiment 009, with tokenizer, mean of four packs |
| Text tower with its tokenizer      | 48.4 MB  | **Derived**: 46.9 + 1.5 MB, the size of the tokenizer file        |
| One photo vector, on the device    | 768 B    | **Measured** in experiment 012: 512 cost Portuguese too much      |
| Vectors for 100,000 photos         | 77 MB    | **Derived**: 100,000 × 768 bytes. Not part of the download        |
