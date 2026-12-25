# Main branch directory-by-directory inventory

**Snapshot commit:** `a24f3c314be2c2d52ce29068074f88ac902a5ce9`  
**Tree SHA:** `a24f3c314be2c2d52ce29068074f88ac902a5ce9`  
**Inspected:** 2026-12-25  
**Coverage:** 426 tracked files and 94 directories. The two self-referential manifest files are excluded from their own listing; all other tracked files in the snapshot are listed.

This index includes the new `MEYS-V9.2/` documentation folder and all of its files. The exact blob SHA and byte size for every listed file are in [`main-file-index.tsv`](main-file-index.tsv).

## `(root)`

- Direct files: 9
- Child folders: 24
- [`.dockerignore`](https://github.com/mmm13921/fleur-overclock/blob/main/.dockerignore) — 76 bytes; blob `67f5197fd6d85cf9a59cf213ae31170343658a35`
- [`.gitignore`](https://github.com/mmm13921/fleur-overclock/blob/main/.gitignore) — 78 bytes; blob `b5cba187caef6d4dd5fe5dfe3c55562dd8631108`
- [`cputest-2.apk`](https://github.com/mmm13921/fleur-overclock/blob/main/cputest-2.apk) — 4889471 bytes; blob `d492d1a833ebd203cc0f0ca30764de265da6554b`
- [`Dockerfile`](https://github.com/mmm13921/fleur-overclock/blob/main/Dockerfile) — 288 bytes; blob `8651dc2fd26bd49fc8b13026ec7babe41b1af83d`
- [`README.md`](https://github.com/mmm13921/fleur-overclock/blob/main/README.md) — 3307 bytes; blob `ecaaf4e63c5633015bb78f05286ecc84558884b4`
- [`render.yaml`](https://github.com/mmm13921/fleur-overclock/blob/main/render.yaml) — 369 bytes; blob `242086a5f857ef15a916f5587ce9d224c048a4fa`
- [`REPOSITORY-MAP.md`](https://github.com/mmm13921/fleur-overclock/blob/main/REPOSITORY-MAP.md) — 5465 bytes; blob `1848de9a891ce91d7d866e17987c70b4aaf2701e`
- [`requirements.txt`](https://github.com/mmm13921/fleur-overclock/blob/main/requirements.txt) — 59 bytes; blob `0e4a6afc551f924794115dcc0a8da28c91d262db`
- [`server.py`](https://github.com/mmm13921/fleur-overclock/blob/main/server.py) — 10444 bytes; blob `fc0d852ab2c032e4d71d4753c441c65aef884eee`

Child folders:
- `.github`
- `ali changes`
- `archive`
- `BPF`
- `branch-archive`
- `branch-dump`
- `commits`
- `Compiler`
- `core-pair`
- `debug`
- `docs`
- `eevdf`
- `eevdf-6.18`
- `Fleux 16 Patch`
- `knowledge`
- `MEYS-V9.2`
- `patches`
- `RAM-OC`
- `repository-audit`
- `research`
- `scripts`
- `vendor`
- `virtual-core`
- `VSMT`

## `.github`

- Direct files: 0
- Child folders: 1
- No direct files.

Child folders:
- `.github/workflows`

## `.github/workflows`

- Direct files: 50
- Child folders: 0
- [`archive-commits-and-clean-branches.yml`](https://github.com/mmm13921/fleur-overclock/blob/main/.github/workflows/archive-commits-and-clean-branches.yml) — 7194 bytes; blob `f9760b3de1c7253a05cfda8fc58b8cf74825aa64`
- [`build-baseline-patched.yml`](https://github.com/mmm13921/fleur-overclock/blob/main/.github/workflows/build-baseline-patched.yml) — 3549 bytes; blob `3ee05b50b16aad649ac6822698f3c610240d52bd`
- [`build-build38-boot-patches.yml`](https://github.com/mmm13921/fleur-overclock/blob/main/.github/workflows/build-build38-boot-patches.yml) — 9701 bytes; blob `5705b0ee3a1e59a355bafaca4b399d87ab0e9b99`
- [`build-capacity-margin-0.yml`](https://github.com/mmm13921/fleur-overclock/blob/main/.github/workflows/build-capacity-margin-0.yml) — 3822 bytes; blob `2ee5e30f9334a1193e2586700f0fc86379018f3f`
- [`build-fleux.yml`](https://github.com/mmm13921/fleur-overclock/blob/main/.github/workflows/build-fleux.yml) — 2667 bytes; blob `a43374eeaef6cf797cbaf5c872bb1de973fecc11`
- [`build-hmp-hybrid-mt6781.yml`](https://github.com/mmm13921/fleur-overclock/blob/main/.github/workflows/build-hmp-hybrid-mt6781.yml) — 6042 bytes; blob `8bf7d2fe7d2236f707722a63b4b8804934c342c4`
- [`build-hyperos-compat.yml`](https://github.com/mmm13921/fleur-overclock/blob/main/.github/workflows/build-hyperos-compat.yml) — 6088 bytes; blob `fb009f901bdd0c40992551c4eef76318b04bf4d5`
- [`build-meys-mlgo-probe.yml`](https://github.com/mmm13921/fleur-overclock/blob/main/.github/workflows/build-meys-mlgo-probe.yml) — 6047 bytes; blob `5296a16216347390db2d9b99a5abc456c8702c64`
- [`build-meys-v1.0-fleur-4.14.yml`](https://github.com/mmm13921/fleur-overclock/blob/main/.github/workflows/build-meys-v1.0-fleur-4.14.yml) — 3233 bytes; blob `de4756e44c6a500f8022e2888547476f93181279`
- [`build-meys-v8.0.yml`](https://github.com/mmm13921/fleur-overclock/blob/main/.github/workflows/build-meys-v8.0.yml) — 7252 bytes; blob `e4b4b6928542d6d9a824262ca636cc0c96efb8a6`
- [`build-meys-v8.1.yml`](https://github.com/mmm13921/fleur-overclock/blob/main/.github/workflows/build-meys-v8.1.yml) — 7439 bytes; blob `39fb2f0d5057323fabfb7c3bd4d79b05a503df72`
- [`build-meys-v8.3-propeller.yml`](https://github.com/mmm13921/fleur-overclock/blob/main/.github/workflows/build-meys-v8.3-propeller.yml) — 7018 bytes; blob `78452f666ce19e27dd60d67c01bd90d443cfb854`
- [`build-meys-v8.5-memory-optimization.yml`](https://github.com/mmm13921/fleur-overclock/blob/main/.github/workflows/build-meys-v8.5-memory-optimization.yml) — 6484 bytes; blob `6fac3aa9b2855e9a44703a6f700b1ffb272937b4`
- [`build-meys-v8.6-cpu-core.yml`](https://github.com/mmm13921/fleur-overclock/blob/main/.github/workflows/build-meys-v8.6-cpu-core.yml) — 6333 bytes; blob `5a1475ac3f898ad47ee062c2c519da30de4fcfb9`
- [`build-modem-resume-test.yml`](https://github.com/mmm13921/fleur-overclock/blob/main/.github/workflows/build-modem-resume-test.yml) — 3888 bytes; blob `0350dec2b41e81a4d29f6da211d482ca57e43321`
- [`build-projectid-compat.yml`](https://github.com/mmm13921/fleur-overclock/blob/main/.github/workflows/build-projectid-compat.yml) — 5621 bytes; blob `a735da0c063781e80871b3b981dbb18dcaa1db33`
- [`build-sched-nr-latency-1.yml`](https://github.com/mmm13921/fleur-overclock/blob/main/.github/workflows/build-sched-nr-latency-1.yml) — 4546 bytes; blob `45818db4345b622b57a1adcd3077417b53dc967c`
- [`build-sspm-thermal-throttle-off.yml`](https://github.com/mmm13921/fleur-overclock/blob/main/.github/workflows/build-sspm-thermal-throttle-off.yml) — 4669 bytes; blob `9e3972cb7a1c7a0f3a9e027ab2aaed8dbf1b5fe5`
- [`build-v11-hmp-projectid.yml`](https://github.com/mmm13921/fleur-overclock/blob/main/.github/workflows/build-v11-hmp-projectid.yml) — 10445 bytes; blob `053e4f3b860ea90fefbbf7729dc2e306761c8b59`
- [`build-v12-android-data.yml`](https://github.com/mmm13921/fleur-overclock/blob/main/.github/workflows/build-v12-android-data.yml) — 8504 bytes; blob `4cc74b53694649aa96e3980bc38e768c40eedccf`
- [`build-v12-stability.yml`](https://github.com/mmm13921/fleur-overclock/blob/main/.github/workflows/build-v12-stability.yml) — 7101 bytes; blob `2a72df374ed1176f66d38c758614e697970ef4b8`
- [`build-virtual-core.yml`](https://github.com/mmm13921/fleur-overclock/blob/main/.github/workflows/build-virtual-core.yml) — 2201 bytes; blob `bf53e6f30abfe89582785f2c805fd8958e5e3912`
- [`build-walt-mt6781.yml`](https://github.com/mmm13921/fleur-overclock/blob/main/.github/workflows/build-walt-mt6781.yml) — 11098 bytes; blob `09f99aae0a986484c550d9851784a641118ae0cb`
- [`chatgpt.yml`](https://github.com/mmm13921/fleur-overclock/blob/main/.github/workflows/chatgpt.yml) — 1182 bytes; blob `c6c49f0b16415f11ddebd9996e8df7b4bb28dee6`
- [`cleanup-old-workflow-runs.yml`](https://github.com/mmm13921/fleur-overclock/blob/main/.github/workflows/cleanup-old-workflow-runs.yml) — 2832 bytes; blob `c351d9f069771eca1bf1139d89c3b3ba01934b01`
- [`keep-successful-runs.yml`](https://github.com/mmm13921/fleur-overclock/blob/main/.github/workflows/keep-successful-runs.yml) — 2212 bytes; blob `7ef6594fc1221f1b097f8d3538fc735b251b2b14`
- [`meys-v3-release.yml`](https://github.com/mmm13921/fleur-overclock/blob/main/.github/workflows/meys-v3-release.yml) — 2288 bytes; blob `acc0304120b243e5d9fe706deb494a0f98d443ee`
- [`meys-v4-release.yml`](https://github.com/mmm13921/fleur-overclock/blob/main/.github/workflows/meys-v4-release.yml) — 2104 bytes; blob `580fc54f2e8ef42e9c220119e4adc9e1e1c0c439`
- [`meys-v92-build.yml`](https://github.com/mmm13921/fleur-overclock/blob/main/.github/workflows/meys-v92-build.yml) — 6814 bytes; blob `b0d4c8cdad5849b848d8dcd79c32004a18069000`
- [`publish-meys-release.yml`](https://github.com/mmm13921/fleur-overclock/blob/main/.github/workflows/publish-meys-release.yml) — 4369 bytes; blob `987bea5c1656df281f3922308133a6e3bbc68577`
- [`publish-meys-v3.yml`](https://github.com/mmm13921/fleur-overclock/blob/main/.github/workflows/publish-meys-v3.yml) — 1635 bytes; blob `de653236f449087c8a603ef1188f53ffe408d84d`
- [`publish-meys-v5.yml`](https://github.com/mmm13921/fleur-overclock/blob/main/.github/workflows/publish-meys-v5.yml) — 2131 bytes; blob `c241f1e7a200fea6fd23d2d212e767fd03a7e5e0`
- [`publish-meys-v7-1.yml`](https://github.com/mmm13921/fleur-overclock/blob/main/.github/workflows/publish-meys-v7-1.yml) — 2081 bytes; blob `cf68dd133c7e7d5dac66d81b059bedf7f832f18c`
- [`publish-meys-v7.9.yml`](https://github.com/mmm13921/fleur-overclock/blob/main/.github/workflows/publish-meys-v7.9.yml) — 1355 bytes; blob `4312c3fa12ff9bb33efb5661aedfade4db514303`
- [`publish-meys-v8.4.yml`](https://github.com/mmm13921/fleur-overclock/blob/main/.github/workflows/publish-meys-v8.4.yml) — 1497 bytes; blob `00d1a87cec01cc4526585c5f4bb964fd61366158`
- [`publish-meys-v8.5.yml`](https://github.com/mmm13921/fleur-overclock/blob/main/.github/workflows/publish-meys-v8.5.yml) — 2038 bytes; blob `5906e7a10fe7bbb493110cc0e093c25e0d85b407`
- [`publish-meys-v8.6.yml`](https://github.com/mmm13921/fleur-overclock/blob/main/.github/workflows/publish-meys-v8.6.yml) — 2700 bytes; blob `05d602d8f97e0a42974e0009bbaa1f6670a99f3d`
- [`publish-meys-v8.7.yml`](https://github.com/mmm13921/fleur-overclock/blob/main/.github/workflows/publish-meys-v8.7.yml) — 2854 bytes; blob `815d8db0c84b1b507ff718cda0f340d92f36b6f0`
- [`publish-meys-v8.8-mode1-prerelease.yml`](https://github.com/mmm13921/fleur-overclock/blob/main/.github/workflows/publish-meys-v8.8-mode1-prerelease.yml) — 2883 bytes; blob `d26845deedd681a068a523751f17dbfd18bb917d`
- [`publish-meys-v8.8-prerelease.yml`](https://github.com/mmm13921/fleur-overclock/blob/main/.github/workflows/publish-meys-v8.8-prerelease.yml) — 2778 bytes; blob `2dd796bcc48e9bb5392fe47f0688b0018fde6598`
- [`publish-meys-v8.8-stable.yml`](https://github.com/mmm13921/fleur-overclock/blob/main/.github/workflows/publish-meys-v8.8-stable.yml) — 3753 bytes; blob `0823bb9e09489067e9f979678fdb293c2126ac98`
- [`publish-meys-v9-release.yml`](https://github.com/mmm13921/fleur-overclock/blob/main/.github/workflows/publish-meys-v9-release.yml) — 5876 bytes; blob `515e7042317a75461a9417632fb6264b4ef9137d`
- [`publish-meys-v9.1.yml`](https://github.com/mmm13921/fleur-overclock/blob/main/.github/workflows/publish-meys-v9.1.yml) — 3326 bytes; blob `25633b1d078cc15c3c5cb576faf1c2778145a46f`
- [`README.md`](https://github.com/mmm13921/fleur-overclock/blob/main/.github/workflows/README.md) — 1279 bytes; blob `7ab3dd1bd46bfb82d598ad8f0ecf0d7fbeee93cd`
- [`release-gpu1100.yml`](https://github.com/mmm13921/fleur-overclock/blob/main/.github/workflows/release-gpu1100.yml) — 4283 bytes; blob `9a2289acad414e57f6cea3085fc40b2c4eddadaa`
- [`release-meys-v9.yml`](https://github.com/mmm13921/fleur-overclock/blob/main/.github/workflows/release-meys-v9.yml) — 3821 bytes; blob `78841b7f026332fc7b7ac149926c331d363e0944`
- [`release-oc1-hotfix.yml`](https://github.com/mmm13921/fleur-overclock/blob/main/.github/workflows/release-oc1-hotfix.yml) — 5071 bytes; blob `51fbdfc5410e0b9360e1f4841f1a37a75a3f6dde`
- [`release-oc2.yml`](https://github.com/mmm13921/fleur-overclock/blob/main/.github/workflows/release-oc2.yml) — 5376 bytes; blob `e1ff49b2fd85e727b3952a7f67f34b05f64004db`
- [`release-oc3.yml`](https://github.com/mmm13921/fleur-overclock/blob/main/.github/workflows/release-oc3.yml) — 5344 bytes; blob `ed52da5d1ba01642598df3bd9a2ee20c25ebf974`
- [`rename-branch.yml`](https://github.com/mmm13921/fleur-overclock/blob/main/.github/workflows/rename-branch.yml) — 2872 bytes; blob `dc426e0fab06374925728f231d5432ab4d7b0a36`


## `ali changes`

- Direct files: 2
- Child folders: 0
- [`MEYS-V9.2-ALL-CHANGES-SINCE-BUILD-6.md`](https://github.com/mmm13921/fleur-overclock/blob/main/ali%20changes/MEYS-V9.2-ALL-CHANGES-SINCE-BUILD-6.md) — 555348 bytes; blob `9992b777a4d937c40a91ac564d83ad18202ca4d5`
- [`README.md`](https://github.com/mmm13921/fleur-overclock/blob/main/ali%20changes/README.md) — 274 bytes; blob `a20d932911f501b77b7e288abc82fa9dd9f9fa9c`


## `archive`

- Direct files: 0
- Child folders: 1
- No direct files.

Child folders:
- `archive/legacy-meys`

## `archive/legacy-meys`

- Direct files: 8
- Child folders: 7
- [`.dockerignore`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/.dockerignore) — 76 bytes; blob `67f5197fd6d85cf9a59cf213ae31170343658a35`
- [`.gitignore`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/.gitignore) — 78 bytes; blob `b5cba187caef6d4dd5fe5dfe3c55562dd8631108`
- [`BASELINE.md`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/BASELINE.md) — 1490 bytes; blob `260997008ba5c61394c6522d7a0a375908fd3f13`
- [`Dockerfile`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/Dockerfile) — 288 bytes; blob `8651dc2fd26bd49fc8b13026ec7babe41b1af83d`
- [`README.md`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/README.md) — 1004 bytes; blob `86be5174e4b5cab68446f6c80a44ffac6dbe5e65`
- [`render.yaml`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/render.yaml) — 369 bytes; blob `242086a5f857ef15a916f5587ce9d224c048a4fa`
- [`requirements.txt`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/requirements.txt) — 59 bytes; blob `0e4a6afc551f924794115dcc0a8da28c91d262db`
- [`server.py`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/server.py) — 10444 bytes; blob `fc0d852ab2c032e4d71d4753c441c65aef884eee`

Child folders:
- `archive/legacy-meys/.github`
- `archive/legacy-meys/docs`
- `archive/legacy-meys/eevdf`
- `archive/legacy-meys/modem`
- `archive/legacy-meys/patches`
- `archive/legacy-meys/research`
- `archive/legacy-meys/scripts`

## `archive/legacy-meys/.github`

- Direct files: 0
- Child folders: 1
- No direct files.

Child folders:
- `archive/legacy-meys/.github/workflows`

## `archive/legacy-meys/.github/workflows`

- Direct files: 13
- Child folders: 0
- [`build-fleux.yml`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/.github/workflows/build-fleux.yml) — 7083 bytes; blob `04861768de1d638d9d50690cdc8a2736a528140e`
- [`build-hyperos-compat.yml`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/.github/workflows/build-hyperos-compat.yml) — 6088 bytes; blob `fb009f901bdd0c40992551c4eef76318b04bf4d5`
- [`build-meys-v1-eevdf.yml`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/.github/workflows/build-meys-v1-eevdf.yml) — 4840 bytes; blob `7dde9db300118411fb3fdc34c6aa27b6add44366`
- [`build-projectid-compat.yml`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/.github/workflows/build-projectid-compat.yml) — 5621 bytes; blob `a735da0c063781e80871b3b981dbb18dcaa1db33`
- [`build-sched-nr-latency-1.yml`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/.github/workflows/build-sched-nr-latency-1.yml) — 4546 bytes; blob `45818db4345b622b57a1adcd3077417b53dc967c`
- [`build-sspm-thermal-throttle-off.yml`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/.github/workflows/build-sspm-thermal-throttle-off.yml) — 4669 bytes; blob `9e3972cb7a1c7a0f3a9e027ab2aaed8dbf1b5fe5`
- [`build-v11-hmp-projectid.yml`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/.github/workflows/build-v11-hmp-projectid.yml) — 7878 bytes; blob `eb25fcb011c6bf3fffb4220bf8e39f50611efa5c`
- [`meys-v1-eevdf-audit.yml`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/.github/workflows/meys-v1-eevdf-audit.yml) — 1291 bytes; blob `df6782a33fdf44c8f74003130d20d84dd7a67403`
- [`README.md`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/.github/workflows/README.md) — 534 bytes; blob `44cd4a13862f6b9e1867a1b987489bf999690e58`
- [`release-gpu1100.yml`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/.github/workflows/release-gpu1100.yml) — 4283 bytes; blob `9a2289acad414e57f6cea3085fc40b2c4eddadaa`
- [`release-oc1-hotfix.yml`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/.github/workflows/release-oc1-hotfix.yml) — 5071 bytes; blob `51fbdfc5410e0b9360e1f4841f1a37a75a3f6dde`
- [`release-oc2.yml`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/.github/workflows/release-oc2.yml) — 5376 bytes; blob `e1ff49b2fd85e727b3952a7f67f34b05f64004db`
- [`release-oc3.yml`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/.github/workflows/release-oc3.yml) — 5344 bytes; blob `ed52da5d1ba01642598df3bd9a2ee20c25ebf974`


## `archive/legacy-meys/docs`

- Direct files: 11
- Child folders: 0
- [`gpu-oc-build-queue.md`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/docs/gpu-oc-build-queue.md) — 1372 bytes; blob `7d2ff5adf0c9cdb2d76ab577a12d9477918a0e57`
- [`gpu1100-changelog.md`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/docs/gpu1100-changelog.md) — 1044 bytes; blob `c7732587ee577df3f5423acd0acd82021d7bce17`
- [`hyperos-compat-changelog.md`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/docs/hyperos-compat-changelog.md) — 2791 bytes; blob `02b09179306cc2574d71994d46eaf035f1eb51ff`
- [`oc1-release-notes.md`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/docs/oc1-release-notes.md) — 2567 bytes; blob `248bab0aeaaacbce75cae598398c495856428740`
- [`oc2-changelog.md`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/docs/oc2-changelog.md) — 821 bytes; blob `e18e59d093a89057440e6c6931717bd9b6d16cd4`
- [`oc3-changelog.md`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/docs/oc3-changelog.md) — 967 bytes; blob `ea1d3644bd6a1fc857752ab68cb5c9be589a15a1`
- [`overclock-safety.md`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/docs/overclock-safety.md) — 3322 bytes; blob `a3b94323c5f8204704e2b345c2ef95e3178ca9b1`
- [`README.md`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/docs/README.md) — 438 bytes; blob `19fa4885f51e5aa68b5178358e893b810dedc593`
- [`sched-nr-latency-1-changelog.md`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/docs/sched-nr-latency-1-changelog.md) — 1369 bytes; blob `bfb9eb89b5f35fec424e68ae9728f4a04240e76e`
- [`scheduler-modes-port.md`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/docs/scheduler-modes-port.md) — 2643 bytes; blob `ac3f0dd4805f09144295c358fc75310bada31ecd`
- [`sspm-thermal-throttle-off-test.md`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/docs/sspm-thermal-throttle-off-test.md) — 1377 bytes; blob `9cc345801d8ad713f815c739c9361df5992cd13e`


## `archive/legacy-meys/eevdf`

- Direct files: 3
- Child folders: 1
- [`audit_eevdf_618.py`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/eevdf/audit_eevdf_618.py) — 2395 bytes; blob `320cc8c29d8fcb3cc6c942c1d24077f04788c3bf`
- [`README.md`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/eevdf/README.md) — 2251 bytes; blob `182b9a518fc286cb7b17dbf70c8041d377e8161e`
- [`series`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/eevdf/series) — 75 bytes; blob `86ed25f5569b1ab066665d943fed6099bbe76fe2`

Child folders:
- `archive/legacy-meys/eevdf/patches`

## `archive/legacy-meys/eevdf/patches`

- Direct files: 2
- Child folders: 0
- [`0001-eevdf-core-618.py`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/eevdf/patches/0001-eevdf-core-618.py) — 23856 bytes; blob `aaa0d82b0a56de56b74b6258375afe089b466ed4`
- [`README.md`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/eevdf/patches/README.md) — 942 bytes; blob `097348167590e4d6c531ab0cde881280d0cfb5cf`


## `archive/legacy-meys/modem`

- Direct files: 3
- Child folders: 0
- [`PORT_STATUS.md`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/modem/PORT_STATUS.md) — 3276 bytes; blob `4d6d5650a439d6135f7319aaa410b5ce468f2c91`
- [`README.md`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/modem/README.md) — 435 bytes; blob `bc83d5876f7f5da57921a38c23793ac6e58dfa33`
- [`ROOT_CAUSE_4.14.md`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/modem/ROOT_CAUSE_4.14.md) — 3534 bytes; blob `c05022b58641a437fbe8decdee148a3a8e6f3a75`


## `archive/legacy-meys/patches`

- Direct files: 1
- Child folders: 3
- [`README.md`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/patches/README.md) — 4297 bytes; blob `437be0012d163164f668eb8c6dd259e1a4b04920`

Child folders:
- `archive/legacy-meys/patches/apply`
- `archive/legacy-meys/patches/config`
- `archive/legacy-meys/patches/installers`

## `archive/legacy-meys/patches/apply`

- Direct files: 5
- Child folders: 0
- [`0001-official-419191-filesystem-mount-backport.py`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/patches/apply/0001-official-419191-filesystem-mount-backport.py) — 13064 bytes; blob `131dfffb0e221a48c8163118387df76f780130ba`
- [`0002-f2fs-projectid-metadata-compat.py`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/patches/apply/0002-f2fs-projectid-metadata-compat.py) — 5921 bytes; blob `34b8e50d6c9ffc7600e71da67ce549ee2314eadc`
- [`0003-fleur-hmp-eas-hybrid-scheduler.py`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/patches/apply/0003-fleur-hmp-eas-hybrid-scheduler.py) — 11859 bytes; blob `ae9bb436c6e74369d6dd95e5329bb32354d11d63`
- [`0004-android13-mediaprovider-fuse-projectid-bridge.py`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/patches/apply/0004-android13-mediaprovider-fuse-projectid-bridge.py) — 5856 bytes; blob `7b2abb3dbd74e27d81b537961be837bbff782ee1`
- [`README.md`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/patches/apply/README.md) — 412 bytes; blob `e3874f130639d10789447ec46f341d2c448c0ccd`


## `archive/legacy-meys/patches/config`

- Direct files: 3
- Child folders: 0
- [`0005-cgroup-v2-build-config.sh`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/patches/config/0005-cgroup-v2-build-config.sh) — 2272 bytes; blob `b38b57504d9c6d7e712352b4887afb0f0b7ff595`
- [`0006-hyperos-filesystem-build-config.sh`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/patches/config/0006-hyperos-filesystem-build-config.sh) — 3939 bytes; blob `545a8809526cbb321bee2ca4422c385ae043ab9c`
- [`README.md`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/patches/config/README.md) — 258 bytes; blob `009833c8bf145d9e4103ed90d842a4776c33ec61`


## `archive/legacy-meys/patches/installers`

- Direct files: 3
- Child folders: 0
- [`anykernel-f2fs-projectid-test.sh`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/patches/installers/anykernel-f2fs-projectid-test.sh) — 746 bytes; blob `f3b86f582e1e4edb75e106e1ee688c91ed3ddfee`
- [`anykernel-hmp-eas-hybrid.sh`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/patches/installers/anykernel-hmp-eas-hybrid.sh) — 828 bytes; blob `b9b1687a944756959459fb5f7163e2e16340a4f9`
- [`README.md`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/patches/installers/README.md) — 281 bytes; blob `8d87573794c268a964edf7ab0176547ee4b9571c`


## `archive/legacy-meys/research`

- Direct files: 0
- Child folders: 1
- No direct files.

Child folders:
- `archive/legacy-meys/research/android13-mediaprovider`

## `archive/legacy-meys/research/android13-mediaprovider`

- Direct files: 2
- Child folders: 0
- [`apply_projectid_ioctl_bridge.py`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/research/android13-mediaprovider/apply_projectid_ioctl_bridge.py) — 5856 bytes; blob `7b2abb3dbd74e27d81b537961be837bbff782ee1`
- [`README.md`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/research/android13-mediaprovider/README.md) — 2336 bytes; blob `8ce906f944a0a00e84f1a9e90b98a54212b8964b`


## `archive/legacy-meys/scripts`

- Direct files: 32
- Child folders: 0
- [`anykernel_gpu1100.sh`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/scripts/anykernel_gpu1100.sh) — 678 bytes; blob `475a2dd2649f7f07657a1dfc0bc426d067c8d9a8`
- [`anykernel_hyperos_compat.sh`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/scripts/anykernel_hyperos_compat.sh) — 1030 bytes; blob `3f30478f497acffe0a994472c480ebb3e59be95c`
- [`anykernel_meys_v1_eevdf.sh`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/scripts/anykernel_meys_v1_eevdf.sh) — 782 bytes; blob `9652b5f2088f846aedcc3ec410412cb87dad8499`
- [`anykernel_oc1_hotfix.sh`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/scripts/anykernel_oc1_hotfix.sh) — 786 bytes; blob `396cd86f730b430ecdf1b7c06ff48c06b710f793`
- [`anykernel_oc1.sh`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/scripts/anykernel_oc1.sh) — 621 bytes; blob `fd6ea523bdd10f6a573686dccdc8f610f34a6e61`
- [`anykernel_oc2.sh`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/scripts/anykernel_oc2.sh) — 691 bytes; blob `4e436c2e65af054909f73d861abdd3772a40cff7`
- [`anykernel_oc3.sh`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/scripts/anykernel_oc3.sh) — 691 bytes; blob `624f8744199123d144df6ed6315e7636c57c07e5`
- [`anykernel_sched_nr_latency_1.sh`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/scripts/anykernel_sched_nr_latency_1.sh) — 806 bytes; blob `74370b8cf92a4c89cb2ac6865cc3c1e14573ada1`
- [`anykernel_scheduler_modes.sh`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/scripts/anykernel_scheduler_modes.sh) — 825 bytes; blob `c6a01e0d432bbea43f1d14f6e34432876c2476c6`
- [`anykernel_sspm_thermal_throttle_off.sh`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/scripts/anykernel_sspm_thermal_throttle_off.sh) — 957 bytes; blob `dcbcaafe033c92f5beb8e14008f3a95ae5f44065`
- [`anykernel_storage_projectid.sh`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/scripts/anykernel_storage_projectid.sh) — 746 bytes; blob `f3b86f582e1e4edb75e106e1ee688c91ed3ddfee`
- [`apply_f2fs_projectid_compat.py`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/scripts/apply_f2fs_projectid_compat.py) — 2478 bytes; blob `d0b6e1117fee5ad62885a8e27c4b37f9808c8fdf`
- [`apply_gpu1100.sh`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/scripts/apply_gpu1100.sh) — 3457 bytes; blob `46ae57fe8856db3ef582aaee9c7b7def719c9f4b`
- [`apply_modem_pm_compat.py`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/scripts/apply_modem_pm_compat.py) — 2386 bytes; blob `28dffeb74267305e034afa855a8f631877b538e1`
- [`apply_oc1_2200.sh`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/scripts/apply_oc1_2200.sh) — 199 bytes; blob `5dfc13dd7f0ce27498e38085289306fb1fbb6de8`
- [`apply_oc2_2200.sh`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/scripts/apply_oc2_2200.sh) — 8134 bytes; blob `347529d3e87adad8b43e40bcce43dc5be8454d68`
- [`apply_oc3_2200.sh`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/scripts/apply_oc3_2200.sh) — 8134 bytes; blob `dd7d6e26f85e7dbd5528d81a2bd6bdb42235aeb3`
- [`apply_official_419191_fs_mount.py`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/scripts/apply_official_419191_fs_mount.py) — 13064 bytes; blob `131dfffb0e221a48c8163118387df76f780130ba`
- [`apply_sched_nr_latency_1.sh`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/scripts/apply_sched_nr_latency_1.sh) — 2834 bytes; blob `0ce848aa7d7e0fb2a62eb7c51b51cd2ff69534d0`
- [`apply_scheduler_modes.py`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/scripts/apply_scheduler_modes.py) — 11859 bytes; blob `ae9bb436c6e74369d6dd95e5329bb32354d11d63`
- [`audit_android_storage.py`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/scripts/audit_android_storage.py) — 4063 bytes; blob `d6b4729da7cd2cf9a7147119a767aac3115cc2dc`
- [`audit_gpu1100_image.py`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/scripts/audit_gpu1100_image.py) — 1013 bytes; blob `13d9c84646afbb888aea1f8e65825e7c803f9d01`
- [`audit_hyperos_compat.py`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/scripts/audit_hyperos_compat.py) — 8508 bytes; blob `71319f7d007b6f3e817a831e1c327d5148dacee6`
- [`audit_oc2_image.py`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/scripts/audit_oc2_image.py) — 3489 bytes; blob `a45c43b5d9b770ee0acf9e00943f203fd9a4df9a`
- [`audit_oc3_image.py`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/scripts/audit_oc3_image.py) — 3489 bytes; blob `94e4ff0bd4f0a735a2d1b988032bab9eaded44a2`
- [`build_gpu1100.sh`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/scripts/build_gpu1100.sh) — 2544 bytes; blob `ebef580ee4bf61990b1bc60517ca393220244292`
- [`build_kernel.sh`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/scripts/build_kernel.sh) — 6180 bytes; blob `2d7b93a3dfc17d346bddbe2e8e30e2f62b379950`
- [`build_sched_nr_latency_1.sh`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/scripts/build_sched_nr_latency_1.sh) — 9632 bytes; blob `0863026431537426f8d36eb30523679a6212954d`
- [`build_sspm_thermal_throttle_off.sh`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/scripts/build_sspm_thermal_throttle_off.sh) — 12747 bytes; blob `a273d7dbdc1911bab35b24d74822831886f00516`
- [`configure_cgroup_v2.sh`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/scripts/configure_cgroup_v2.sh) — 2272 bytes; blob `b38b57504d9c6d7e712352b4887afb0f0b7ff595`
- [`configure_hyperos_fs.sh`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/scripts/configure_hyperos_fs.sh) — 3939 bytes; blob `545a8809526cbb321bee2ca4422c385ae043ab9c`
- [`README.md`](https://github.com/mmm13921/fleur-overclock/blob/main/archive/legacy-meys/scripts/README.md) — 322 bytes; blob `6de532c00172253d139352d994c573e3ca0d544b`


## `BPF`

- Direct files: 3
- Child folders: 1
- [`android-ebpf.md`](https://github.com/mmm13921/fleur-overclock/blob/main/BPF/android-ebpf.md) — 2308 bytes; blob `254d2add311c1cb0eaa3326a4404800b08c50227`
- [`apply_android_bpf.py`](https://github.com/mmm13921/fleur-overclock/blob/main/BPF/apply_android_bpf.py) — 4798 bytes; blob `8a8b0def49fec662feb67878dc3e8ab1c2f11611`
- [`README.md`](https://github.com/mmm13921/fleur-overclock/blob/main/BPF/README.md) — 2353 bytes; blob `25e94ebdc7f87f61fef567439e634dd056ee7481`

Child folders:
- `BPF/fleux-v12`

## `BPF/fleux-v12`

- Direct files: 4
- Child folders: 0
- [`0001-fleux-v12-skmsg-proto-init.patch`](https://github.com/mmm13921/fleur-overclock/blob/main/BPF/fleux-v12/0001-fleux-v12-skmsg-proto-init.patch) — 809 bytes; blob `05bc534a1836f02f40e6cbd4c7d22915f81754c6`
- [`apply-and-check.sh`](https://github.com/mmm13921/fleur-overclock/blob/main/BPF/fleux-v12/apply-and-check.sh) — 1994 bytes; blob `a6a5221d6e62e65ea0529b8ec04aad3b8d590d12`
- [`bpf.config`](https://github.com/mmm13921/fleur-overclock/blob/main/BPF/fleux-v12/bpf.config) — 526 bytes; blob `b8c986016eee3d0966ea4da85c7bf3bd1f8277e5`
- [`README.md`](https://github.com/mmm13921/fleur-overclock/blob/main/BPF/fleux-v12/README.md) — 2536 bytes; blob `919c7168f31f925e1b7a974d4d49baf954ae5c20`


## `branch-archive`

- Direct files: 0
- Child folders: 1
- No direct files.

Child folders:
- `branch-archive/2026-12-20`

## `branch-archive/2026-12-20`

- Direct files: 0
- Child folders: 8
- No direct files.

Child folders:
- `branch-archive/2026-12-20/E6.18`
- `branch-archive/2026-12-20/fs-4.14-port`
- `branch-archive/2026-12-20/meys-eevdf-618-porting`
- `branch-archive/2026-12-20/meys-vx-v15-modem414-eevdf618`
- `branch-archive/2026-12-20/meys-vx-v17-build30-eevdf618-modemaudit`
- `branch-archive/2026-12-20/meys-vx-v18-build30-eevdf-fs419191-test`
- `branch-archive/2026-12-20/modem-4.14-full-port`
- `branch-archive/2026-12-20/test`

## `branch-archive/2026-12-20/E6.18`

- Direct files: 0
- Child folders: 1
- No direct files.

Child folders:
- `branch-archive/2026-12-20/E6.18/eevdf`

## `branch-archive/2026-12-20/E6.18/eevdf`

- Direct files: 1
- Child folders: 0
- [`delayed-dequeue-port-map.md`](https://github.com/mmm13921/fleur-overclock/blob/main/branch-archive/2026-12-20/E6.18/eevdf/delayed-dequeue-port-map.md) — 4936 bytes; blob `0964f1d8dc77e65cd6e7ee2ff66efe539dae6eb1`


## `branch-archive/2026-12-20/fs-4.14-port`

- Direct files: 0
- Child folders: 1
- No direct files.

Child folders:
- `branch-archive/2026-12-20/fs-4.14-port/scripts`

## `branch-archive/2026-12-20/fs-4.14-port/scripts`

- Direct files: 1
- Child folders: 0
- [`apply_fs_414_port.py`](https://github.com/mmm13921/fleur-overclock/blob/main/branch-archive/2026-12-20/fs-4.14-port/scripts/apply_fs_414_port.py) — 3860 bytes; blob `33f05f0dfd81ae70b37eb3b79414c3efd12a3916`


## `branch-archive/2026-12-20/meys-eevdf-618-porting`

- Direct files: 0
- Child folders: 1
- No direct files.

Child folders:
- `branch-archive/2026-12-20/meys-eevdf-618-porting/eevdf`

## `branch-archive/2026-12-20/meys-eevdf-618-porting/eevdf`

- Direct files: 1
- Child folders: 1
- [`PORTING_MATRIX.md`](https://github.com/mmm13921/fleur-overclock/blob/main/branch-archive/2026-12-20/meys-eevdf-618-porting/eevdf/PORTING_MATRIX.md) — 2907 bytes; blob `1ef59942661d6a9c2ffb8add802d2a9a3da339d8`

Child folders:
- `branch-archive/2026-12-20/meys-eevdf-618-porting/eevdf/patches`

## `branch-archive/2026-12-20/meys-eevdf-618-porting/eevdf/patches`

- Direct files: 2
- Child folders: 0
- [`0002-dequeue-bool.py`](https://github.com/mmm13921/fleur-overclock/blob/main/branch-archive/2026-12-20/meys-eevdf-618-porting/eevdf/patches/0002-dequeue-bool.py) — 5691 bytes; blob `d8b18c9b591ebdd1026530f371febdad159d3de9`
- [`0003-delayed-dequeue-618.py`](https://github.com/mmm13921/fleur-overclock/blob/main/branch-archive/2026-12-20/meys-eevdf-618-porting/eevdf/patches/0003-delayed-dequeue-618.py) — 39934 bytes; blob `6d902367357d7f397632ff39cb5d23ec1743b058`


## `branch-archive/2026-12-20/meys-vx-v15-modem414-eevdf618`

- Direct files: 0
- Child folders: 1
- No direct files.

Child folders:
- `branch-archive/2026-12-20/meys-vx-v15-modem414-eevdf618/modem`

## `branch-archive/2026-12-20/meys-vx-v15-modem414-eevdf618/modem`

- Direct files: 2
- Child folders: 0
- [`PORT_STATUS.md`](https://github.com/mmm13921/fleur-overclock/blob/main/branch-archive/2026-12-20/meys-vx-v15-modem414-eevdf618/modem/PORT_STATUS.md) — 3276 bytes; blob `4d6d5650a439d6135f7319aaa410b5ce468f2c91`
- [`ROOT_CAUSE_4.14.md`](https://github.com/mmm13921/fleur-overclock/blob/main/branch-archive/2026-12-20/meys-vx-v15-modem414-eevdf618/modem/ROOT_CAUSE_4.14.md) — 3534 bytes; blob `c05022b58641a437fbe8decdee148a3a8e6f3a75`


## `branch-archive/2026-12-20/meys-vx-v17-build30-eevdf618-modemaudit`

- Direct files: 0
- Child folders: 1
- No direct files.

Child folders:
- `branch-archive/2026-12-20/meys-vx-v17-build30-eevdf618-modemaudit/.github`

## `branch-archive/2026-12-20/meys-vx-v17-build30-eevdf618-modemaudit/.github`

- Direct files: 0
- Child folders: 1
- No direct files.

Child folders:
- `branch-archive/2026-12-20/meys-vx-v17-build30-eevdf618-modemaudit/.github/workflows`

## `branch-archive/2026-12-20/meys-vx-v17-build30-eevdf618-modemaudit/.github/workflows`

- Direct files: 1
- Child folders: 0
- [`build-v17-build30-eevdf.yml`](https://github.com/mmm13921/fleur-overclock/blob/main/branch-archive/2026-12-20/meys-vx-v17-build30-eevdf618-modemaudit/.github/workflows/build-v17-build30-eevdf.yml) — 4559 bytes; blob `16ecdef2cfef5922752a50d1e13d3b53313d8ace`


## `branch-archive/2026-12-20/meys-vx-v18-build30-eevdf-fs419191-test`

- Direct files: 0
- Child folders: 2
- No direct files.

Child folders:
- `branch-archive/2026-12-20/meys-vx-v18-build30-eevdf-fs419191-test/docs`
- `branch-archive/2026-12-20/meys-vx-v18-build30-eevdf-fs419191-test/scripts`

## `branch-archive/2026-12-20/meys-vx-v18-build30-eevdf-fs419191-test/docs`

- Direct files: 2
- Child folders: 0
- [`modem-pm-port.md`](https://github.com/mmm13921/fleur-overclock/blob/main/branch-archive/2026-12-20/meys-vx-v18-build30-eevdf-fs419191-test/docs/modem-pm-port.md) — 2405 bytes; blob `9cd9462154a27e72f9df9eb92d8efcb2dfffc861`
- [`scheduler-modes-port.md`](https://github.com/mmm13921/fleur-overclock/blob/main/branch-archive/2026-12-20/meys-vx-v18-build30-eevdf-fs419191-test/docs/scheduler-modes-port.md) — 2643 bytes; blob `ac3f0dd4805f09144295c358fc75310bada31ecd`


## `branch-archive/2026-12-20/meys-vx-v18-build30-eevdf-fs419191-test/scripts`

- Direct files: 2
- Child folders: 0
- [`anykernel_build30_eevdf.sh`](https://github.com/mmm13921/fleur-overclock/blob/main/branch-archive/2026-12-20/meys-vx-v18-build30-eevdf-fs419191-test/scripts/anykernel_build30_eevdf.sh) — 870 bytes; blob `69d1dec7ae703ba0dc5fc4ac7fce28b248b9eb61`
- [`audit_modem_stack.py`](https://github.com/mmm13921/fleur-overclock/blob/main/branch-archive/2026-12-20/meys-vx-v18-build30-eevdf-fs419191-test/scripts/audit_modem_stack.py) — 9721 bytes; blob `8038e21b62eab2299f9d272aed8a818784f15ccd`


## `branch-archive/2026-12-20/modem-4.14-full-port`

- Direct files: 0
- Child folders: 1
- No direct files.

Child folders:
- `branch-archive/2026-12-20/modem-4.14-full-port/scripts`

## `branch-archive/2026-12-20/modem-4.14-full-port/scripts`

- Direct files: 2
- Child folders: 0
- [`apply_governor_independent_eas.py`](https://github.com/mmm13921/fleur-overclock/blob/main/branch-archive/2026-12-20/modem-4.14-full-port/scripts/apply_governor_independent_eas.py) — 6302 bytes; blob `a1c7470360439e52387e53a6b86de04f53029a32`
- [`apply_hmp_governor_isolation.py`](https://github.com/mmm13921/fleur-overclock/blob/main/branch-archive/2026-12-20/modem-4.14-full-port/scripts/apply_hmp_governor_isolation.py) — 2112 bytes; blob `25f486b75ac16efb5e22a304d1a65a1cd422cb0a`


## `branch-archive/2026-12-20/test`

- Direct files: 0
- Child folders: 3
- No direct files.

Child folders:
- `branch-archive/2026-12-20/test/fs-sea-419191-full`
- `branch-archive/2026-12-20/test/meys-v8.9-capacity-margin-refresh`
- `branch-archive/2026-12-20/test/meys-v8.9-fleux13-stock`

## `branch-archive/2026-12-20/test/fs-sea-419191-full`

- Direct files: 0
- Child folders: 2
- No direct files.

Child folders:
- `branch-archive/2026-12-20/test/fs-sea-419191-full/docs`
- `branch-archive/2026-12-20/test/fs-sea-419191-full/scripts`

## `branch-archive/2026-12-20/test/fs-sea-419191-full/docs`

- Direct files: 2
- Child folders: 0
- [`cpu-capacity-margin-sysctl.md`](https://github.com/mmm13921/fleur-overclock/blob/main/branch-archive/2026-12-20/test/fs-sea-419191-full/docs/cpu-capacity-margin-sysctl.md) — 1233 bytes; blob `1f5c8dfd922276f26c19fb49c8948aa9d67b8314`
- [`cpuidle-runtime-controls.md`](https://github.com/mmm13921/fleur-overclock/blob/main/branch-archive/2026-12-20/test/fs-sea-419191-full/docs/cpuidle-runtime-controls.md) — 1430 bytes; blob `f1ee1b6222a2a5743483b6682a1256a05f80fc0d`


## `branch-archive/2026-12-20/test/fs-sea-419191-full/scripts`

- Direct files: 2
- Child folders: 0
- [`apply_cpuidle_tuning.py`](https://github.com/mmm13921/fleur-overclock/blob/main/branch-archive/2026-12-20/test/fs-sea-419191-full/scripts/apply_cpuidle_tuning.py) — 5451 bytes; blob `9db78f00f64ba07a6d8b0e0f408f4e6b21583c44`
- [`apply_full_sea_fs.py`](https://github.com/mmm13921/fleur-overclock/blob/main/branch-archive/2026-12-20/test/fs-sea-419191-full/scripts/apply_full_sea_fs.py) — 7591 bytes; blob `c14fbcb51d92a2ef6000f96ab7dbbeb9ed10871c`


## `branch-archive/2026-12-20/test/meys-v8.9-capacity-margin-refresh`

- Direct files: 0
- Child folders: 2
- No direct files.

Child folders:
- `branch-archive/2026-12-20/test/meys-v8.9-capacity-margin-refresh/docs`
- `branch-archive/2026-12-20/test/meys-v8.9-capacity-margin-refresh/scripts`

## `branch-archive/2026-12-20/test/meys-v8.9-capacity-margin-refresh/docs`

- Direct files: 2
- Child folders: 0
- [`vsmt-domain2-load-balance.md`](https://github.com/mmm13921/fleur-overclock/blob/main/branch-archive/2026-12-20/test/meys-v8.9-capacity-margin-refresh/docs/vsmt-domain2-load-balance.md) — 5595 bytes; blob `6d748e04e8b6cdc3bb5311b372c48f5d6cfc9640`
- [`vsmt-software-lanes.md`](https://github.com/mmm13921/fleur-overclock/blob/main/branch-archive/2026-12-20/test/meys-v8.9-capacity-margin-refresh/docs/vsmt-software-lanes.md) — 1820 bytes; blob `67f3e3530076c4f0eb1bcf50018cbd562458fb7d`


## `branch-archive/2026-12-20/test/meys-v8.9-capacity-margin-refresh/scripts`

- Direct files: 2
- Child folders: 0
- [`apply_vsmt_lanes.py`](https://github.com/mmm13921/fleur-overclock/blob/main/branch-archive/2026-12-20/test/meys-v8.9-capacity-margin-refresh/scripts/apply_vsmt_lanes.py) — 17823 bytes; blob `4e1e44807581036ccc64af0612f46d61b167bc70`
- [`apply_xiaomi_touch.py`](https://github.com/mmm13921/fleur-overclock/blob/main/branch-archive/2026-12-20/test/meys-v8.9-capacity-margin-refresh/scripts/apply_xiaomi_touch.py) — 8818 bytes; blob `4a8c8269aea23f902b24ddd8cd0e0417db04ae95`


## `branch-archive/2026-12-20/test/meys-v8.9-fleux13-stock`

- Direct files: 0
- Child folders: 1
- No direct files.

Child folders:
- `branch-archive/2026-12-20/test/meys-v8.9-fleux13-stock/scripts`

## `branch-archive/2026-12-20/test/meys-v8.9-fleux13-stock/scripts`

- Direct files: 3
- Child folders: 0
- [`anykernel_fleux13_stock.sh`](https://github.com/mmm13921/fleur-overclock/blob/main/branch-archive/2026-12-20/test/meys-v8.9-fleux13-stock/scripts/anykernel_fleux13_stock.sh) — 631 bytes; blob `82d4af6151c600491818af408cf2b559f1531366`
- [`apply_fleux_eas_native_migration.py`](https://github.com/mmm13921/fleur-overclock/blob/main/branch-archive/2026-12-20/test/meys-v8.9-fleux13-stock/scripts/apply_fleux_eas_native_migration.py) — 20794 bytes; blob `0a43e3c41911a778a60a9637a70ad0c7d26ec066`
- [`audit_fleux_v13.py`](https://github.com/mmm13921/fleur-overclock/blob/main/branch-archive/2026-12-20/test/meys-v8.9-fleux13-stock/scripts/audit_fleux_v13.py) — 3915 bytes; blob `f63b8245e1a9ace4e338bce549796395219e15aa`


## `branch-dump`

- Direct files: 2
- Child folders: 0
- [`BRANCH-CLEANUP-ARCHIVE-2026-12-20.md`](https://github.com/mmm13921/fleur-overclock/blob/main/branch-dump/BRANCH-CLEANUP-ARCHIVE-2026-12-20.md) — 11559 bytes; blob `3057d4e2593096c25055424ba645cb59c21ca049`
- [`README.md`](https://github.com/mmm13921/fleur-overclock/blob/main/branch-dump/README.md) — 10415 bytes; blob `b10a88aaf9e67ec389c807e0bf864540eb7b5bda`


## `commits`

- Direct files: 9
- Child folders: 0
- [`branches.json`](https://github.com/mmm13921/fleur-overclock/blob/main/commits/branches.json) — 23608 bytes; blob `8a79d6e3b4fa887c9334061ffcca16c29b5e90d5`
- [`branches.tsv`](https://github.com/mmm13921/fleur-overclock/blob/main/commits/branches.tsv) — 11934 bytes; blob `7cf5c38672d46162ebeaefc12ed9a823ad714c8d`
- [`bundle-refs.txt`](https://github.com/mmm13921/fleur-overclock/blob/main/commits/bundle-refs.txt) — 33389 bytes; blob `35bfbb5badc6d803c345d30835a657db2b6b714e`
- [`commit-index.tsv`](https://github.com/mmm13921/fleur-overclock/blob/main/commits/commit-index.tsv) — 585534 bytes; blob `110d37171d9d130afb58375c73e6d613afa752f1`
- [`current-branch-heads.tsv`](https://github.com/mmm13921/fleur-overclock/blob/main/commits/current-branch-heads.tsv) — 1055 bytes; blob `b1424877f9344244aed50dcacce56328a193c996`
- [`manifest.json`](https://github.com/mmm13921/fleur-overclock/blob/main/commits/manifest.json) — 23797 bytes; blob `347a197056a11d468110e180d3dd165fa6d2260d`
- [`README.md`](https://github.com/mmm13921/fleur-overclock/blob/main/commits/README.md) — 1909 bytes; blob `f796ee6f964275c4aea4339a0051dcc2e2a8bcf5`
- [`repository-all-branches.bundle.part-000`](https://github.com/mmm13921/fleur-overclock/blob/main/commits/repository-all-branches.bundle.part-000) — 9889228 bytes; blob `5eb02cfe65330bb2d7f8ff88206d3722e3086719`
- [`repository-all-branches.bundle.sha256`](https://github.com/mmm13921/fleur-overclock/blob/main/commits/repository-all-branches.bundle.sha256) — 65 bytes; blob `66d3e78649de6c598403c2938d88faf866764227`


## `Compiler`

- Direct files: 1
- Child folders: 4
- [`README.md`](https://github.com/mmm13921/fleur-overclock/blob/main/Compiler/README.md) — 1124 bytes; blob `8a33ab559fcffe782ec2417f04618e0d0280d591`

Child folders:
- `Compiler/GlobalISel`
- `Compiler/IPSCCP`
- `Compiler/Machine-Outliner`
- `Compiler/ThinLTO`

## `Compiler/GlobalISel`

- Direct files: 1
- Child folders: 0
- [`README.md`](https://github.com/mmm13921/fleur-overclock/blob/main/Compiler/GlobalISel/README.md) — 1627 bytes; blob `8972f035ea6f0a177744316962403d735e8aca28`


## `Compiler/IPSCCP`

- Direct files: 1
- Child folders: 0
- [`README.md`](https://github.com/mmm13921/fleur-overclock/blob/main/Compiler/IPSCCP/README.md) — 847 bytes; blob `6eb6cf79f272dd86b3f6be38c1bab05439f2aa1c`


## `Compiler/Machine-Outliner`

- Direct files: 1
- Child folders: 0
- [`README.md`](https://github.com/mmm13921/fleur-overclock/blob/main/Compiler/Machine-Outliner/README.md) — 816 bytes; blob `a1fa439ff34e61469e520420ac33f9d7af40461b`


## `Compiler/ThinLTO`

- Direct files: 1
- Child folders: 0
- [`README.md`](https://github.com/mmm13921/fleur-overclock/blob/main/Compiler/ThinLTO/README.md) — 847 bytes; blob `fd057b426ae4d9729c2ea2f3a99abb5bf22509a4`


## `core-pair`

- Direct files: 3
- Child folders: 0
- [`build-132-record.md`](https://github.com/mmm13921/fleur-overclock/blob/main/core-pair/build-132-record.md) — 3116 bytes; blob `a4885de92159505c79d8cfb68d27d4ee2b67ea5c`
- [`build-150-record.md`](https://github.com/mmm13921/fleur-overclock/blob/main/core-pair/build-150-record.md) — 4464 bytes; blob `d2ed83268b58b681e5f4f5eca14644e353b89f30`
- [`README.md`](https://github.com/mmm13921/fleur-overclock/blob/main/core-pair/README.md) — 7075 bytes; blob `68037d7c5c201c20a9a35ab29da4a5374a3a0a61`


## `debug`

- Direct files: 8
- Child folders: 0
- [`4_5771666477878878152.txt`](https://github.com/mmm13921/fleur-overclock/blob/main/debug/4_5771666477878878152.txt) — 18927325 bytes; blob `f6633f111e241c4e1093fe839eb6ccf6f9050d1e`
- [`console-ramoops-0.txt`](https://github.com/mmm13921/fleur-overclock/blob/main/debug/console-ramoops-0.txt) — 262132 bytes; blob `92834f89e073dd075de8c93288ba28f7a9dcbe1a`
- [`dmesg.txt`](https://github.com/mmm13921/fleur-overclock/blob/main/debug/dmesg.txt) — 2033351 bytes; blob `075f61d8597b73f30359232a15f88894fdca3d93`
- [`eevdf-failure.zip`](https://github.com/mmm13921/fleur-overclock/blob/main/debug/eevdf-failure.zip) — 432371 bytes; blob `d9bce946fe53384bd87498b5aa28374150aa14bc`
- [`getprop.txt`](https://github.com/mmm13921/fleur-overclock/blob/main/debug/getprop.txt) — 92898 bytes; blob `4641a0b50bbd6fffe58dc26eedd190dc36eb894f`
- [`README.md`](https://github.com/mmm13921/fleur-overclock/blob/main/debug/README.md) — 4293 bytes; blob `ea43b63e16a4cb65347f79e3695477f8966b5286`
- [`telegram_debug_dmesg.txt`](https://github.com/mmm13921/fleur-overclock/blob/main/debug/telegram_debug_dmesg.txt) — 2227716 bytes; blob `61a74f2e705246bce8a0ed8d851d94c4c174702e`
- [`telegram_debug_logcat.txt`](https://github.com/mmm13921/fleur-overclock/blob/main/debug/telegram_debug_logcat.txt) — 11613072 bytes; blob `e5b4e5e3bdd3b02943e579f2f9d91383df5e6121`


## `docs`

- Direct files: 21
- Child folders: 0
- [`android-data-sdcardfs-v12-test.md`](https://github.com/mmm13921/fleur-overclock/blob/main/docs/android-data-sdcardfs-v12-test.md) — 1936 bytes; blob `49ff9e5857111f91ca09be7310b155eb1bfb0067`
- [`conservative-governor.md`](https://github.com/mmm13921/fleur-overclock/blob/main/docs/conservative-governor.md) — 1828 bytes; blob `22f1eb17d29168b4f16ba3a0f4c1bc1cc7d1a01f`
- [`cpu-capacity-margin-sysctl.md`](https://github.com/mmm13921/fleur-overclock/blob/main/docs/cpu-capacity-margin-sysctl.md) — 1507 bytes; blob `f6655c46b08c0731dfa78427b0f04f5bdf7ce041`
- [`cpuset-v2-runtime.md`](https://github.com/mmm13921/fleur-overclock/blob/main/docs/cpuset-v2-runtime.md) — 2429 bytes; blob `34747d99ad99abfa141e2d8f0039a58a33c07b92`
- [`dbs-sampling-rate-unlimited.md`](https://github.com/mmm13921/fleur-overclock/blob/main/docs/dbs-sampling-rate-unlimited.md) — 1349 bytes; blob `69640b0f9f11c5e06e68fcf0448ef98705f79eab`
- [`gpu-oc-build-queue.md`](https://github.com/mmm13921/fleur-overclock/blob/main/docs/gpu-oc-build-queue.md) — 1372 bytes; blob `7d2ff5adf0c9cdb2d76ab577a12d9477918a0e57`
- [`gpu1100-changelog.md`](https://github.com/mmm13921/fleur-overclock/blob/main/docs/gpu1100-changelog.md) — 1044 bytes; blob `c7732587ee577df3f5423acd0acd82021d7bce17`
- [`hyperos-compat-changelog.md`](https://github.com/mmm13921/fleur-overclock/blob/main/docs/hyperos-compat-changelog.md) — 2791 bytes; blob `02b09179306cc2574d71994d46eaf035f1eb51ff`
- [`modem-resume-comparison.md`](https://github.com/mmm13921/fleur-overclock/blob/main/docs/modem-resume-comparison.md) — 3797 bytes; blob `78ff9944638feab40a688eb972f269a1bf4d2256`
- [`oc1-release-notes.md`](https://github.com/mmm13921/fleur-overclock/blob/main/docs/oc1-release-notes.md) — 2567 bytes; blob `248bab0aeaaacbce75cae598398c495856428740`
- [`oc2-changelog.md`](https://github.com/mmm13921/fleur-overclock/blob/main/docs/oc2-changelog.md) — 821 bytes; blob `e18e59d093a89057440e6c6931717bd9b6d16cd4`
- [`oc3-changelog.md`](https://github.com/mmm13921/fleur-overclock/blob/main/docs/oc3-changelog.md) — 967 bytes; blob `ea1d3644bd6a1fc857752ab68cb5c9be589a15a1`
- [`overclock-safety.md`](https://github.com/mmm13921/fleur-overclock/blob/main/docs/overclock-safety.md) — 3322 bytes; blob `a3b94323c5f8204704e2b345c2ef95e3178ca9b1`
- [`README.md`](https://github.com/mmm13921/fleur-overclock/blob/main/docs/README.md) — 3483 bytes; blob `a1a7ae36177b6d64a34745aacfcfd4ccf7028f47`
- [`sched-nr-latency-1-changelog.md`](https://github.com/mmm13921/fleur-overclock/blob/main/docs/sched-nr-latency-1-changelog.md) — 1369 bytes; blob `bfb9eb89b5f35fec424e68ae9728f4a04240e76e`
- [`scheduler-modes-port.md`](https://github.com/mmm13921/fleur-overclock/blob/main/docs/scheduler-modes-port.md) — 2851 bytes; blob `85e6c97af9e3b17cae3dbf694635c195db8c3314`
- [`scheduler-vm-tunable-limits.md`](https://github.com/mmm13921/fleur-overclock/blob/main/docs/scheduler-vm-tunable-limits.md) — 2471 bytes; blob `ae181e52e7d5ccf4df727d5056cb19780103b191`
- [`schedutil-static-capacity-test.md`](https://github.com/mmm13921/fleur-overclock/blob/main/docs/schedutil-static-capacity-test.md) — 1067 bytes; blob `1cb7cce80b306c5797712177e52573e8cb4a6629`
- [`sspm-thermal-throttle-off-test.md`](https://github.com/mmm13921/fleur-overclock/blob/main/docs/sspm-thermal-throttle-off-test.md) — 1377 bytes; blob `9cc345801d8ad713f815c739c9361df5992cd13e`
- [`v12-stability-no-sdcardfs-test.md`](https://github.com/mmm13921/fleur-overclock/blob/main/docs/v12-stability-no-sdcardfs-test.md) — 1163 bytes; blob `f43c9832ab9ecfe169c4cea9953908bea98f75a3`
- [`walt-proc-sysctl.md`](https://github.com/mmm13921/fleur-overclock/blob/main/docs/walt-proc-sysctl.md) — 15431 bytes; blob `134807b3ef76f50c80ef18d9ddfc0ef4137996b1`


## `eevdf`

- Direct files: 2
- Child folders: 1
- [`audit_eevdf_618.py`](https://github.com/mmm13921/fleur-overclock/blob/main/eevdf/audit_eevdf_618.py) — 2395 bytes; blob `320cc8c29d8fcb3cc6c942c1d24077f04788c3bf`
- [`README.md`](https://github.com/mmm13921/fleur-overclock/blob/main/eevdf/README.md) — 2259 bytes; blob `f13b0f753ee08cbf78e2bb82a23871b83b66285e`

Child folders:
- `eevdf/patches`

## `eevdf-6.18`

- Direct files: 9
- Child folders: 2
- [`audit_eevdf_618.py`](https://github.com/mmm13921/fleur-overclock/blob/main/eevdf-6.18/audit_eevdf_618.py) — 9489 bytes; blob `e0ad204e487ad0a84018d604121983002c7ad6be`
- [`BUILD_LOG.md`](https://github.com/mmm13921/fleur-overclock/blob/main/eevdf-6.18/BUILD_LOG.md) — 11105 bytes; blob `0617dc4c78f7b033daf705b58c092d87427e06a6`
- [`CHANGELOG.md`](https://github.com/mmm13921/fleur-overclock/blob/main/eevdf-6.18/CHANGELOG.md) — 2559 bytes; blob `dbe818c67c6bee371e7587f1c956b6a556e9186a`
- [`COMMITS.md`](https://github.com/mmm13921/fleur-overclock/blob/main/eevdf-6.18/COMMITS.md) — 27434 bytes; blob `dc2a0e9f9c003a2241ee2f65e2ad71ce7c5ae3fe`
- [`PORTING_MATRIX.md`](https://github.com/mmm13921/fleur-overclock/blob/main/eevdf-6.18/PORTING_MATRIX.md) — 3599 bytes; blob `f4872e3f79bb366fbf010249526947bd7272a72c`
- [`README.md`](https://github.com/mmm13921/fleur-overclock/blob/main/eevdf-6.18/README.md) — 4254 bytes; blob `106c6d373f83ff302937ae15cf70c28f9196fcb2`
- [`series`](https://github.com/mmm13921/fleur-overclock/blob/main/eevdf-6.18/series) — 96 bytes; blob `836d0f9a799066380d6978768e4546212c34b95f`
- [`SOURCE_MANIFEST.md`](https://github.com/mmm13921/fleur-overclock/blob/main/eevdf-6.18/SOURCE_MANIFEST.md) — 1409 bytes; blob `c0e0df5367f2c687bec3a16898839fc43293c802`
- [`VALIDATION.md`](https://github.com/mmm13921/fleur-overclock/blob/main/eevdf-6.18/VALIDATION.md) — 3408 bytes; blob `35b46473515cbd93487a893726169729498a3698`

Child folders:
- `eevdf-6.18/ci`
- `eevdf-6.18/patches`

## `eevdf-6.18/ci`

- Direct files: 3
- Child folders: 0
- [`build_kernel.sh`](https://github.com/mmm13921/fleur-overclock/blob/main/eevdf-6.18/ci/build_kernel.sh) — 6557 bytes; blob `22fd83269a90882bb1312b458bfa8d73beb17839`
- [`eevdf-source-audit.yml`](https://github.com/mmm13921/fleur-overclock/blob/main/eevdf-6.18/ci/eevdf-source-audit.yml) — 3289 bytes; blob `5ace59fe608dee382ae0b2303e2c0a9946040e3d`
- [`README.md`](https://github.com/mmm13921/fleur-overclock/blob/main/eevdf-6.18/ci/README.md) — 301 bytes; blob `02a41061a26aeb2df2f577f15a2f98fb3ed141a1`


## `eevdf-6.18/patches`

- Direct files: 4
- Child folders: 0
- [`0001-eevdf-core-618.py`](https://github.com/mmm13921/fleur-overclock/blob/main/eevdf-6.18/patches/0001-eevdf-core-618.py) — 23296 bytes; blob `50c141753c73b240f57b2cf506d67c3e331ceb28`
- [`0002-dequeue-bool.py`](https://github.com/mmm13921/fleur-overclock/blob/main/eevdf-6.18/patches/0002-dequeue-bool.py) — 5691 bytes; blob `d8b18c9b591ebdd1026530f371febdad159d3de9`
- [`0003-delayed-dequeue-618.py`](https://github.com/mmm13921/fleur-overclock/blob/main/eevdf-6.18/patches/0003-delayed-dequeue-618.py) — 39934 bytes; blob `6d902367357d7f397632ff39cb5d23ec1743b058`
- [`README.md`](https://github.com/mmm13921/fleur-overclock/blob/main/eevdf-6.18/patches/README.md) — 369 bytes; blob `b7b2758fd9e7514e8daa3a4c1b275e3e8307284e`


## `eevdf/patches`

- Direct files: 3
- Child folders: 0
- [`0001-eevdf-core-618.py`](https://github.com/mmm13921/fleur-overclock/blob/main/eevdf/patches/0001-eevdf-core-618.py) — 23578 bytes; blob `9959fe206fbe1c67d43bf75100976aefecb9d1d6`
- [`0002-delayed-dequeue-618.py`](https://github.com/mmm13921/fleur-overclock/blob/main/eevdf/patches/0002-delayed-dequeue-618.py) — 35253 bytes; blob `2287f68e54e9ae12b9a70c067615a12233cb2883`
- [`README.md`](https://github.com/mmm13921/fleur-overclock/blob/main/eevdf/patches/README.md) — 242 bytes; blob `a2661726207086afb29c9f74ba4f90b086e5a954`


## `Fleux 16 Patch`

- Direct files: 1
- Child folders: 0
- [`MEYS-Fleux16-EEVDF-Backport.patch`](https://github.com/mmm13921/fleur-overclock/blob/main/Fleux%2016%20Patch/MEYS-Fleux16-EEVDF-Backport.patch) — 87212 bytes; blob `498898e665da3944a43d981f48bc593abfd956c3`


## `knowledge`

- Direct files: 13
- Child folders: 1
- [`boot-anykernel.md`](https://github.com/mmm13921/fleur-overclock/blob/main/knowledge/boot-anykernel.md) — 2797 bytes; blob `a6890643102b3349b160df47888ea966be5b840b`
- [`build-baselines.md`](https://github.com/mmm13921/fleur-overclock/blob/main/knowledge/build-baselines.md) — 9878 bytes; blob `9ac9af44b34377d0fbb4091d12fc20b85798ef5a`
- [`current-state.md`](https://github.com/mmm13921/fleur-overclock/blob/main/knowledge/current-state.md) — 29927 bytes; blob `17c2fe8bf35589fb944d7efebcf106634850a354`
- [`device-platform.md`](https://github.com/mmm13921/fleur-overclock/blob/main/knowledge/device-platform.md) — 4753 bytes; blob `53a9b26904dca8746f5835059e70080870d92e10`
- [`history.md`](https://github.com/mmm13921/fleur-overclock/blob/main/knowledge/history.md) — 14280 bytes; blob `30273b2d0c22113074972bc6b8eb5da16dc08e40`
- [`hmp-scheduler.md`](https://github.com/mmm13921/fleur-overclock/blob/main/knowledge/hmp-scheduler.md) — 6590 bytes; blob `94c115db9e2cd4369ef3cd3f9247e32fda58eeb5`
- [`modem-dpmaif.md`](https://github.com/mmm13921/fleur-overclock/blob/main/knowledge/modem-dpmaif.md) — 6534 bytes; blob `fe3e2637ee3e390597e4a2cc02ed99c7e9e7016c`
- [`performance-touch-gpu.md`](https://github.com/mmm13921/fleur-overclock/blob/main/knowledge/performance-touch-gpu.md) — 4929 bytes; blob `998693f3ed9d1662f6ad327bf56fae7ef912191c`
- [`preflight.md`](https://github.com/mmm13921/fleur-overclock/blob/main/knowledge/preflight.md) — 11364 bytes; blob `d76356cb556f61f0567c9bbc81d786d2ffc472fa`
- [`projectid-crossversion-comparison.md`](https://github.com/mmm13921/fleur-overclock/blob/main/knowledge/projectid-crossversion-comparison.md) — 3794 bytes; blob `0ae50b7d9503555a8d62e223ebaf9b28a4d35b5f`
- [`README.md`](https://github.com/mmm13921/fleur-overclock/blob/main/knowledge/README.md) — 3664 bytes; blob `ac93aee50e5c769d7b30f4fee7b435cce2100664`
- [`screenrecorder-eacces.md`](https://github.com/mmm13921/fleur-overclock/blob/main/knowledge/screenrecorder-eacces.md) — 7236 bytes; blob `30ab6ec70fb7552712cea6ced5ae52eaa0bd3fef`
- [`storage-data.md`](https://github.com/mmm13921/fleur-overclock/blob/main/knowledge/storage-data.md) — 11080 bytes; blob `6a089e0cd430a3175ac484642cb446d3c6e41077`

Child folders:
- `knowledge/builds`

## `knowledge/builds`

- Direct files: 8
- Child folders: 0
- [`build-46319173094.md`](https://github.com/mmm13921/fleur-overclock/blob/main/knowledge/builds/build-46319173094.md) — 3999 bytes; blob `ff6304a1e90e29e1b9f196a9d4107448264833b6`
- [`build-failures-index.md`](https://github.com/mmm13921/fleur-overclock/blob/main/knowledge/builds/build-failures-index.md) — 4928 bytes; blob `79627d0fae91157eebc2985ec199edc7c993792e`
- [`cpu-capacity-margin-sysctl.md`](https://github.com/mmm13921/fleur-overclock/blob/main/knowledge/builds/cpu-capacity-margin-sysctl.md) — 2980 bytes; blob `e89b20df03c5262759d8f5b6070ad59497c7b9d4`
- [`eevdf-618.md`](https://github.com/mmm13921/fleur-overclock/blob/main/knowledge/builds/eevdf-618.md) — 11105 bytes; blob `0617dc4c78f7b033daf705b58c092d87427e06a6`
- [`known-ci-failures.md`](https://github.com/mmm13921/fleur-overclock/blob/main/knowledge/builds/known-ci-failures.md) — 4639 bytes; blob `797ed57f90ed23b680c3866c1f67060d44430520`
- [`MEYS-V7.3-run-46765745472.md`](https://github.com/mmm13921/fleur-overclock/blob/main/knowledge/builds/MEYS-V7.3-run-46765745472.md) — 2762 bytes; blob `e2e901c508871c237d97b18684586d6227e6a294`
- [`README.md`](https://github.com/mmm13921/fleur-overclock/blob/main/knowledge/builds/README.md) — 480 bytes; blob `f75d7c709cdced7faf506a4f526481fdeed108e0`
- [`scheduler-sysctl-repair-2026-11-30.md`](https://github.com/mmm13921/fleur-overclock/blob/main/knowledge/builds/scheduler-sysctl-repair-2026-11-30.md) — 5368 bytes; blob `42d7fa9df6db4c6a66208466c49bcb803f72df35`


## `MEYS-V9.2`

- Direct files: 4
- Child folders: 0
- [`BUILD-CONFIG.md`](https://github.com/mmm13921/fleur-overclock/blob/main/MEYS-V9.2/BUILD-CONFIG.md) — 2236 bytes; blob `df740c82014e56d9c851f7ed002bbe533d4cd5fa`
- [`CHANGELOG.md`](https://github.com/mmm13921/fleur-overclock/blob/main/MEYS-V9.2/CHANGELOG.md) — 2795 bytes; blob `866730664a2d4f29fd167ba9f3dadf49a66be1a9`
- [`EXPERIMENTAL-TRACKS.md`](https://github.com/mmm13921/fleur-overclock/blob/main/MEYS-V9.2/EXPERIMENTAL-TRACKS.md) — 2252 bytes; blob `b278e949ff5e6d7f0a8eab6621f1b34cd5f99468`
- [`README.md`](https://github.com/mmm13921/fleur-overclock/blob/main/MEYS-V9.2/README.md) — 2898 bytes; blob `f0d424b050ba334d475431200aa13521c93e7f97`


## `patches`

- Direct files: 3
- Child folders: 13
- [`boot_patches.md`](https://github.com/mmm13921/fleur-overclock/blob/main/patches/boot_patches.md) — 46561 bytes; blob `032258dcfec0fa2cf97e11e3eb1192c6c77e0872`
- [`mods_all.py`](https://github.com/mmm13921/fleur-overclock/blob/main/patches/mods_all.py) — 34225 bytes; blob `cb1f9788bf883f1e33cd8f6af004c7bf982f490b`
- [`README.md`](https://github.com/mmm13921/fleur-overclock/blob/main/patches/README.md) — 3005 bytes; blob `bdf238fee5d8af5f09db8db2f51e8653d33e27be`

Child folders:
- `patches/apply`
- `patches/capacity`
- `patches/config`
- `patches/conservative`
- `patches/eevdf`
- `patches/filesystem`
- `patches/hmp`
- `patches/installers`
- `patches/limits`
- `patches/modem`
- `patches/overclock`
- `patches/scheduler`
- `patches/walt`

## `patches/apply`

- Direct files: 5
- Child folders: 0
- [`0001-official-419191-filesystem-mount-backport.py`](https://github.com/mmm13921/fleur-overclock/blob/main/patches/apply/0001-official-419191-filesystem-mount-backport.py) — 13064 bytes; blob `131dfffb0e221a48c8163118387df76f780130ba`
- [`0002-f2fs-projectid-metadata-compat.py`](https://github.com/mmm13921/fleur-overclock/blob/main/patches/apply/0002-f2fs-projectid-metadata-compat.py) — 9431 bytes; blob `7b7cb971503ab5da24a67f38b6f78d52c2d5f308`
- [`0003-fleur-hmp-eas-hybrid-scheduler.py`](https://github.com/mmm13921/fleur-overclock/blob/main/patches/apply/0003-fleur-hmp-eas-hybrid-scheduler.py) — 11859 bytes; blob `ae9bb436c6e74369d6dd95e5329bb32354d11d63`
- [`0004-android13-mediaprovider-fuse-projectid-bridge.py`](https://github.com/mmm13921/fleur-overclock/blob/main/patches/apply/0004-android13-mediaprovider-fuse-projectid-bridge.py) — 5856 bytes; blob `7b2abb3dbd74e27d81b537961be837bbff782ee1`
- [`README.md`](https://github.com/mmm13921/fleur-overclock/blob/main/patches/apply/README.md) — 345 bytes; blob `bffd07bf8bc3747d222dbaf3547b41443d86fe69`


## `patches/capacity`

- Direct files: 8
- Child folders: 0
- [`apply_capacity_margin_1.py`](https://github.com/mmm13921/fleur-overclock/blob/main/patches/capacity/apply_capacity_margin_1.py) — 2301 bytes; blob `af500c1f86fc0540f19e551ed74ebb955e27a9a1`
- [`apply_capacity_margin_10.py`](https://github.com/mmm13921/fleur-overclock/blob/main/patches/capacity/apply_capacity_margin_10.py) — 2311 bytes; blob `caf1b48859b7210cd32649fcceb87597fc558a81`
- [`apply_capacity_margin_stock.py`](https://github.com/mmm13921/fleur-overclock/blob/main/patches/capacity/apply_capacity_margin_stock.py) — 2930 bytes; blob `c1f867bc1068ecc53c272601fb1a85a0f3846607`
- [`apply_capacity_margin_sysctl.py`](https://github.com/mmm13921/fleur-overclock/blob/main/patches/capacity/apply_capacity_margin_sysctl.py) — 5942 bytes; blob `b83d55b7365fa386fc38267b8a5d9fb07207bc6b`
- [`apply_capacity_margin_zero.py`](https://github.com/mmm13921/fleur-overclock/blob/main/patches/capacity/apply_capacity_margin_zero.py) — 2725 bytes; blob `d5784c0b10af7d460e18a7b3cb2068c9afd5ef45`
- [`apply_schedutil_capacity_frequency.py`](https://github.com/mmm13921/fleur-overclock/blob/main/patches/capacity/apply_schedutil_capacity_frequency.py) — 3023 bytes; blob `e730aac1bd383ed706f0e84a64992692fdd9df51`
- [`apply_schedutil_static_capacity.py`](https://github.com/mmm13921/fleur-overclock/blob/main/patches/capacity/apply_schedutil_static_capacity.py) — 4347 bytes; blob `6d952c5fa2bd4dcb7bb5fe91ab426f4e036a103c`
- [`README.md`](https://github.com/mmm13921/fleur-overclock/blob/main/patches/capacity/README.md) — 1800 bytes; blob `e76de08ac19278df7a20c585e74eafb80e8c362e`


## `patches/config`

- Direct files: 3
- Child folders: 0
- [`0005-cgroup-v2-build-config.sh`](https://github.com/mmm13921/fleur-overclock/blob/main/patches/config/0005-cgroup-v2-build-config.sh) — 2272 bytes; blob `b38b57504d9c6d7e712352b4887afb0f0b7ff595`
- [`0006-hyperos-filesystem-build-config.sh`](https://github.com/mmm13921/fleur-overclock/blob/main/patches/config/0006-hyperos-filesystem-build-config.sh) — 3939 bytes; blob `545a8809526cbb321bee2ca4422c385ae043ab9c`
- [`README.md`](https://github.com/mmm13921/fleur-overclock/blob/main/patches/config/README.md) — 272 bytes; blob `325da6cd4f36cff8bd0f523ede8f9ca6e730ae7b`


## `patches/conservative`

- Direct files: 4
- Child folders: 0
- [`audit_conservative_governor.py`](https://github.com/mmm13921/fleur-overclock/blob/main/patches/conservative/audit_conservative_governor.py) — 2056 bytes; blob `865fc6d6b86e81f894653aeddcde318924a2109a`
- [`conservative-governor.md`](https://github.com/mmm13921/fleur-overclock/blob/main/patches/conservative/conservative-governor.md) — 1828 bytes; blob `22f1eb17d29168b4f16ba3a0f4c1bc1cc7d1a01f`
- [`patch_dbs_sampling_rate.py`](https://github.com/mmm13921/fleur-overclock/blob/main/patches/conservative/patch_dbs_sampling_rate.py) — 6081 bytes; blob `0df481a6db36648efbc284fb85fb7edfa84d76ea`
- [`README.md`](https://github.com/mmm13921/fleur-overclock/blob/main/patches/conservative/README.md) — 1144 bytes; blob `ccd0ff20c91fbc699370deba5f8465192a4a5e9a`


## `patches/eevdf`

- Direct files: 4
- Child folders: 0
- [`0001-eevdf-core-618.py`](https://github.com/mmm13921/fleur-overclock/blob/main/patches/eevdf/0001-eevdf-core-618.py) — 23851 bytes; blob `ec7c4c01be7a9e819ebad4c591116ede8080cf0f`
- [`apply_eevdf_legacy_cleanup.py`](https://github.com/mmm13921/fleur-overclock/blob/main/patches/eevdf/apply_eevdf_legacy_cleanup.py) — 2506 bytes; blob `329a9a091cab0b5f86709b36d1f647ebfea75bb9`
- [`audit_eevdf_618.py`](https://github.com/mmm13921/fleur-overclock/blob/main/patches/eevdf/audit_eevdf_618.py) — 2395 bytes; blob `320cc8c29d8fcb3cc6c942c1d24077f04788c3bf`
- [`README.md`](https://github.com/mmm13921/fleur-overclock/blob/main/patches/eevdf/README.md) — 1280 bytes; blob `5065923aded8d989567217093cb0097c1315bb77`


## `patches/filesystem`

- Direct files: 6
- Child folders: 0
- [`0001-official-419191-filesystem-mount-backport.py`](https://github.com/mmm13921/fleur-overclock/blob/main/patches/filesystem/0001-official-419191-filesystem-mount-backport.py) — 13064 bytes; blob `131dfffb0e221a48c8163118387df76f780130ba`
- [`0002-f2fs-projectid-metadata-compat.py`](https://github.com/mmm13921/fleur-overclock/blob/main/patches/filesystem/0002-f2fs-projectid-metadata-compat.py) — 9431 bytes; blob `7b7cb971503ab5da24a67f38b6f78d52c2d5f308`
- [`apply_f2fs_projectid_compat.py`](https://github.com/mmm13921/fleur-overclock/blob/main/patches/filesystem/apply_f2fs_projectid_compat.py) — 3357 bytes; blob `677d80ec378772893a878c5304805d9b0b767d7d`
- [`apply_fuse_passthrough_coherency.py`](https://github.com/mmm13921/fleur-overclock/blob/main/patches/filesystem/apply_fuse_passthrough_coherency.py) — 5812 bytes; blob `3b784266c2b5a79bd0457c3b4a0777a7983f1930`
- [`apply_official_419191_fs_mount.py`](https://github.com/mmm13921/fleur-overclock/blob/main/patches/filesystem/apply_official_419191_fs_mount.py) — 13064 bytes; blob `131dfffb0e221a48c8163118387df76f780130ba`
- [`README.md`](https://github.com/mmm13921/fleur-overclock/blob/main/patches/filesystem/README.md) — 1273 bytes; blob `cb157613f71e5e7954eee0d233eef1c5b478bb4d`


## `patches/hmp`

- Direct files: 2
- Child folders: 1
- [`apply_hmp_mt6781.py`](https://github.com/mmm13921/fleur-overclock/blob/main/patches/hmp/apply_hmp_mt6781.py) — 22134 bytes; blob `92b09eb12f6496139e8561e447bad2ac6d84fd4e`
- [`README.md`](https://github.com/mmm13921/fleur-overclock/blob/main/patches/hmp/README.md) — 1297 bytes; blob `7bb7b1b6af272c85e3da8602c6c2bf4fdc761906`

Child folders:
- `patches/hmp/reference`

## `patches/hmp/reference`

- Direct files: 4
- Child folders: 0
- [`hmp.c`](https://github.com/mmm13921/fleur-overclock/blob/main/patches/hmp/reference/hmp.c) — 41092 bytes; blob `3b07989d1adfe917a6b1ecd43d9f5f17360c2f67`
- [`hmp.h`](https://github.com/mmm13921/fleur-overclock/blob/main/patches/hmp/reference/hmp.h) — 3646 bytes; blob `ac32cf529accfd147bd4bf7d0f7a044618bbb3e7`
- [`README.md`](https://github.com/mmm13921/fleur-overclock/blob/main/patches/hmp/reference/README.md) — 391 bytes; blob `0d3fab086bb6bd6c4a3f4a9298d13c5b7e7ddc7a`
- [`sched.h`](https://github.com/mmm13921/fleur-overclock/blob/main/patches/hmp/reference/sched.h) — 3655 bytes; blob `6cfb83f9cfbd6a413a0b901fce124d87c1fb8301`


## `patches/installers`

- Direct files: 3
- Child folders: 0
- [`anykernel-f2fs-projectid-test.sh`](https://github.com/mmm13921/fleur-overclock/blob/main/patches/installers/anykernel-f2fs-projectid-test.sh) — 746 bytes; blob `f3b86f582e1e4edb75e106e1ee688c91ed3ddfee`
- [`anykernel-hmp-eas-hybrid.sh`](https://github.com/mmm13921/fleur-overclock/blob/main/patches/installers/anykernel-hmp-eas-hybrid.sh) — 828 bytes; blob `b9b1687a944756959459fb5f7163e2e16340a4f9`
- [`README.md`](https://github.com/mmm13921/fleur-overclock/blob/main/patches/installers/README.md) — 293 bytes; blob `fc03459fecb431337c00977df8608892dea9a90e`


## `patches/limits`

- Direct files: 3
- Child folders: 0
- [`apply_tunable_limits.py`](https://github.com/mmm13921/fleur-overclock/blob/main/patches/limits/apply_tunable_limits.py) — 17733 bytes; blob `62b133b35de89bd463edbb7267f36d86a77ceac1`
- [`README.md`](https://github.com/mmm13921/fleur-overclock/blob/main/patches/limits/README.md) — 1289 bytes; blob `a209cf1e22a38663fcd0445b3a8c9bf6066ce7cc`
- [`scheduler-vm-tunable-limits.md`](https://github.com/mmm13921/fleur-overclock/blob/main/patches/limits/scheduler-vm-tunable-limits.md) — 2471 bytes; blob `ae181e52e7d5ccf4df727d5056cb19780103b191`


## `patches/modem`

- Direct files: 3
- Child folders: 0
- [`apply_modem_pm_compat.py`](https://github.com/mmm13921/fleur-overclock/blob/main/patches/modem/apply_modem_pm_compat.py) — 2716 bytes; blob `938dc37298a51da26e61769cd6c1aaeebc12b7c4`
- [`modem-resume-comparison.md`](https://github.com/mmm13921/fleur-overclock/blob/main/patches/modem/modem-resume-comparison.md) — 3797 bytes; blob `78ff9944638feab40a688eb972f269a1bf4d2256`
- [`README.md`](https://github.com/mmm13921/fleur-overclock/blob/main/patches/modem/README.md) — 1035 bytes; blob `1e6b3371be8bd3a7d5dde3affe4cb8592bedae93`


## `patches/overclock`

- Direct files: 5
- Child folders: 0
- [`apply_gpu1100.sh`](https://github.com/mmm13921/fleur-overclock/blob/main/patches/overclock/apply_gpu1100.sh) — 3457 bytes; blob `46ae57fe8856db3ef582aaee9c7b7def719c9f4b`
- [`apply_oc1_2200.sh`](https://github.com/mmm13921/fleur-overclock/blob/main/patches/overclock/apply_oc1_2200.sh) — 199 bytes; blob `5dfc13dd7f0ce27498e38085289306fb1fbb6de8`
- [`apply_oc2_2200.sh`](https://github.com/mmm13921/fleur-overclock/blob/main/patches/overclock/apply_oc2_2200.sh) — 8134 bytes; blob `347529d3e87adad8b43e40bcce43dc5be8454d68`
- [`apply_oc3_2200.sh`](https://github.com/mmm13921/fleur-overclock/blob/main/patches/overclock/apply_oc3_2200.sh) — 8134 bytes; blob `dd7d6e26f85e7dbd5528d81a2bd6bdb42235aeb3`
- [`README.md`](https://github.com/mmm13921/fleur-overclock/blob/main/patches/overclock/README.md) — 1082 bytes; blob `91d623d3eaaf1f8d3d2d9f4b53e8d571ba8088ff`


## `patches/scheduler`

- Direct files: 3
- Child folders: 0
- [`apply_sched_nr_latency_1.sh`](https://github.com/mmm13921/fleur-overclock/blob/main/patches/scheduler/apply_sched_nr_latency_1.sh) — 2834 bytes; blob `0ce848aa7d7e0fb2a62eb7c51b51cd2ff69534d0`
- [`apply_scheduler_modes.py`](https://github.com/mmm13921/fleur-overclock/blob/main/patches/scheduler/apply_scheduler_modes.py) — 8205 bytes; blob `3b87f498fc592372919ff3584dfcc8e17fd33846`
- [`README.md`](https://github.com/mmm13921/fleur-overclock/blob/main/patches/scheduler/README.md) — 1069 bytes; blob `b89c6778d28ff34bf0c3f7189eb6cad579047e42`


## `patches/walt`

- Direct files: 6
- Child folders: 1
- [`apply_walt_controls_mt6781.py`](https://github.com/mmm13921/fleur-overclock/blob/main/patches/walt/apply_walt_controls_mt6781.py) — 11100 bytes; blob `0f368c6c5a5f7de7774f7a0528cfb58e4be3504a`
- [`apply_walt_mt6781.py`](https://github.com/mmm13921/fleur-overclock/blob/main/patches/walt/apply_walt_mt6781.py) — 32766 bytes; blob `45bc282b0632ba5cd1d0152e6f894b9b5fc5e505`
- [`apply_waltgov_mt6781.py`](https://github.com/mmm13921/fleur-overclock/blob/main/patches/walt/apply_waltgov_mt6781.py) — 14874 bytes; blob `d970eff90316790cb62d7852169e4553c67e7b3f`
- [`README.md`](https://github.com/mmm13921/fleur-overclock/blob/main/patches/walt/README.md) — 2122 bytes; blob `916b54c3b3d1ab92e5646577cabb74557f4d6372`
- [`walt_runtime_check.sh`](https://github.com/mmm13921/fleur-overclock/blob/main/patches/walt/walt_runtime_check.sh) — 5521 bytes; blob `443b8f91093501826b2c9ab5528fdaf3118ef534`
- [`walt-proc-sysctl.md`](https://github.com/mmm13921/fleur-overclock/blob/main/patches/walt/walt-proc-sysctl.md) — 15431 bytes; blob `134807b3ef76f50c80ef18d9ddfc0ef4137996b1`

Child folders:
- `patches/walt/reference`

## `patches/walt/reference`

- Direct files: 4
- Child folders: 0
- [`hmp.h`](https://github.com/mmm13921/fleur-overclock/blob/main/patches/walt/reference/hmp.h) — 3646 bytes; blob `ac32cf529accfd147bd4bf7d0f7a044618bbb3e7`
- [`README.md`](https://github.com/mmm13921/fleur-overclock/blob/main/patches/walt/reference/README.md) — 357 bytes; blob `f6db4334e0d0dcd88d9c82647336f82c6ec04b3a`
- [`walt.c`](https://github.com/mmm13921/fleur-overclock/blob/main/patches/walt/reference/walt.c) — 25822 bytes; blob `2307818e8b17e872ddf3f8930845e49e03d7e251`
- [`walt.h`](https://github.com/mmm13921/fleur-overclock/blob/main/patches/walt/reference/walt.h) — 2905 bytes; blob `f58178d2d9c48316bb84f50186b77f125d6dbf59`


## `RAM-OC`

- Direct files: 1
- Child folders: 0
- [`README.md`](https://github.com/mmm13921/fleur-overclock/blob/main/RAM-OC/README.md) — 8081 bytes; blob `7118e27bc8bc022723a5a77682c94d1698fbf356`


## `repository-audit`

- Direct files: 4
- Child folders: 0
- [`branch-deltas.md`](https://github.com/mmm13921/fleur-overclock/blob/main/repository-audit/branch-deltas.md) — 7873 bytes; blob `d3782298f325f85f2aeeb9fb571c1d89c492c8b1`
- [`main-change-stats.md`](https://github.com/mmm13921/fleur-overclock/blob/main/repository-audit/main-change-stats.md) — 956 bytes; blob `c64641c239d0c0e08d5b8927826015c7631898b1`
- [`main-changed-files.tsv`](https://github.com/mmm13921/fleur-overclock/blob/main/repository-audit/main-changed-files.tsv) — 17392 bytes; blob `0b046a228736c3800c81592fa9cdb1581088823b`
- [`README.md`](https://github.com/mmm13921/fleur-overclock/blob/main/repository-audit/README.md) — 2915 bytes; blob `181cee78eca19b51ffd81d64added0763bd34108`


## `research`

- Direct files: 0
- Child folders: 1
- No direct files.

Child folders:
- `research/android13-mediaprovider`

## `research/android13-mediaprovider`

- Direct files: 2
- Child folders: 0
- [`apply_projectid_ioctl_bridge.py`](https://github.com/mmm13921/fleur-overclock/blob/main/research/android13-mediaprovider/apply_projectid_ioctl_bridge.py) — 5856 bytes; blob `7b2abb3dbd74e27d81b537961be837bbff782ee1`
- [`README.md`](https://github.com/mmm13921/fleur-overclock/blob/main/research/android13-mediaprovider/README.md) — 2285 bytes; blob `9cf1e9151a639f98ff91bebfe69966bf470ad159`


## `scripts`

- Direct files: 58
- Child folders: 0
- [`anykernel_gpu1100.sh`](https://github.com/mmm13921/fleur-overclock/blob/main/scripts/anykernel_gpu1100.sh) — 678 bytes; blob `475a2dd2649f7f07657a1dfc0bc426d067c8d9a8`
- [`anykernel_hyperos_compat.sh`](https://github.com/mmm13921/fleur-overclock/blob/main/scripts/anykernel_hyperos_compat.sh) — 1030 bytes; blob `3f30478f497acffe0a994472c480ebb3e59be95c`
- [`anykernel_meys_v1_eevdf.sh`](https://github.com/mmm13921/fleur-overclock/blob/main/scripts/anykernel_meys_v1_eevdf.sh) — 782 bytes; blob `9652b5f2088f846aedcc3ec410412cb87dad8499`
- [`anykernel_meys_v12_android_data.sh`](https://github.com/mmm13921/fleur-overclock/blob/main/scripts/anykernel_meys_v12_android_data.sh) — 811 bytes; blob `dd4ec2a94d3bdaabae44e2d551ce021b88a3b6ba`
- [`anykernel_meys_v12_stability.sh`](https://github.com/mmm13921/fleur-overclock/blob/main/scripts/anykernel_meys_v12_stability.sh) — 705 bytes; blob `e1cf160750beca8539671942e377f5ed82bce2f2`
- [`anykernel_modem_resume_test.sh`](https://github.com/mmm13921/fleur-overclock/blob/main/scripts/anykernel_modem_resume_test.sh) — 733 bytes; blob `645916ed88da87286e3ad01fcb319f733bce48e3`
- [`anykernel_oc1_hotfix.sh`](https://github.com/mmm13921/fleur-overclock/blob/main/scripts/anykernel_oc1_hotfix.sh) — 786 bytes; blob `396cd86f730b430ecdf1b7c06ff48c06b710f793`
- [`anykernel_oc1.sh`](https://github.com/mmm13921/fleur-overclock/blob/main/scripts/anykernel_oc1.sh) — 621 bytes; blob `fd6ea523bdd10f6a573686dccdc8f610f34a6e61`
- [`anykernel_oc2.sh`](https://github.com/mmm13921/fleur-overclock/blob/main/scripts/anykernel_oc2.sh) — 691 bytes; blob `4e436c2e65af054909f73d861abdd3772a40cff7`
- [`anykernel_oc3.sh`](https://github.com/mmm13921/fleur-overclock/blob/main/scripts/anykernel_oc3.sh) — 691 bytes; blob `624f8744199123d144df6ed6315e7636c57c07e5`
- [`anykernel_sched_nr_latency_1.sh`](https://github.com/mmm13921/fleur-overclock/blob/main/scripts/anykernel_sched_nr_latency_1.sh) — 806 bytes; blob `74370b8cf92a4c89cb2ac6865cc3c1e14573ada1`
- [`anykernel_scheduler_modes.sh`](https://github.com/mmm13921/fleur-overclock/blob/main/scripts/anykernel_scheduler_modes.sh) — 825 bytes; blob `c6a01e0d432bbea43f1d14f6e34432876c2476c6`
- [`anykernel_sspm_thermal_throttle_off.sh`](https://github.com/mmm13921/fleur-overclock/blob/main/scripts/anykernel_sspm_thermal_throttle_off.sh) — 957 bytes; blob `dcbcaafe033c92f5beb8e14008f3a95ae5f44065`
- [`anykernel_storage_projectid.sh`](https://github.com/mmm13921/fleur-overclock/blob/main/scripts/anykernel_storage_projectid.sh) — 746 bytes; blob `f3b86f582e1e4edb75e106e1ee688c91ed3ddfee`
- [`apply_capacity_margin_1.py`](https://github.com/mmm13921/fleur-overclock/blob/main/scripts/apply_capacity_margin_1.py) — 2301 bytes; blob `af500c1f86fc0540f19e551ed74ebb955e27a9a1`
- [`apply_capacity_margin_10.py`](https://github.com/mmm13921/fleur-overclock/blob/main/scripts/apply_capacity_margin_10.py) — 2311 bytes; blob `caf1b48859b7210cd32649fcceb87597fc558a81`
- [`apply_capacity_margin_stock.py`](https://github.com/mmm13921/fleur-overclock/blob/main/scripts/apply_capacity_margin_stock.py) — 2930 bytes; blob `c1f867bc1068ecc53c272601fb1a85a0f3846607`
- [`apply_capacity_margin_sysctl.py`](https://github.com/mmm13921/fleur-overclock/blob/main/scripts/apply_capacity_margin_sysctl.py) — 5942 bytes; blob `b83d55b7365fa386fc38267b8a5d9fb07207bc6b`
- [`apply_capacity_margin_zero.py`](https://github.com/mmm13921/fleur-overclock/blob/main/scripts/apply_capacity_margin_zero.py) — 2725 bytes; blob `d5784c0b10af7d460e18a7b3cb2068c9afd5ef45`
- [`apply_eevdf_legacy_cleanup.py`](https://github.com/mmm13921/fleur-overclock/blob/main/scripts/apply_eevdf_legacy_cleanup.py) — 2506 bytes; blob `329a9a091cab0b5f86709b36d1f647ebfea75bb9`
- [`apply_f2fs_projectid_compat.py`](https://github.com/mmm13921/fleur-overclock/blob/main/scripts/apply_f2fs_projectid_compat.py) — 3357 bytes; blob `677d80ec378772893a878c5304805d9b0b767d7d`
- [`apply_fuse_passthrough_coherency.py`](https://github.com/mmm13921/fleur-overclock/blob/main/scripts/apply_fuse_passthrough_coherency.py) — 5812 bytes; blob `3b784266c2b5a79bd0457c3b4a0777a7983f1930`
- [`apply_gpu1100.sh`](https://github.com/mmm13921/fleur-overclock/blob/main/scripts/apply_gpu1100.sh) — 3457 bytes; blob `46ae57fe8856db3ef582aaee9c7b7def719c9f4b`
- [`apply_hmp_mt6781.py`](https://github.com/mmm13921/fleur-overclock/blob/main/scripts/apply_hmp_mt6781.py) — 22148 bytes; blob `e8985b73f8eb0889afa6994ede5e8410ba4b6e99`
- [`apply_modem_pm_compat.py`](https://github.com/mmm13921/fleur-overclock/blob/main/scripts/apply_modem_pm_compat.py) — 2716 bytes; blob `938dc37298a51da26e61769cd6c1aaeebc12b7c4`
- [`apply_oc1_2200.sh`](https://github.com/mmm13921/fleur-overclock/blob/main/scripts/apply_oc1_2200.sh) — 199 bytes; blob `5dfc13dd7f0ce27498e38085289306fb1fbb6de8`
- [`apply_oc2_2200.sh`](https://github.com/mmm13921/fleur-overclock/blob/main/scripts/apply_oc2_2200.sh) — 8134 bytes; blob `347529d3e87adad8b43e40bcce43dc5be8454d68`
- [`apply_oc3_2200.sh`](https://github.com/mmm13921/fleur-overclock/blob/main/scripts/apply_oc3_2200.sh) — 8134 bytes; blob `dd7d6e26f85e7dbd5528d81a2bd6bdb42235aeb3`
- [`apply_official_419191_fs_mount.py`](https://github.com/mmm13921/fleur-overclock/blob/main/scripts/apply_official_419191_fs_mount.py) — 13064 bytes; blob `131dfffb0e221a48c8163118387df76f780130ba`
- [`apply_sched_nr_latency_1.sh`](https://github.com/mmm13921/fleur-overclock/blob/main/scripts/apply_sched_nr_latency_1.sh) — 2834 bytes; blob `0ce848aa7d7e0fb2a62eb7c51b51cd2ff69534d0`
- [`apply_scheduler_modes.py`](https://github.com/mmm13921/fleur-overclock/blob/main/scripts/apply_scheduler_modes.py) — 8205 bytes; blob `3b87f498fc592372919ff3584dfcc8e17fd33846`
- [`apply_schedutil_capacity_frequency.py`](https://github.com/mmm13921/fleur-overclock/blob/main/scripts/apply_schedutil_capacity_frequency.py) — 3023 bytes; blob `e730aac1bd383ed706f0e84a64992692fdd9df51`
- [`apply_schedutil_static_capacity.py`](https://github.com/mmm13921/fleur-overclock/blob/main/scripts/apply_schedutil_static_capacity.py) — 4347 bytes; blob `6d952c5fa2bd4dcb7bb5fe91ab426f4e036a103c`
- [`apply_tunable_limits.py`](https://github.com/mmm13921/fleur-overclock/blob/main/scripts/apply_tunable_limits.py) — 17733 bytes; blob `62b133b35de89bd463edbb7267f36d86a77ceac1`
- [`apply_virtual_cores.py`](https://github.com/mmm13921/fleur-overclock/blob/main/scripts/apply_virtual_cores.py) — 21362 bytes; blob `be16630d6bc39cdd5accdd81080b1966f4d9647e`
- [`apply_walt_controls_mt6781.py`](https://github.com/mmm13921/fleur-overclock/blob/main/scripts/apply_walt_controls_mt6781.py) — 11100 bytes; blob `0f368c6c5a5f7de7774f7a0528cfb58e4be3504a`
- [`apply_walt_mt6781.py`](https://github.com/mmm13921/fleur-overclock/blob/main/scripts/apply_walt_mt6781.py) — 32783 bytes; blob `614308cdc2130d412404799f5c41296d72ebbe6a`
- [`apply_waltgov_mt6781.py`](https://github.com/mmm13921/fleur-overclock/blob/main/scripts/apply_waltgov_mt6781.py) — 14874 bytes; blob `d970eff90316790cb62d7852169e4553c67e7b3f`
- [`audit_android_storage.py`](https://github.com/mmm13921/fleur-overclock/blob/main/scripts/audit_android_storage.py) — 3544 bytes; blob `cae6735602bd19e6a3ac37b37337f0f4d081c7f6`
- [`audit_cgroup_interfaces.py`](https://github.com/mmm13921/fleur-overclock/blob/main/scripts/audit_cgroup_interfaces.py) — 6806 bytes; blob `fd9fae50e5e92897d9333ff70cb733c1481a66d5`
- [`audit_conservative_governor.py`](https://github.com/mmm13921/fleur-overclock/blob/main/scripts/audit_conservative_governor.py) — 2056 bytes; blob `865fc6d6b86e81f894653aeddcde318924a2109a`
- [`audit_dbs_sampling_rate.py`](https://github.com/mmm13921/fleur-overclock/blob/main/scripts/audit_dbs_sampling_rate.py) — 4046 bytes; blob `1141e31b05a487f0e01fadf6699158e8f195e53b`
- [`audit_gpu1100_image.py`](https://github.com/mmm13921/fleur-overclock/blob/main/scripts/audit_gpu1100_image.py) — 1013 bytes; blob `13d9c84646afbb888aea1f8e65825e7c803f9d01`
- [`audit_hyperos_compat.py`](https://github.com/mmm13921/fleur-overclock/blob/main/scripts/audit_hyperos_compat.py) — 8508 bytes; blob `71319f7d007b6f3e817a831e1c327d5148dacee6`
- [`audit_oc2_image.py`](https://github.com/mmm13921/fleur-overclock/blob/main/scripts/audit_oc2_image.py) — 3489 bytes; blob `a45c43b5d9b770ee0acf9e00943f203fd9a4df9a`
- [`audit_oc3_image.py`](https://github.com/mmm13921/fleur-overclock/blob/main/scripts/audit_oc3_image.py) — 3489 bytes; blob `94e4ff0bd4f0a735a2d1b988032bab9eaded44a2`
- [`build_gpu1100.sh`](https://github.com/mmm13921/fleur-overclock/blob/main/scripts/build_gpu1100.sh) — 2544 bytes; blob `ebef580ee4bf61990b1bc60517ca393220244292`
- [`build_kernel.sh`](https://github.com/mmm13921/fleur-overclock/blob/main/scripts/build_kernel.sh) — 26337 bytes; blob `92bfc050a18ce8b054481ab7a533f8264a8715ec`
- [`build_sched_nr_latency_1.sh`](https://github.com/mmm13921/fleur-overclock/blob/main/scripts/build_sched_nr_latency_1.sh) — 9632 bytes; blob `0863026431537426f8d36eb30523679a6212954d`
- [`build_sspm_thermal_throttle_off.sh`](https://github.com/mmm13921/fleur-overclock/blob/main/scripts/build_sspm_thermal_throttle_off.sh) — 12747 bytes; blob `a273d7dbdc1911bab35b24d74822831886f00516`
- [`check_cgroup_runtime.sh`](https://github.com/mmm13921/fleur-overclock/blob/main/scripts/check_cgroup_runtime.sh) — 1473 bytes; blob `baf03638b586362d3aff061321911d676f9ce14e`
- [`configure_cgroup_v2.sh`](https://github.com/mmm13921/fleur-overclock/blob/main/scripts/configure_cgroup_v2.sh) — 1184 bytes; blob `484e7a5abdbc9402786ca788c8adf0a5de13bba4`
- [`configure_hyperos_fs.sh`](https://github.com/mmm13921/fleur-overclock/blob/main/scripts/configure_hyperos_fs.sh) — 4204 bytes; blob `2e3e6c163790f521cde01b0c57b14ec63d75ca74`
- [`cpuset_v2.sh`](https://github.com/mmm13921/fleur-overclock/blob/main/scripts/cpuset_v2.sh) — 3800 bytes; blob `f19ae55063a6b464044fd6d5a8109a91b15c2151`
- [`patch_dbs_sampling_rate.py`](https://github.com/mmm13921/fleur-overclock/blob/main/scripts/patch_dbs_sampling_rate.py) — 6081 bytes; blob `0df481a6db36648efbc284fb85fb7edfa84d76ea`
- [`port_mods.py`](https://github.com/mmm13921/fleur-overclock/blob/main/scripts/port_mods.py) — 30242 bytes; blob `90a28de5c012118937d10458d16d5f709e0732af`
- [`README.md`](https://github.com/mmm13921/fleur-overclock/blob/main/scripts/README.md) — 1240 bytes; blob `23e8999ebefb5a231c96ea22565f38586f5777f1`
- [`walt_runtime_check.sh`](https://github.com/mmm13921/fleur-overclock/blob/main/scripts/walt_runtime_check.sh) — 5521 bytes; blob `443b8f91093501826b2c9ab5528fdaf3118ef534`


## `vendor`

- Direct files: 0
- Child folders: 3
- No direct files.

Child folders:
- `vendor/hmp-fleur-4.14`
- `vendor/walt-fleur-4.14`
- `vendor/walt-qualcomm-4.19`

## `vendor/hmp-fleur-4.14`

- Direct files: 4
- Child folders: 0
- [`hmp.c`](https://github.com/mmm13921/fleur-overclock/blob/main/vendor/hmp-fleur-4.14/hmp.c) — 41092 bytes; blob `3b07989d1adfe917a6b1ecd43d9f5f17360c2f67`
- [`hmp.h`](https://github.com/mmm13921/fleur-overclock/blob/main/vendor/hmp-fleur-4.14/hmp.h) — 3646 bytes; blob `ac32cf529accfd147bd4bf7d0f7a044618bbb3e7`
- [`README.md`](https://github.com/mmm13921/fleur-overclock/blob/main/vendor/hmp-fleur-4.14/README.md) — 996 bytes; blob `673f9d1aadb95c5e352cb1951faeff1e758e31ac`
- [`sched.h`](https://github.com/mmm13921/fleur-overclock/blob/main/vendor/hmp-fleur-4.14/sched.h) — 3655 bytes; blob `6cfb83f9cfbd6a413a0b901fce124d87c1fb8301`


## `vendor/walt-fleur-4.14`

- Direct files: 4
- Child folders: 0
- [`hmp.h`](https://github.com/mmm13921/fleur-overclock/blob/main/vendor/walt-fleur-4.14/hmp.h) — 3646 bytes; blob `ac32cf529accfd147bd4bf7d0f7a044618bbb3e7`
- [`README.md`](https://github.com/mmm13921/fleur-overclock/blob/main/vendor/walt-fleur-4.14/README.md) — 1377 bytes; blob `5dcee7eeb8635cbf2bac1ffb3dbf74f4c7265f43`
- [`walt.c`](https://github.com/mmm13921/fleur-overclock/blob/main/vendor/walt-fleur-4.14/walt.c) — 25822 bytes; blob `2307818e8b17e872ddf3f8930845e49e03d7e251`
- [`walt.h`](https://github.com/mmm13921/fleur-overclock/blob/main/vendor/walt-fleur-4.14/walt.h) — 2905 bytes; blob `f58178d2d9c48316bb84f50186b77f125d6dbf59`


## `vendor/walt-qualcomm-4.19`

- Direct files: 3
- Child folders: 0
- [`README.md`](https://github.com/mmm13921/fleur-overclock/blob/main/vendor/walt-qualcomm-4.19/README.md) — 1444 bytes; blob `0dcabc899db1d90b98c510a01df52982e1a21599`
- [`walt.c`](https://github.com/mmm13921/fleur-overclock/blob/main/vendor/walt-qualcomm-4.19/walt.c) — 102414 bytes; blob `f4c526e939f79dbf43961049a22b701fc2219145`
- [`walt.h`](https://github.com/mmm13921/fleur-overclock/blob/main/vendor/walt-qualcomm-4.19/walt.h) — 14994 bytes; blob `36eaff2613c69a0c681afe165a9cdb38681aa543`


## `virtual-core`

- Direct files: 5
- Child folders: 0
- [`architecture.md`](https://github.com/mmm13921/fleur-overclock/blob/main/virtual-core/architecture.md) — 1560 bytes; blob `58f87a2f5d3f99ab0aa4ffcfdf0c5ab6b9b1c77b`
- [`build-history.md`](https://github.com/mmm13921/fleur-overclock/blob/main/virtual-core/build-history.md) — 1148 bytes; blob `d2d496cfcaf22011b9562a93b409b348be3896e2`
- [`interfaces.md`](https://github.com/mmm13921/fleur-overclock/blob/main/virtual-core/interfaces.md) — 2147 bytes; blob `0367b530f1bef15054514a4113dcd573763c1908`
- [`README.md`](https://github.com/mmm13921/fleur-overclock/blob/main/virtual-core/README.md) — 3828 bytes; blob `76e59541e946807634f394a5e84111b6d9b55608`
- [`validation.md`](https://github.com/mmm13921/fleur-overclock/blob/main/virtual-core/validation.md) — 2211 bytes; blob `c55aa80fe203f02fe2411f19dbd7e526dfa0e7b1`


## `VSMT`

- Direct files: 5
- Child folders: 0
- [`architecture.md`](https://github.com/mmm13921/fleur-overclock/blob/main/VSMT/architecture.md) — 2056 bytes; blob `1178e486be1245fc5353ccb5dd84eac768574dec`
- [`integration.md`](https://github.com/mmm13921/fleur-overclock/blob/main/VSMT/integration.md) — 1920 bytes; blob `8df62013911a47a6893685cbf691b9664742b320`
- [`interfaces.md`](https://github.com/mmm13921/fleur-overclock/blob/main/VSMT/interfaces.md) — 1312 bytes; blob `982883b598c8769ec542eaee71456207f007c98f`
- [`README.md`](https://github.com/mmm13921/fleur-overclock/blob/main/VSMT/README.md) — 3300 bytes; blob `5a277da0769b3bc08748ea98cc4b781bc948ebea`
- [`validation.md`](https://github.com/mmm13921/fleur-overclock/blob/main/VSMT/validation.md) — 2084 bytes; blob `6cdc4a5c19c25b431dc6e576c13214679c6cbcb8`

