# Budgets

Where each size number comes from. All count int8 weights, one byte per parameter. A row that rests on an assumption is only as good as that assumption.

| Number                    | Origin                                                                   |
| ------------------------- | ------------------------------------------------------------------------ |
| Core download, 150 MB     | **Assumed** in the first design. No device or user measurement behind it |
| Image backbone, 86 MB     | **Derived**: a ViT-B/16 has about 86 million parameters × 1 byte         |
| Other heads, 14 MB        | **Assumed**. No head is designed yet                                     |
| Text tower, 50 MB         | **Derived**: 150 − 86 − 14. It moves if any of them moves                |
