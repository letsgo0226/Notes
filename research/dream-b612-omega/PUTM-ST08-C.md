# ST08-C: canonical reversible integer encodings

`encode` maps a byte word w to 1 concatenated with its 8-bit symbols. Its
image is positive integers whose highest set bit index is divisible by eight;
`decode` rejects everything else and is a two-sided inverse on the image.
`rank` is onto all naturals: for length l use the block beginning at
(256^l−1)/255, and add the unsigned big-endian value. These disjoint contiguous
blocks partition the naturals, so subtraction of complete blocks supplies
`unrank`. Empty words and leading zero bytes are distinct and preserved.
These are host codecs, not precomputed table lookups or secret information.

Run `python3 -B verify_putm_st08c.py`; see `SHA256-PUTM-ST08-C.txt`.
