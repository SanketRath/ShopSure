# JUnit Test Execution Summary

## Run environment

- Date: 2026-11-30
- Build tool: Apache Maven
- Test framework: JUnit 5
- Coverage tool: JaCoCo 0.8.12
- Java target: Java 17

## Result

| Tests | Failures | Errors | Skipped | Result |
|---:|---:|---:|---:|---|
| 6 | 0 | 0 | 0 | Passed |

## JaCoCo result

| Metric | Covered / Total | Percentage |
|---|---:|---:|
| Instructions | 200 / 205 | 97% |
| Branches | 14 / 16 | 87% |
| Lines | 42 / 43 | 97% |
| Methods | 11 / 11 | 100% |
| Classes | 1 / 1 | 100% |

## Interpretation

The tests cover the major ShopSure cart scenarios: subtotal calculation, item count, stock limits, quantity updates, removal, unknown products, invalid quantities, reset, and invalid product configuration. One line remains uncovered: rejecting an over-stock quantity in `updateItem`. The tests cover the corresponding rejection in `addItem`, but not both operations.
