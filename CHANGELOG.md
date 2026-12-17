# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/) and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

> Content of release :
>
>- **Added** for new features.
>- **Changed** for changes in existing functionality.
>- **Deprecated** for soon-to-be removed features.
>- **Removed** for now removed features.
>- **Fixed** for any bug fixes.
>- **Security** in case of vulnerabilities.

## [1.0a17] - 2026-12-17

### Added

- [PR#42](https://github.com/RS-PYTHON/rs-workflow-deployment/pull/42) : Deploy the Sentinel-1 ARD quicklook flow in a common quicklook application

### Changed

- [PR#41](https://github.com/RS-PYTHON/rs-workflow-deployment/pull/41) : Deploy the Prefect flows from the rs-client-libraries image, in a few seconds

### Fixed

- [PR#44](https://github.com/RS-PYTHON/rs-workflow-deployment/pull/44) : Delete the Prefect deployment and automation jobs once finished
- [PR#43](https://github.com/RS-PYTHON/rs-workflow-deployment/pull/43) : Update the existing Prefect automations instead of duplicating them

## [1.0a16] - 2026-11-23

### Added

- [RSPY-1188](https://github.com/RS-PYTHON/rs-workflow-deployment/pull/36⁠) : Support CPM "Fast_zarr" and obstore - #
- [RSPY-1264](https://github.com/RS-PYTHON/rs-workflow-deployment/pull/38⁠) : Deploy all the systematic processing automations in a single application
- [RSPY-1262](https://github.com/RS-PYTHON/rs-workflow-deployment/pull/37) : Update prefect from 3.8.7 to 3.9.1

## [1.0a15] - 2026-10-22

### Added

- [RSPY-1069](https://github.com/RS-PYTHON/rs-workflow-deployment/pull/30) : Update prefect image to 3.8.7
- [PR#31](https://github.com/RS-PYTHON/rs-workflow-deployment/pull/31) : RSPY-954: Add the README - #31
- [PR#34](https://github.com/RS-PYTHON/rs-workflow-deployment/pull/34) : RSPY-1025: Deploy the S1 ARD flows
- [PR#35](https://github.com/RS-PYTHON/rs-workflow-deployment/pull/35) : RSPY-1234: Deploy the systematic processing of the Level-0 and Sentinel-3 OLCI products


### Fixed

- [PR#32](https://github.com/RS-PYTHON/rs-workflow-deployment/pull/32) : RSPY-1229: Download and cache the Trivy databases once per day

## [1.0a14] - 2026-09-29

### Added

- [RSPY-1160](https://github.com/RS-PYTHON/rs-workflow-deployment/pull/26) : S3L1andL2 quicklooks automation
- [RSPY-1159](https://github.com/RS-PYTHON/rs-workflow-deployment/pull/25) : Automation on demand OLCI1 -> OLCI2 - #25

### Fixed

- [PR#27](https://github.com/RS-PYTHON/rs-workflow-deployment/pull/27) : ci: fit wrapper when monitoring is not deployed

## [1.0a13] - 2026-08-31

### Added

- [RSPY-1118](https://github.com/RS-PYTHON/rs-workflow-deployment/pull/22) : Prefect Automation S3 deployment
- [RSPY-1000](https://github.com/RS-PYTHON/rs-workflow-deployment/pull/18) : S3 L1 OLCI
- [PR#23](https://github.com/RS-PYTHON/rs-workflow-deployment/pull/23) : Deploy the aux_staging flow as 'Stage Aux CQL2'

### Changed

- [PR#23](https://github.com/RS-PYTHON/rs-workflow-deployment/pull/21) : Add wrapper in ci
- Fixed version to v1.0a13

## [1.0a12] - 2026-07-21

### Added

- [RSPY-1099](https://github.com/RS-PYTHON/rs-workflow-deployment/pull/16) : First benchmarking flow
- [PR#17](https://github.com/RS-PYTHON/rs-workflow-deployment/pull/17) :  Deploy conversion flows
- [RSPY-289](https://github.com/RS-PYTHON/rs-workflow-deployment/pull/19) : add the new flow in operation-flows

### Changed

- [PR#15](https://github.com/RS-PYTHON/rs-workflow-deployment/pull/15) : Update prefect version to 3.7.5

## [1.0a11] - 2026-06-19

### Changed

- [PR#13](https://github.com/RS-PYTHON/rs-workflow-deployment/pull/13) : update CI to delete specific app
- Rename auxip to aux

## [1.0a10] - 2026-06-03

### Changed

- [PR#9](https://github.com/RS-PYTHON/rs-workflow-deployment/pull/9) : Update to force deployment prefect deployment in version previously cloned
- [RSPY-1071](https://github.com/RS-PYTHON/rs-workflow-deployment/pull/11) : Update to Prefect 3.6.29
- [PR#10](https://github.com/RS-PYTHON/rs-workflow-deployment/pull/10) : Update workpool, deployment and tags
- Updated tag from v1.0a9 to v1.0a10

## [1.0a9] - 2026-04-27

### Changed

- Updated tag from v1.0a8.post2 to v1.0a9

## [1.0a8] - 2026-03-30

### Changed

- Updated tag from develop to v1.0a8.post2
