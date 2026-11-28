# JUnit Test Execution Summary

## Run environment

- Date: 2026-11-29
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
| Lines | 43 / 43 | 100% |
| Methods | 11 / 11 | 100% |
| Classes | 1 / 1 | 100% |

## Interpretation

The tests cover the major ShopSure cart scenarios: subtotal calculation, item count, stock limits, quantity updates, removal, unknown products, invalid quantities, reset, and invalid product configuration. Instruction and line coverage are strong. Branch coverage is lower because a few conditions have not been exercised by the current test set.
