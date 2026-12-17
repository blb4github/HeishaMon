# Firmware C — CurlyMoo native 255-slot Rules engine: on-device validation

**Date:** 2026-12-13. **Status:** experimental, successfully booted and loaded the local Rules configuration; prolonged runtime equivalence is still under observation. **Do not treat this as an official release.**

## Why Firmware C exists

The original 255-slot compact-bytecode prototype was submitted as [CurlyMoo/rules PR #19](https://github.com/CurlyMoo/rules/pull/19). CurlyMoo implemented the idea independently in upstream `main`, using unsigned variable-stack indices and explicit heap/string operand tags, while preserving **4-byte VM instructions**. He credited the idea and closed PR #19 without merging its commits.

- Firmware C source: [HeishaMon fork PR #11](https://github.com/blb4github/HeishaMon/pull/11), source commit `61f915edc12c164db5b63954d1030d9ad04819c3`.
- Rules-engine commit **actually built into C**: `a985712f5724ec341468b4da9efeefe5c43aa01b`. Upstream may advance afterwards; do not silently assume C includes later commits.
- Compared with Firmware B: `Alpha-2c788e2` (our original compact 255-slot implementation plus CurlyMoo's faster parser).
- Embedded firmware identifier: **`Alpha-C-61f915e`**.
- Binary: `HeishaMon-Alpha-C-61f915e-md5-ecf63c41f8888fc81ecc59fdae4ea42e.bin` (MD5 is of the final OTA binary).
- OTA MD5: `ecf63c41f8888fc81ecc59fdae4ea42e`; SHA-256: `8110351781b346d0287644fc74435a5dfcdb9c0b92210986fda4839ced20066f`.
- Build configuration, regression tests and checksum verification: [PR #11](https://github.com/blb4github/HeishaMon/pull/11).

## Hardware results

Real HeishaMon Large ESP32-S3 boot captures were analyzed on 2026-12-13.

| Firmware | Rules source | Variable slots | Sum of preparation + bytecode-generation times |
| --- | --- | ---: | ---: |
| A `Alpha-970c06d` | 2612.08 | 152 | 5,605.986 ms |
| B `Alpha-2c788e2` | 2612.08 | 152 | 419.675 ms (mean of 2 boots) |
| B `Alpha-2c788e2` | **2612.08b** | **157** | **417.938 ms** |
| C `Alpha-C-61f915e` | **2612.08b** | **157** | **424.554 ms** |

**Like-for-like B/C comparison:** same Rules **2612.08b**, 17 blocks and 157 slots. C measured **6.616 ms / 1.58% slower** than B on a single C boot. This small measured difference does not establish a statistically significant performance regression. Both are approximately thirteen times faster than the older A engine, although the A reference used the earlier **2612.08** Rules payload and so is not a strictly identical-content comparison to C.

In C: **17/17** Rules blocks successfully compiled, `System#Boot` executed, **157/255** slots reported, Rules mempool **13,260 / 32,768 bytes** (40.5%), and no Rules compilation errors identified. Ethernet, OpenTherm and heat-pump connectivity appeared functional at startup. These findings do **not** prove long-term stability or identical heat-pump commands under every condition.

The benchmark metric is the **sum of per-block reported preparation and bytecode generation durations**, not a wall-clock device reboot time or Rules execution-time benchmark.

For the controlled A/B comparison with 2612.08, see the [Firmware B benchmark report](https://github.com/blb4github/HeishaMon/blob/test/firmware-b-curlymoo-rules/docs/RULES-PARSER-BENCHMARK-20261213.md).

## Upstream and migration back to official HeishaMon

**As checked on 2026-12-13:**

1. CurlyMoo's native 255-slot implementation is on [CurlyMoo/rules `main`](https://github.com/CurlyMoo/rules). His own commit was `a985712`; subsequent upstream history may represent the same work with a different SHA (check `main` when integrating).
2. The oversized-jump protection is already implemented upstream; our [PR #20](https://github.com/CurlyMoo/rules/pull/20) was closed as superseded.
3. The **configurable extra GPIO** implementation, including ESP32-S3 **GPIO33–37** and input/output modes, was merged into [official HeishaMon PR #1027](https://github.com/heishamon/HeishaMon/pull/1027). No separate custom GPIO fork should be needed if the selected official build contains that integration and the required `gpio()` callback.
4. **OpenTherm** support is present in the official HeishaMon source. The local `%time` extension is **not actively used** by this Rules configuration and is not a reason to maintain a private build.
5. The remaining major dependency is an **official HeishaMon integration/release of the new CurlyMoo Rules engine**, followed by verification that our complete Rules configuration, GPIO33, OpenTherm and Panasonic control operate correctly on that exact official image. Do not equate 'merged to CurlyMoo/rules' with 'already present in official HeishaMon'.
6. Firmware C and earlier test builds remain available as rollback references; avoid merging a test-only PR into production.

## Open idea: MQTT-initiated parameterized Rules events

Tracked separately in [Rules issue #22](https://github.com/blb4github/HeishaMon-Rules-with-Opentherm-Thermostat/issues/22). Candidate only, **not implemented**:

- Topic `<base>/rules/call/SetSchedule`
- Payload `19.5,1080`
- Explicit opt-in Rules handler `on MQTT#SetSchedule($temp, $time) then ... end`

This would allow externally triggered, parameterized events without GPIO shims or unrestricted writes to global Rules variables. Design must cover MQTT subscription, validation, replay/retain, authorization, reentrancy, bounds and tests, and should be discussed upstream before implementation. This **is not a prerequisite** for migration to official firmware.
