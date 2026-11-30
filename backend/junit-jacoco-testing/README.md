# JUnit and JaCoCo Testing Module

This standalone Java module models cart business rules and uses JUnit 5 to test them and JaCoCo to generate an HTML code-coverage report.

## 1. Requirements

- Windows with Java 17 or newer
- Apache Maven 3.8 or newer

Check tools:

```powershell
java -version
mvn -version
```

## 2. Run all JUnit tests

Open PowerShell in this folder (`backend\junit-jacoco-testing`):

```powershell
cd M:\programming\ShopSure\backend\junit-jacoco-testing
mvn clean test
```

The build should end with `BUILD SUCCESS`. Test result details are written to:

- `target/surefire-reports/`
- `target/surefire-reports/*.txt`

At least six test methods are included:

1. Subtotal and item count
2. Stock quantity rejection
3. Quantity update
4. Item removal and empty cart
5. Unknown product and invalid quantity
6. Cart reset and invalid product configuration

## 3. Generate and open JaCoCo report

`mvn clean test` also runs JaCoCo. Open the report:

```powershell
Start-Process .\target\site\jacoco\index.html
```

To print a fresh report after changing code:

```powershell
mvn clean test
```

Read the percentages in `target/site/jacoco/index.html`. Be prepared to explain:

- **Instruction coverage**: percentage of Java bytecode instructions exercised.
- **Branch coverage**: percentage of decision branches exercised.
- **Line coverage**: percentage of source lines marked executed.
- Untested red lines indicate missed branches or paths.

### Measured result

The latest successful run reports:

| JaCoCo metric | Result |
|---|---:|
| Instruction coverage | 97% |
| Branch coverage | 87% |
| Line coverage | 97% |
| Missed instructions | 5 of 205 |
| Missed branches | 2 of 16 |
| Missed lines | 1 of 43 |

The uncovered line is the stock-rejection path in `CartCalculator.updateItem`; the tests check over-stock rejection for adding an item, but not for updating one. Open the HTML report at `target/site/jacoco/index.html`.

## 4. Reproduce a real defect

Before testing, inspect `backend/data/credentials.json`. The Ayush-Test and Aarya-Test records share the same ID. The API converts that JSON array to a map keyed by `id` in `backend/app/main.py`, so the later Aarya-Test record overwrites Ayush-Test.

Use `BUG_REPORT.md` for the evidence-based defect record. No screenshot is included because no browser defect run was captured.

## 5. Deliverables

- JUnit source: `src/test/java/edu/shopsure/CartCalculatorTest.java`
- Business logic: `src/main/java/edu/shopsure/CartCalculator.java`
- HTML coverage: `target/site/jacoco/index.html`
- Defect report: `BUG_REPORT.md`
