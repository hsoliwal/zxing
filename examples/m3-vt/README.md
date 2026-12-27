<!-- SPDX-License-Identifier: Apache-2.0 -->
# Local ZXING example

Supply a consented, locally cropped sign and a host-approved, case-sensitive alias map. Only QR codes up to four million pixels are decoded. A match returns a catalogue key. Never treat a sign as proof of presence or authority. Discard the crop after processing.

Run `python3 check.py` with JDK 21 to exercise the policy against tiny test doubles. For an additional byte-for-byte source check, pass the path to a local [pinned checkout](https://github.com/zxing/zxing/tree/9ffe6068c4d625d43d137f3dbac864336a472a02) as the sole argument. The checks never install dependencies or contact a service. SDK integration and real input quality require separate qualification.
