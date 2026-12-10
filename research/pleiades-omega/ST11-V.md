# ST11-V acceptance (partial)
ST07 full source and chain reconstructed from remote files, matched local SHA-256, committed and read back with independently computed SHA-256:
- PLEIADES-ST07.py 72198 bytes 8f83c078e74ace842a8bf0f699ba3dee14340aa851f55b4f096f807f7aeffbee
- PLEIADES-ST07-chain.json 71032 bytes 0a0e937f9ee00c6ae21df8e3fd4e18fdffba5f4df413f7f8d791053225e79657
- build.py 1911 bytes 935fbce11e7e0fa4a53420d3d9f3ce5d2fc515c32dfb21f9d81025b3deee1802
ST08 codec committed and read back equal. Local WAV SHA256:
- ST08 fccdd4ae0f6f14886a3d7038e5fb71f8e974a880bd741663ebeec24c08fe16d3
- ST09 845b27c500884be952cfb9c1385c0002afd6e352508b1d69b34c26278d2e6316
- ST10 39ad5cdcbd625027e4b5a7d4d2c6f080fbc3ef276db3b6e83b50c06f3c05a467
New local test: existing ST10 encoder and ST11 decoder, payload b'cross-copy burst acceptance test'*100. Zero 100 or 4096 consecutive symbols starting after pilot: exact recovery. Zero 8192: rejected digest. This is repetition-code testing, not a new interleaver or universal guarantee.
WAV bytes not committed or remotely hash verified. Core unchanged. No merge, deployment, transmission or new workflow. Acceptance remains partial.
